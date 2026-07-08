# NeuralPVS Unity Bridge Bundle

This folder stores the Unity-side live-demo bridge together with the Python
inference scripts used by the demo.

Copy these files into a Unity NeuralPVS project when setting up the live demo:

- `Assets/NeuralPVS/NeuralPVSBridge.cs`
- `Assets/NeuralPVS/PVSCameraController.cs`
- `Tools/NeuralPVSBridge/unity_bridge_infer.py`
- `Tools/NeuralPVSBridge/live_demo_worker.py`
- `Tools/NeuralPVSBridge/README.md`

The copied `PVSCameraController.cs` includes the extra
`GenerateGVAndRenderNeuralPVV` mode required by `NeuralPVSBridge.cs`.

In Unity, add `NeuralPVSBridge` to the same camera that has
`PVSCameraController`, then set:

- `PVSCameraController.mode` to `GenerateGVAndRenderNeuralPVV`
- `NeuralPVSBridge.pythonExecutable` to the Python executable in the fVDB env
- `NeuralPVSBridge.neuralPVSRoot` to this adapted fVDB repo
- `NeuralPVSBridge.checkpointPath` to a trained `.pth` checkpoint
- model settings to match the checkpoint's `training_arguments.json`

The bridge flow is:

1. Unity exports `gv/<id>_gv.bin.gz`.
2. `NeuralPVSBridge.cs` starts `unity_bridge_infer.py`.
3. Python writes `<id>_predicted_pvv.bin.gz`.
4. Unity loads the PVV and binds it to `_PVV` for the visibility-aware shader.

The recorded live demo used the external-worker variant instead of launching a
new Python process for every prediction:

1. Start `live_demo_worker.py` in a separate terminal before pressing Play.
2. Set `NeuralPVSBridge.useExternalPredictionWorker` to `true`.
3. Set `NeuralPVSBridge.loadExistingPrediction` to `true`.
4. Set `NeuralPVSBridge.predictionFolderOverride` to the worker output folder.

Example worker command:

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

The checkpoint is not part of this repository. Train or provide one separately
and keep the model settings aligned with that checkpoint.
