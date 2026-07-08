# Submission Snapshot Metadata

This file records the high-level bundle structure used for the thesis code
submission. The main entry point for the repository is `README.md`; use this
file only as lightweight packaging metadata.

## Included Project Snapshots

### `01_neuralpvs_fvdb_backend`

Adapted NeuralPVS backend snapshot with the fVDB migration, training and
inference scripts, validation scripts, compact thesis result summaries, setup
documentation, and the Unity bridge source bundle.

Key entry points:

- `01_neuralpvs_fvdb_backend/README.md`
- `01_neuralpvs_fvdb_backend/SETUP_CONDA_FVDB.md`
- `01_neuralpvs_fvdb_backend/FVDB_MIGRATION_SUMMARY.md`
- `01_neuralpvs_fvdb_backend/REPO_PROVENANCE_100EP.md`
- `01_neuralpvs_fvdb_backend/unity_bridge/README.md`

### `02_falcor_neuralpvs_exporter`

Falcor pipeline snapshot with the custom NeuralPVS exporter, synthetic scene
generation tools, GV/PVV export and inspection support, and Falcor-to-backend
bridge tooling.

Key entry points:

- `02_falcor_neuralpvs_exporter/README.md`
- `02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/SYNTHETIC_SCENE_GENERATION.md`
- `02_falcor_neuralpvs_exporter/Source/Samples/NeuralPVSExporter/LAB_VALIDATION_CHECKLIST.md`
- `02_falcor_neuralpvs_exporter/README_FALCOR_BASE.md`

## Excluded Artifacts

The repository intentionally excludes large generated artifacts such as datasets,
training checkpoints, full run directories, rendered videos, frame dumps, Unity
cache folders, and machine-local temporary folders.

Compact summaries, manifests, README figures, and provenance notes are included
where they help document the thesis experiments without making the repository
large or machine-specific.
