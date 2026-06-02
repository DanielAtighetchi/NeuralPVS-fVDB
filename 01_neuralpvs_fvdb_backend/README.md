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

Run the all-model validation sweep:

```bash
bash scripts/run_validation.sh --save-json results/fvdb_validation_summary.json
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

For the current real-data validation, the repo also includes a Viking test dataset under:

```text
data_for_test/viking/r30/
  gv/
  pvv/
```

## Validation Scripts

- `scripts/setup_conda_fvdb.sh`: create and populate the conda environment
- `scripts/validate_fvdb_models.py`: run loader, forward, and train-step validation
- `scripts/run_validation.sh`: lightweight wrapper for the validator
- `scripts/summarize_paper_metrics.py`: summarize paper-style FNR/FPR from `eval_stats.csv`
- `scripts/setup_and_validate_fvdb.sh`: setup + validation in one run

## Visual Result

After activating the `neuralpvs_fvdb` environment, open the existing Viking fVDB visual inference result with:

```bash
bash scripts/view_fvdb_visual_result.sh 0
```

This uses the original Open3D visualization path and compares the Viking GV, Unity ground-truth PVV, and fVDB predicted PVV for the selected sample id.

For a non-interactive PNG summary that works without the Open3D GUI, run:

```bash
python scripts/save_fvdb_visual_result.py --id 0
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

Individual Sponza overlay and mask images are stored in `assets/readme_results/sponza_paper_comparisons/`.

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
`PVSCameraController.cs` with `GenerateGVAndRenderNeuralPVV` mode, and the
Python `unity_bridge_infer.py` script that predicts one PVV from one
Unity-generated GV file.

