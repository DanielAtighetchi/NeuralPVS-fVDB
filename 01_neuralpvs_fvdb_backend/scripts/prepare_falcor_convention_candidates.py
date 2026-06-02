#!/usr/bin/env python3
"""Create Falcor GV/PVV axis-convention candidates for NeuralPVS inference.

The script reads a Falcor-exported dataset with `gv/` and `pvv/` folders,
decodes the NeuralPVS bit-packed volume format, applies selected axis flips or
swaps, and writes new dataset folders that can be used directly by the existing
final inference runner.
"""

from __future__ import annotations

import argparse
import gzip
import itertools
import os
import re
import stat
from pathlib import Path

import numpy as np


COMMON_VARIANTS: dict[str, tuple[tuple[int, int, int], tuple[int, ...]]] = {
    "identity": ((0, 1, 2), ()),
    "xflip": ((0, 1, 2), (0,)),
    "yflip": ((0, 1, 2), (1,)),
    "zflip": ((0, 1, 2), (2,)),
    "xyflip": ((0, 1, 2), (0, 1)),
    "xzflip": ((0, 1, 2), (0, 2)),
    "yzflip": ((0, 1, 2), (1, 2)),
    "xyzflip": ((0, 1, 2), (0, 1, 2)),
    "swapxy": ((1, 0, 2), ()),
    "swapxy_xflip": ((1, 0, 2), (0,)),
    "swapxy_yflip": ((1, 0, 2), (1,)),
    "swapxy_xyflip": ((1, 0, 2), (0, 1)),
}


def numeric_id(path: Path) -> int:
    match = re.match(r"^0*(\d+)_", path.name)
    if not match:
        raise ValueError(f"Cannot parse numeric id from {path.name}")
    return int(match.group(1))


def collect_pairs(root: Path) -> list[tuple[int, Path, Path]]:
    gv_dir = root / "gv"
    pvv_dir = root / "pvv"
    if not gv_dir.is_dir() or not pvv_dir.is_dir():
        raise FileNotFoundError(f"Expected gv/ and pvv/ under {root}")

    gv_by_id = {numeric_id(p): p for p in gv_dir.glob("*_gv.bin.gz")}
    pvv_by_id = {numeric_id(p): p for p in pvv_dir.glob("*_pvv.bin.gz")}
    ids = sorted(set(gv_by_id) & set(pvv_by_id))
    missing_gv = sorted(set(pvv_by_id) - set(gv_by_id))
    missing_pvv = sorted(set(gv_by_id) - set(pvv_by_id))
    if missing_gv or missing_pvv:
        print(f"Warning: skipped unmatched files. missing_gv={missing_gv[:5]} missing_pvv={missing_pvv[:5]}")
    if not ids:
        raise RuntimeError(f"No matched GV/PVV pairs found under {root}")
    return [(idx, gv_by_id[idx], pvv_by_id[idx]) for idx in ids]


def choose_pairs(pairs: list[tuple[int, Path, Path]], limit: int, spread: bool) -> list[tuple[int, Path, Path]]:
    if limit <= 0 or limit >= len(pairs):
        return pairs
    if not spread:
        return pairs[:limit]
    positions = np.linspace(0, len(pairs) - 1, limit, dtype=int)
    return [pairs[int(pos)] for pos in positions]


def load_volume(path: Path, z_size: int) -> np.ndarray:
    with gzip.open(path, "rb") as handle:
        raw = handle.read()
    data = np.frombuffer(raw, dtype=np.int32).byteswap().view(np.uint8)
    size = int(round(np.sqrt(data.nbytes * 8 / z_size)))
    return np.unpackbits(data).reshape((size, size, z_size)).astype(np.uint8, copy=False)


