#!/usr/bin/env bash
set -eo pipefail

# Prepare a small set of Falcor volume convention candidates and run the
# existing 100ep r30/d16 inference script on them. This does not retrain.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

FALCOR_ROOT="${FALCOR_ROOT:-/home/atighedl/falcor_final_test_me}"
OUT_ROOT="${OUT_ROOT:-/var/tmp/${USER}_runs/falcor_convention_candidates_r30}"
LIMIT="${LIMIT:-48}"
VARIANTS="${VARIANTS:-common}"
BACKENDS="${BACKENDS:-fvdb spconv}"

source "${CONDA_SH:-$HOME/miniforge3/etc/profile.d/conda.sh}"
conda activate "${FVDB_ENV:-fvdb_rc}"

python "$REPO_ROOT/scripts/prepare_falcor_convention_candidates.py" \
  --falcor-root "$FALCOR_ROOT" \
  --out-root "$OUT_ROOT" \
  --radius r30 \
  --limit "$LIMIT" \
  --variants "$VARIANTS" \
  --backends "$BACKENDS" \
  --force

bash "$OUT_ROOT/run_r30_candidate_inference.sh"

latest_summary="$(find "${RESULT_ROOT:-/var/tmp/${USER}_runs/falcor_convention_candidate_inference}/summaries" -name 'final_all_inference_100ep_*.csv' | sort | tail -1)"
if [ -n "$latest_summary" ]; then
  echo
  echo "Latest summary: $latest_summary"
  python - "$latest_summary" <<'PY'
import csv
import sys
from pathlib import Path

path = Path(sys.argv[1])
rows = list(csv.DictReader(path.open(newline="")))
rows.sort(key=lambda r: (float(r.get("fn_rate_mean", "inf")), float(r.get("fp_rate_mean", "inf"))))

print()
print("Best candidates by fn_rate:")
print(f"{'scene':24s} {'backend':7s} {'dice':>9s} {'fp_rate':>9s} {'fn_rate':>9s} {'fp_ratio':>9s} {'gv_ratio':>9s}")
for row in rows[:16]:
    print(
        f"{row['scene']:24s} {row['backend']:7s} "
        f"{float(row['dice_mean']):9.6f} "
        f"{float(row['fp_rate_mean']):9.6f} "
        f"{float(row['fn_rate_mean']):9.6f} "
        f"{float(row['fp_ratio_mean']):9.6f} "
        f"{float(row['gv_ratio_mean']):9.6f}"
    )
PY
fi
