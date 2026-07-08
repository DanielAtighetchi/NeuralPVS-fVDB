# Adapted fVDB NeuralPVS

This repository contains an adapted version of the NeuralPVS training code with the sparse backend migrated from `spconv` to `fvdb`.

## 100 Epoch Experiment Provenance

This repository snapshot corresponds to the `Adapted_fvdb_BACKENDOPTIMIZATION` checkout used for the final 100 epoch backend runs. See `REPO_PROVENANCE_100EP.md` for the recorded source path, git metadata, run-log marker, compact summaries, and included manifests.

## Current Status

- `fvdb` backend implemented
- `spconv` backend removed from the adapted code path
- real-data validation completed on Unity-generated Viking GV/PVV data

Validated model variants:

- `VNet`
- `VNetInterleaved`
- `VNetLighter`
- `VNetLight`
- `OACNNs`
- `OACNNsInterleaved`

## Quick Start

Create the environment:

```bash
bash scripts/setup_conda_fvdb.sh neuralpvs_fvdb
```

Activate it:

```bash
conda activate neuralpvs_fvdb
```

Run the all-model validation sweep on a GV/PVV dataset:

```bash
bash scripts/run_validation.sh \
  --dataset-root /path/to/dataset_with_gv_and_pvv \
  --save-json results/fvdb_validation_summary.json
```

## Main Documents

- Setup guide: `SETUP_CONDA_FVDB.md`
- Migration summary: `FVDB_MIGRATION_SUMMARY.md`
- Progress/status snapshot: `STATUS_UPDATE_2026-04-10.md`

## Dataset Layout

The training code expects datasets in the form:

```text
<root>/
  datasets/
    <dataset_name>/
      gv/
      pvv/
```

The validation scripts used during development were run on a Unity-generated
Viking test dataset with this layout:

```text
data_for_test/viking/r30/
  gv/
  pvv/
```

That dataset is not committed to this submission repository. To reproduce the
validation sweep, generate or copy a GV/PVV dataset and pass its path with
`--dataset-root`.

## Validation Scripts

- `scripts/setup_conda_fvdb.sh`: create and populate the conda environment
- `scripts/validate_fvdb_models.py`: run loader, forward, and train-step validation
- `scripts/run_validation.sh`: lightweight wrapper for the validator
- `scripts/summarize_paper_metrics.py`: summarize paper-style FNR/FPR from `eval_stats.csv`
- `scripts/setup_and_validate_fvdb.sh`: setup + validation in one run

## Visual Result

After activating the `neuralpvs_fvdb` environment, visual inference results can
be opened with:

```bash
DATASET_PATH=/path/to/dataset \
EXP_PATH=/path/to/inference_output \
bash scripts/view_fvdb_visual_result.sh 0
```

This uses the original Open3D visualization path and compares the GV, ground-truth
PVV, and fVDB predicted PVV for the selected sample id. It requires an existing
dataset and inference output; those large generated files are not committed here.

For a non-interactive PNG summary that works without the Open3D GUI, run:

```bash
python scripts/save_fvdb_visual_result.py \
  --dataset-path /path/to/dataset \
  --exp-path /path/to/inference_output \
  --id 0
```

This writes a side-by-side max-projection image to `results/visuals/`.

## Image Results

The figures below summarize the qualitative image results used for the backend comparison. The SSIM heatmaps report
\(\Delta \mathrm{SSIM} = \mathrm{fVDB} - \mathrm{spconv}\), where blue cells favor fVDB and orange cells favor
spconv. The qualitative Sponza example overlays red pixels where the rendered prediction differs from the Unity
ground-truth rendering.

### SSIM Difference Heatmaps

![r30 SSIM Difference](assets/readme_results/r30_ssim_delta_heatmap_thesis.png)

![r60 SSIM Difference](assets/readme_results/r60_ssim_delta_heatmap_thesis.png)

![r90 SSIM Difference](assets/readme_results/r90_ssim_delta_heatmap_thesis.png)

### Qualitative Backend Comparison

![Sponza r30 d16 fVDB vs spconv qualitative comparison](assets/readme_results/sponza_r30_d16_high_ssim_fvdb_better.png)

### Sponza Paper Comparisons

![Sponza r30 d16 fVDB vs spconv side-by-side paper comparison](assets/readme_results/sponza_r30_d16_paper_fvdb_spconv_side_by_side.png)

![Sponza r30 d16 GT/fVDB/spconv paper comparison](assets/readme_results/sponza_r30_d16_paper_gt_fvdb_spconv.png)

The compact paper comparison figures are committed above. The individual overlay
and mask frames were generated artifacts and are not part of the lightweight
submission snapshot.

### Viking Frame Similarity Comparison

![Viking r30 d16 backend similarity comparison](assets/readme_results/viking_r30_d16_backend_similarity.png)

### Scene Overview

![Scene overview panel](assets/readme_results/paper_scene_overview_panel.png)

## Unity Live-Demo Bridge

The Unity bridge files for the live demo are stored under:

```text
unity_bridge/
```

That folder contains the Unity `NeuralPVSBridge.cs` component, the modified
`PVSCameraController.cs` with `GenerateGVAndRenderNeuralPVV` mode, the one-shot
Python `unity_bridge_infer.py` script, and `live_demo_worker.py`, the
long-running worker used by the live-demo setup. It is a compact bridge bundle,
not a complete Unity project snapshot.
