#!/usr/bin/env python3
"""Long-running NeuralPVS worker for the Unity live demo.

Unity writes GV files while the scene is playing. This worker keeps the
NeuralPVS model resident in Python, watches the exchange folder, predicts PVV
files for new GV files, and publishes each result with an atomic rename.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path
from typing import Iterable


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Watch Unity-generated GV files and write predicted PVV files."
    )
    parser.add_argument("--neuralpvs-root", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument(
        "--exchange-root",
        default="/tmp/neuralpvs_live_demo_exchange",
        help="Root where Unity writes scene/radius/gv folders.",
    )
    parser.add_argument(
        "--gv-dir",
        default="",
        help="Optional exact GV folder. If omitted, scan exchange-root recursively.",
    )
    parser.add_argument(
        "--out-dir",
        default="",
        help="Prediction folder. Defaults to <exchange-root>/neural_pvv.",
    )
    parser.add_argument("--model", default="OACNNsInterleaved")
    parser.add_argument("--backend", default="fvdb")
    parser.add_argument("--classes", type=int, default=1)
    parser.add_argument("--in-channels", type=int, default=1)
    parser.add_argument("--model-depth", type=int, default=3)
    parser.add_argument("--dec-depth", type=int, default=None)
    parser.add_argument("--interleaver-r", type=int, default=32)
    parser.add_argument("--z-size", type=int, default=256)
    parser.add_argument("--threshold", type=float, default=0.25)
    parser.add_argument("--max-pool-size", type=int, default=-1)
    parser.add_argument("--device", default=None)
    parser.add_argument("--poll-seconds", type=float, default=0.25)
    parser.add_argument("--stable-checks", type=int, default=3)
    parser.add_argument("--stable-delay", type=float, default=0.2)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def wait_for_stable_file(path: Path, checks: int, delay: float) -> bool:
    if not path.exists():
        return False

    last_size = path.stat().st_size
    if last_size <= 0:
        return False

    for _ in range(checks):
        time.sleep(delay)
        if not path.exists():
            return False
        size = path.stat().st_size
        if size <= 0 or size != last_size:
            return False
        last_size = size

    return True


def iter_gv_files(exchange_root: Path, gv_dir: Path | None) -> Iterable[Path]:
    if gv_dir is not None:
        yield from gv_dir.glob("*_gv.bin.gz")
        return

    yield from exchange_root.glob("**/gv/*_gv.bin.gz")


def view_cell_id(gv_path: Path) -> str:
    return gv_path.name.replace("_gv.bin.gz", "")


def gv_sort_key(path: Path) -> tuple[int, str]:
    view_id = view_cell_id(path)
    numeric_id = int(view_id) if view_id.isdigit() else 10**12
    return numeric_id, str(path)


def atomic_save_volume(save_volume, volume, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_name(f".{out_path.name}.{os.getpid()}.tmp")
    save_volume(volume, str(tmp_path))
    os.replace(tmp_path, out_path)


def main() -> int:
    args = parse_args()

    neuralpvs_root = Path(args.neuralpvs_root).expanduser().resolve()
    checkpoint_path = Path(args.checkpoint).expanduser().resolve()
    exchange_root = Path(args.exchange_root).expanduser().resolve()
    gv_dir = Path(args.gv_dir).expanduser().resolve() if args.gv_dir else None
    out_dir = (
        Path(args.out_dir).expanduser().resolve()
        if args.out_dir
        else exchange_root / "neural_pvv"
    )

    if not neuralpvs_root.exists():
        raise FileNotFoundError(f"NeuralPVS root not found: {neuralpvs_root}")
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    sys.path.insert(0, str(neuralpvs_root))

    import torch
    import torch.nn.functional as F

    from modules.dataset import load_volume
    from utils.init import init_model
    from utils.tensor import to_dense, to_sparse
    from utils.train import restore_checkpoint, save_volume

    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    model_args = argparse.Namespace(
        interleaver_r=args.interleaver_r,
        dec_depth=args.dec_depth,
        dice_alpha=0.1,
        aux_recall_weight=0.0,
    )

    print("Loading NeuralPVS fVDB model once...", flush=True)
    model = init_model(
        args.model,
        args.backend,
        args.in_channels,
        args.classes,
        args.model_depth,
        model_args,
    ).to(device)
    restore_checkpoint(model, str(checkpoint_path))
    model.eval()

    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Worker ready on {device}", flush=True)
    print(f"Watching: {gv_dir if gv_dir is not None else exchange_root}", flush=True)
    print(f"Writing:  {out_dir}", flush=True)

    processed = set()

    while True:
        did_work = False
        gv_files = sorted(iter_gv_files(exchange_root, gv_dir), key=gv_sort_key)

        for gv_path in gv_files:
            out_path = out_dir / f"{view_cell_id(gv_path)}_predicted_pvv.bin.gz"
            if out_path.exists() and not args.overwrite:
                continue
            if not wait_for_stable_file(
                gv_path, args.stable_checks, args.stable_delay
            ):
                continue

            stat = gv_path.stat()
            process_key = (str(gv_path), stat.st_mtime_ns, stat.st_size)
            if process_key in processed:
                continue

            try:
                start = time.time()
                print(f"Predicting view cell {view_cell_id(gv_path)}: {gv_path}", flush=True)

                gv = load_volume(str(gv_path), amp=False, z_size=args.z_size, cupy=False)
                if gv is None:
                    raise RuntimeError(f"Could not load GV file: {gv_path}")

                x = torch.from_numpy(gv).unsqueeze(0).to(device)
                model_input = (
                    x if args.model.startswith("OACNNs") else to_sparse(x, args.backend)
                )

                with torch.no_grad():
                    y = model(model_input)
                    y_dense = to_dense(y, x.shape).sigmoid()

                    if args.max_pool_size and args.max_pool_size > 0:
                        kernel = args.max_pool_size
                        padding = kernel // 2
                        y_dense = F.max_pool3d(
                            y_dense, kernel_size=kernel, stride=1, padding=padding
                        )

                    pred = (y_dense > args.threshold).int()

                atomic_save_volume(save_volume, pred.cpu(), out_path)
                processed.add(process_key)
                did_work = True

                active_voxels = int(pred.sum().item())
                elapsed = time.time() - start
                print(
                    f"Wrote {out_path} active_voxels={active_voxels} time={elapsed:.2f}s",
                    flush=True,
                )
            except Exception as exc:
                print(
                    f"FAILED {gv_path}: {type(exc).__name__}: {exc}",
                    flush=True,
                )

        if args.once:
            return 0 if did_work else 1

        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