def save_volume(volume: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    packed = np.packbits(volume.reshape(-1).astype(np.uint8, copy=False))
    packed = packed.view(np.uint32).byteswap()
    with gzip.open(path, "wb") as handle:
        handle.write(packed.tobytes())


def transform_volume(volume: np.ndarray, axes: tuple[int, int, int], flips: tuple[int, ...]) -> np.ndarray:
    out = np.transpose(volume, axes)
    for axis in flips:
        out = np.flip(out, axis=axis)
    return np.ascontiguousarray(out)


def all_variants() -> dict[str, tuple[tuple[int, int, int], tuple[int, ...]]]:
    result: dict[str, tuple[tuple[int, int, int], tuple[int, ...]]] = {}
    for axes in itertools.permutations((0, 1, 2)):
        axis_name = "".join("xyz"[axis] for axis in axes)
        for mask in range(8):
            flips = tuple(axis for axis in range(3) if mask & (1 << axis))
            flip_name = "".join("xyz"[axis] for axis in flips) or "none"
            result[f"perm_{axis_name}_flip_{flip_name}"] = (axes, flips)
    return result


def parse_variants(text: str) -> dict[str, tuple[tuple[int, int, int], tuple[int, ...]]]:
    if text == "common":
        return COMMON_VARIANTS
    if text == "all":
        return all_variants()

    variants: dict[str, tuple[tuple[int, int, int], tuple[int, ...]]] = {}
    available = {**COMMON_VARIANTS, **all_variants()}
    for item in [part.strip() for part in text.split(",") if part.strip()]:
        if item not in available:
            raise ValueError(f"Unknown variant '{item}'. Use common, all, or one of: {', '.join(COMMON_VARIANTS)}")
        variants[item] = available[item]
    return variants


def write_runner(
    out_root: Path,
    radius: str,
    scene_names: list[str],
    repo: str,
    result_root: str,
    train_root: str,
    backends: str,
) -> Path:
    script = out_root / f"run_{radius}_candidate_inference.sh"
    scenes = " ".join(scene_names)
    content = f"""#!/usr/bin/env bash
set -eo pipefail

source "$HOME/miniforge3/etc/profile.d/conda.sh"
cd "{repo}"

RESULT_ROOT="{result_root}" \\
CANONICAL_ROOT="{out_root}" \\
TRAIN_ROOT="{train_root}" \\
SCENES="{scenes}" \\
RADII="{radius}" \\
D_VALUES="16" \\
BACKENDS="{backends}" \\
RUN_TIMING=0 \\
N_FRAMES=0 \\
bash scripts/run_100ep_completed_final_all_inference.sh
"""
    script.write_text(content)
    script.chmod(script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return script


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--falcor-root", required=True, type=Path, help="Falcor dataset root containing gv/ and pvv/.")
    parser.add_argument("--out-root", required=True, type=Path, help="Output root used as CANONICAL_ROOT by the inference runner.")
    parser.add_argument("--radius", default="r30", help="Radius folder name to create, e.g. r30.")
    parser.add_argument("--z-size", default=256, type=int, help="Volume depth used by NeuralPVS packed files.")
    parser.add_argument("--limit", default=48, type=int, help="Number of frames to copy per candidate. Use 0 for all.")
    parser.add_argument("--no-spread", action="store_true", help="Use the first N files instead of spreading samples over the sequence.")
    parser.add_argument("--variants", default="common", help="common, all, or comma-separated variant names.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing candidate folders.")
    parser.add_argument("--repo", default=f"/var/tmp/{os.environ.get('USER', 'atighedl')}_repos/Adapted_fvdb_BACKENDOPTIMIZATION")
    parser.add_argument("--result-root", default=f"/var/tmp/{os.environ.get('USER', 'atighedl')}_runs/falcor_convention_candidate_inference")
    parser.add_argument("--train-root", default=f"/var/tmp/{os.environ.get('USER', 'atighedl')}_runs/NEURALPVS_MAY19_SYNTHETIC_100EP")
    parser.add_argument("--backends", default="fvdb spconv")
    args = parser.parse_args()

    pairs = choose_pairs(collect_pairs(args.falcor_root), args.limit, spread=not args.no_spread)
    variants = parse_variants(args.variants)
    args.out_root.mkdir(parents=True, exist_ok=True)

    print(f"Source:   {args.falcor_root}")
    print(f"Output:   {args.out_root}")
    print(f"Frames:   {len(pairs)}")
    print(f"Variants: {', '.join(variants)}")

    scene_names: list[str] = []
    for variant_name, (axes, flips) in variants.items():
        scene_name = f"falcor_{variant_name}"
        scene_names.append(scene_name)
        dst = args.out_root / scene_name / args.radius
        if dst.exists():
            if not args.force:
                raise FileExistsError(f"{dst} exists. Re-run with --force to overwrite.")
            for old in list((dst / "gv").glob("*")) + list((dst / "pvv").glob("*")):
                old.unlink()
        (dst / "gv").mkdir(parents=True, exist_ok=True)
        (dst / "pvv").mkdir(parents=True, exist_ok=True)

        gv_bits = 0
        pvv_bits = 0
        for out_idx, (_src_idx, gv_path, pvv_path) in enumerate(pairs):
            gv = transform_volume(load_volume(gv_path, args.z_size), axes, flips)
            pvv = transform_volume(load_volume(pvv_path, args.z_size), axes, flips)
            gv_bits += int(gv.sum())
            pvv_bits += int(pvv.sum())
            save_volume(gv, dst / "gv" / f"{out_idx}_gv.bin.gz")
            save_volume(pvv, dst / "pvv" / f"{out_idx}_pvv.bin.gz")

        print(
            f"{scene_name:24s} axes={axes} flips={flips or '-'} "
            f"gv_mean={gv_bits / len(pairs):.1f} pvv_mean={pvv_bits / len(pairs):.1f}"
        )

    runner = write_runner(
        args.out_root,
        args.radius,
        scene_names,
        args.repo,
        args.result_root,
        args.train_root,
        args.backends,
    )
    print()
    print(f"Wrote runner: {runner}")
    print("Run it on Linux with:")
    print(f"  bash {runner}")


if __name__ == "__main__":
    main()
