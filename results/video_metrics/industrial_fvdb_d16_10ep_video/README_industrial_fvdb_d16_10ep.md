# Industrial Clean fvdb Results

## Experiment Setup

| Field | Value |
|---|---|
| Scene | Industrial clean |
| Backend | fvdb |
| Model | OACNNsInterleaved |
| Interleaver d | 16 |
| Epochs | 10 |
| Compared frames | 600 |

## Voxel-Level Metrics

These are computed directly from predicted PVV voxels against ground-truth PVV voxels.

| Metric | Value |
|---|---:|
| False negative rate | 0.00061132 (0.0611%) |
| False positive rate | 0.00297566 (0.2976%) |
| Dice | 0.99269353 |



## Repo Video Metrics

These are computed using the repository video-metric pipeline.

| Metric | Value |
|---|---:|
| Video SSIM | 0.97806800 |
| PSNR | 37.535405 |
| VMAF | 93.059299 |
| FLIP | 0.05094023 |


