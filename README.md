# BA-Atighetchi-NeuralPVS-fVDB

This repository contains the code submission for the bachelor thesis work on
adapting NeuralPVS to an fVDB backend and building a Falcor-based data-generation
pipeline for GV/PVV datasets.

The repository is organized as two self-contained project snapshots:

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

- Backend overview: `01_neuralpvs_fvdb_backend/README.md`
- Environment setup: `01_neuralpvs_fvdb_backend/SETUP_CONDA_FVDB.md`
- Migration notes: `01_neuralpvs_fvdb_backend/FVDB_MIGRATION_SUMMARY.md`
- 100-epoch run provenance: `01_neuralpvs_fvdb_backend/REPO_PROVENANCE_100EP.md`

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
  `02_falcor_neuralpvs_exporter/README.md`
- Synthetic scene guide:
  `02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/SYNTHETIC_SCENE_GENERATION.md`
- Lab validation checklist:
  `02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/LAB_VALIDATION_CHECKLIST.md`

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
trained checkpoint, and follow the bridge README:

```text
01_neuralpvs_fvdb_backend/unity_bridge/README.md
```

## Typical Reproduction Flow

1. Build the Falcor `NeuralPVSExporter` sample.
2. Generate or load a scene and export GV/PVV data.
3. Place the exported data into the dataset layout expected by the backend.
4. Set up the fVDB backend environment.
5. Train or run inference with the backend scripts.
6. Optionally inspect predictions through Falcor rendering or the Unity bridge.

Each project folder contains more detailed setup and run instructions.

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
