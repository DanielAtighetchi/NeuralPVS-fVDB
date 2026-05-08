# Industrial Clean spconv Results

## Experiment Setup

| Field | Value |
|---|---|
| Scene | Industrial clean |
| Backend | spconv |
| Model | OACNNsInterleaved |
| Interleaver d | 16 |
| Epochs | 10 |
| Compared frames | 600 |

## Voxel-Level Metrics

These are computed directly from predicted PVV voxels against ground-truth PVV voxels.

| Metric | Value |
|---|---:|
| False negative rate | 0.00048654 (0.0487%) |
| False positive rate | 0.00314675 (0.3147%) |
| Dice | 0.99229836 |


## Repo Video Metrics

These are computed using the repository video-metric pipeline.

| Metric | Value |
|---|---:|
| Video SSIM | 0.97852800 |
| PSNR | 37.943336 |
| VMAF | 93.446777 |
| FLIP | 0.05059883 |

