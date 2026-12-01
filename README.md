# Benchmarking NeuralPVS with fVDB for Higher Performance and Sustainability

**Bachelor's thesis | University of Stuttgart — VISUS | 2026**

Author: Daniel Atighetchi · Supervisors: Dr. Shohei Mori and Xiangyu Wang · Examiner: Prof. Dr. Dieter Schmalstieg

This project investigates NVIDIA fVDB as an alternative sparse convolution backend to spconv for NeuralPVS (learned estimation of potentially visible sets). It also develops a Falcor-based dataset generation pipeline and a Unity live-demo bridge for visualizing neural visibility predictions.

**Technologies:** Python, PyTorch, CUDA, NVIDIA fVDB, spconv, C++, Slang, C#, Unity, Falcor.

## Bachelor's thesis

**[Read the full thesis (PDF)](Bachelor-Thesis.pdf)** — 70 pages, completed June 2, 2026.

The thesis covers the original NeuralPVS method, the sparse backend conversion, quantitative evaluation, and the Unity and Falcor rendering integrations.

> **Start here:** [Full thesis (PDF)](Bachelor-Thesis.pdf) · [fVDB backend](01_neuralpvs_fvdb_backend/README.md) · [Falcor exporter](02_falcor_neuralpvs_exporter/README.md) · [Unity bridge](01_neuralpvs_fvdb_backend/unity_bridge/README.md)

## Research and engineering contributions

- Migrated sparse tensor handling to fVDB's GridBatch, JaggedTensor and ConvolutionPlan abstractions using a local FvdbTensor wrapper.
- Ported VNet and OA-CNN sparse blocks, interleaving/deinterleaving, sparse Dice loss and training/inference utilities.
- Validated six model variants and benchmarked prediction quality, inference latency and peak GPU memory against spconv.
- Implemented a Falcor exporter for geometry volumes (GV) and potentially visible volumes (PVV), including synthetic scene generation, GPU shaders and inference bridge tooling.
- Implemented a Unity live-demo bridge to export GV inputs, invoke neural inference and load predicted PVVs.

## Experimental results

The thesis evaluates 18 trained models (nine configurations per backend), each trained for 100 epochs, on five scenes. Training and inference were performed on an NVIDIA GeForce RTX 4080 SUPER using PyTorch 2.8.0 and CUDA 12.8.

| Benchmark parameter | Configuration |
| --- | --- |
| View-cell radii | 30, 60, 90 cm |
| Interleaving grid sizes | 8, 16, 32 |
| Voxel resolution | 256 × 256 × 256 |
| Epochs / batch size / model depth | 100 / 3 / 3 |
| Evaluation metrics | Dice, false-positive/negative rates, SSIM, GV/FP ratios, inference time, peak GPU memory |

### Selected measured comparison

Sponza, r30/d16 (281 frames; values from the saved final 100-epoch inference summary):

| Metric | fVDB | spconv |
| --- | ---: | ---: |
| Dice score (higher is better) | 0.983254 | 0.977341 |
| False-negative rate (lower is better) | 1.64% | 3.29% |
| Inference time | 40.070 ms | 18.648 ms |
| Peak GPU memory | 608.1 MB | 470.4 MB |

This is one configuration, not an aggregate speed or quality claim. The table illustrates the quality/runtime trade-off directly.

**Key findings:** The fVDB backend produced comparable prediction and rendering quality in most tested configurations. At r30/d16, it matched spconv across the scenes and improved Sponza rendering by reducing false negatives. At larger radii, especially r90/d32, false-negative rates increased. fVDB also required more inference time and peak GPU memory. The migration provides a maintainable alternative backend, not a universal speedup.

[Detailed 100-epoch experiment summary](01_neuralpvs_fvdb_backend/results/final_all_inference_100ep_complete/final_all_inference_100ep_20260523_221807_nice_summary.md).

![Sponza qualitative comparison: fVDB and spconv](01_neuralpvs_fvdb_backend/assets/readme_results/sponza_r30_d16_paper_fvdb_spconv_side_by_side.png)

