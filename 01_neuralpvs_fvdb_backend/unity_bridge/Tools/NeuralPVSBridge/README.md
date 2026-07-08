# NeuralPVS Unity Bridge

This local bridge keeps the Unity renderer and the fVDB Python model loosely coupled.

The first supported flow is one-shot inference:

1. Unity generates a geometry volume file under `gv/<id>_gv.bin.gz`.
2. `NeuralPVSBridge.cs` starts `unity_bridge_infer.py` for that GV file.
3. Python writes `<id>_predicted_pvv.bin.gz`.
4. Unity loads the predicted PVV through the existing `Utils.LoadPVV(...)` path and binds it as `_PVV`.

The second supported flow is the live-demo worker:

1. Unity generates a geometry volume file under `gv/<id>_gv.bin.gz`.
2. `live_demo_worker.py` keeps the model loaded and watches the exchange folder.
3. Python writes `<id>_predicted_pvv.bin.gz` into the configured output folder.
4. Unity loads the predicted PVV through the existing `Utils.LoadPVV(...)` path.

The files in this folder are a bridge bundle, not a complete Unity project. Copy
them into a Unity NeuralPVS project when setting up the live demo.

## Unity Setup

1. Copy `Assets/NeuralPVS/NeuralPVSBridge.cs`,
   `Assets/NeuralPVS/PVSCameraController.cs`, and
   `Tools/NeuralPVSBridge/*.py` into the Unity NeuralPVS project.
2. Open that Unity project.
3. Select the camera that has `PVSCameraController`.
4. Add the `NeuralPVSBridge` component.
5. Set `PVSCameraController.mode` to `GenerateGVAndRenderNeuralPVV`.
6. In `NeuralPVSBridge`, set:
   - `Python Executable`
   - `NeuralPVS Root` to your adapted fVDB repo
   - `Checkpoint Path`
   - `Model`, `Backend`, `Z Size`, and optional post-processing values

## One-Shot Python Script

The bridge script is copied into the Unity project at:

```text
Tools/NeuralPVSBridge/unity_bridge_infer.py
```

It imports the adapted fVDB repo from `--neuralpvs-root`, so the neural network code remains in your Python project.

Example:

```bash
python Tools/NeuralPVSBridge/unity_bridge_infer.py \
  --neuralpvs-root /path/to/01_neuralpvs_fvdb_backend \
  --gv /path/to/0_gv.bin.gz \
  --out /path/to/0_predicted_pvv.bin.gz \
  --checkpoint /path/to/checkpoint.pth \
  --model OACNNsInterleaved \
  --backend fvdb \
  --model-depth 3 \
  --interleaver-r 32 \
  --threshold 0.25
```

## External Live-Demo Worker

The worker used for the live recording avoids starting Python from Unity for
every prediction. It loads the checkpoint once, waits for stable GV files,
predicts, and publishes each result by atomic rename.

```bash
python Tools/NeuralPVSBridge/live_demo_worker.py \
  --neuralpvs-root /path/to/01_neuralpvs_fvdb_backend \
  --checkpoint /path/to/checkpoint.pth \
  --exchange-root /tmp/neuralpvs_live_demo_exchange \
  --out-dir /tmp/neuralpvs_live_demo_exchange/neural_pvv \
  --model OACNNsInterleaved \
  --backend fvdb \
  --model-depth 3 \
  --interleaver-r 32 \
  --threshold 0.25
```

When using the worker, set `useExternalPredictionWorker` and
`loadExistingPrediction` in `NeuralPVSBridge`, then point
`predictionFolderOverride` at the worker output folder.
