
# Code to test out fvdb grid

import time
import torch
import fvdb


def header(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)



#Displays versions of torch, CUDA, GPU
def cuda_info() -> None:
    print("torch:", torch.__version__)
    print("cuda available:", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("gpu:", torch.cuda.get_device_name(0))

# Measures the execution time of a GPU operation by synchronizing CUDA before and after execution.
def time_cuda(fn, *args, **kwargs):
    """Accurate GPU timing (CUDA ops are async by default)."""
    torch.cuda.synchronize()
    t0 = time.time()
    out = fn(*args, **kwargs)
    torch.cuda.synchronize()
    t1 = time.time()
    return out, (t1 - t0)

# Generates uniformly distributed 3D points within the unit cube [0,1]^3.
def gen_uniform_points(n: int, device="cuda") -> torch.Tensor:
    """Uniform points in the unit cube."""
    return torch.rand((n, 3), device=device)

# Generates a clustered 3D point cloud using a Gaussian distribution around a given center.
def gen_clustered_points(n: int, center=(0.5, 0.5, 0.5), std=0.05, device="cuda") -> torch.Tensor:
    """Gaussian cluster around a center, clipped to [0, 1]."""
    c = torch.tensor(center, device=device).view(1, 3)
    pts = c + torch.randn((n, 3), device=device) * std
    return pts.clamp_(0.0, 1.0)

# Builds an fVDB sparse voxel grid from a point cloud and returns the grid and build time.
def build_grid(points: torch.Tensor, voxel_size: float):
    """Build an fVDB grid from points. Returns (grid, seconds)."""
    grid, secs = time_cuda(fvdb.Grid.from_points, points, voxel_size=voxel_size)
    return grid, secs

# Constructs grids for multiple voxel sizes and prints build time and active voxel counts.
def sweep_voxel_sizes(points: torch.Tensor, voxel_sizes: list[float], label: str) -> None:
    header(f"Voxel size sweep: {label}")
    print(f"points: {points.shape[0]:,}  device: {points.device}")

    for vs in voxel_sizes:
        grid, secs = build_grid(points, vs)
        active = grid.active_voxels()

        print(f"voxel_size={vs:<6}  build_time={secs:>7.4f}s  active_voxels={active}")

# Orchestrates the full demo by generating point clouds, building grids, and reporting results.
def main():
    header("fVDB Grid Demo — Core Data Structure Exploration")
    cuda_info()

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for this demo (fVDB runs on GPU).")

    n_points = 1_000_000
    voxel_sizes = [0.2, 0.1, 0.05, 0.02]

    header("Generating point clouds")
    uniform = gen_uniform_points(n_points)
    clustered = gen_clustered_points(n_points, std=0.03)

    sweep_voxel_sizes(uniform, voxel_sizes, "Uniform cube [0,1]^3")
    sweep_voxel_sizes(clustered, voxel_sizes, "Clustered Gaussian (std=0.03)")

    header("Takeaways (expected trends)")
    print("- Smaller voxel_size -> typically MORE active voxels and LONGER build time.")
    print("- Clustered points tend to activate fewer voxels than uniform points at the same voxel_size.")
    print("- This exploration helps choose voxel sizes for fair benchmarks later.")


if __name__ == "__main__":
    main()