See the [backend README](01_neuralpvs_fvdb_backend/README.md#image-results) for additional SSIM heatmaps and qualitative comparisons.

## Code and reproduction

This repository contains the code submission for the bachelor thesis work on
adapting NeuralPVS to an fVDB backend and building a Falcor-based data-generation
pipeline for GV/PVV datasets.

The repository is organized as two source-code snapshots with separate build/runtime requirements:

```text
01_neuralpvs_fvdb_backend/
02_falcor_neuralpvs_exporter/
```

Large generated datasets, training checkpoints, full training logs, Unity cache
folders, videos, and other bulky outputs are intentionally not included. The
submitted repository focuses on the source code, setup instructions, validation
scripts, compact result summaries, and bridge code needed to rebuild or rerun the
work with newly generated data.

## Repository Contents

### 01_neuralpvs_fvdb_backend

Adapted NeuralPVS backend code with the sparse backend migrated to fVDB.

Main contents:

- fVDB backend implementation and tensor conversion helpers.
- NeuralPVS model code, modules, losses, training, inference, and validation
  scripts.
- Conda setup instructions for the fVDB environment.
- Compact evaluation summaries and README figures from the thesis experiments.
- A Unity live-demo bridge bundle under `unity_bridge/`.

Start here:

- Backend overview: [01_neuralpvs_fvdb_backend/README.md](01_neuralpvs_fvdb_backend/README.md)
- Environment setup: [01_neuralpvs_fvdb_backend/SETUP_CONDA_FVDB.md](01_neuralpvs_fvdb_backend/SETUP_CONDA_FVDB.md)
- Migration notes: [01_neuralpvs_fvdb_backend/FVDB_MIGRATION_SUMMARY.md](01_neuralpvs_fvdb_backend/FVDB_MIGRATION_SUMMARY.md)
- 100-epoch run provenance: [01_neuralpvs_fvdb_backend/REPO_PROVENANCE_100EP.md](01_neuralpvs_fvdb_backend/REPO_PROVENANCE_100EP.md)

The backend expects GV/PVV datasets with the usual NeuralPVS layout:

```text
<root>/datasets/<dataset_name>/gv/
<root>/datasets/<dataset_name>/pvv/
```

Training data and checkpoints must be generated or supplied separately.

### 02_falcor_neuralpvs_exporter

Falcor-based exporter used to generate and inspect NeuralPVS-style datasets.

Main contents:

- `Source/Samples/NeuralPVSExporter/`: custom Falcor sample for exporting GV/PVV
  volumes.
- Slang shaders for GV rasterization, PVV generation, depth-only sampling, and
  PVV inspection rendering.
- Synthetic scene and camera-path generation tools.
- Falcor-to-backend bridge tooling for running NeuralPVS/fVDB inference on
  exported datasets.
- Validation checklists and exporter documentation.

Start here:

- Exporter overview and build instructions:
  [02_falcor_neuralpvs_exporter/README.md](02_falcor_neuralpvs_exporter/README.md)
- Synthetic scene guide:
  [02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/SYNTHETIC_SCENE_GENERATION.md](02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/SYNTHETIC_SCENE_GENERATION.md)
- Lab validation checklist:
  [02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/LAB_VALIDATION_CHECKLIST.md](02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/LAB_VALIDATION_CHECKLIST.md)

The original upstream Falcor README is preserved as:

```text
02_falcor_neuralpvs_exporter/README_FALCOR_BASE.md
```

## Unity Live-Demo Bridge

The Unity bridge code is included as a compact source bundle:

```text
01_neuralpvs_fvdb_backend/unity_bridge/
```

It contains:

- `NeuralPVSBridge.cs`: Unity component that coordinates GV export and predicted
  PVV loading.
- `PVSCameraController.cs`: modified controller with
  `GenerateGVAndRenderNeuralPVV` mode.
- `unity_bridge_infer.py`: one-shot Python inference bridge.
- `live_demo_worker.py`: long-running external worker used by the live-demo
  workflow.

This folder is not a full Unity project snapshot. To recreate the live demo,
copy the bridge files into a compatible Unity NeuralPVS project, provide a
trained checkpoint, and follow the [Unity bridge README](01_neuralpvs_fvdb_backend/unity_bridge/README.md).

## Typical Reproduction Flow

1. Build the Falcor `NeuralPVSExporter` sample.
2. Generate or load a scene and export GV/PVV data.
3. Place the exported data into the dataset layout expected by the backend.
4. Set up the fVDB backend environment.
5. Train or run inference with the backend scripts.
6. Optionally inspect predictions through Falcor rendering or the Unity bridge.

Each project folder contains more detailed setup and run instructions. The fVDB backend requires a compatible NVIDIA CUDA environment; the Falcor exporter has its own build prerequisites (see the exporter guide for Windows and experimental Linux support). This is a research reproduction package, not a standalone CPU-only demo.

## What Is Not Included

The following are intentionally excluded from the code submission:

- Large GV/PVV datasets.
- Trained `.pth` checkpoints.
- Full training run directories.
- Large rendered videos and frame dumps.
- Unity `Library/`, package caches, and other generated project cache folders.
- Machine-specific temporary folders from the lab setup.

The repository does include compact result artifacts and provenance notes where
they are useful for understanding the thesis experiments.

## Submission Metadata

`submission_manifest.csv` and `README_SUBMISSION_REPOS.md` are snapshot metadata
from the local packaging step. They are not required as setup instructions; the
folder READMEs listed above are the intended entry points for reproducing the
work.

## Acknowledgments and upstream licenses

This thesis extends the original [NeuralPVS project](https://windingwind.github.io/neuralpvs/). Credit for the original NeuralPVS method and implementation belongs to its authors.

- [Original paper: NeuralPVS: Learned Estimation of Potentially Visible Sets](https://arxiv.org/abs/2509.24677)
- [Original training implementation](https://github.com/windingwind/neuralpvs) — MIT; see the preserved [backend license](01_neuralpvs_fvdb_backend/LICENSE).
- [Original Unity/rendering implementation](https://github.com/DerThomy/NeuralPVS) — MIT; see the [upstream Unity license notice](01_neuralpvs_fvdb_backend/unity_bridge/LICENSE_NEURALPVS.txt).
- [NVIDIA Falcor](https://github.com/NVIDIAGameWorks/Falcor) — see the preserved [Falcor license and component notices](02_falcor_neuralpvs_exporter/LICENSE.md).

The upstream licenses apply to their respective components; this acknowledgment does not relicense third-party code or establish rights to separately licensed assets or dependencies. The documented results are retained from the thesis experiments; the full GPU training and rendering pipeline was not independently rerun during the portfolio review. The thesis and university-developed materials remain subject to any applicable publication permissions.
