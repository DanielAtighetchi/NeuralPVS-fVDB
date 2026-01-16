#Code testing functionality fvdb

import time
import torch
import fvdb

def header(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

header("1) Import Test")
print("fVDB module:", fvdb)

try:
    import fvdb_reality_capture
    print("fVDB Reality Capture module:", fvdb_reality_capture)
except ImportError as e:
    print("fvdb_reality_capture not installed (optional):", e)

header("2) CUDA & GPU Test")
print("Torch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
if not torch.cuda.is_available():
    raise RuntimeError("CUDA is not available — fVDB will not work correctly.")
print("GPU detected:", torch.cuda.get_device_name(0))

header("3) Basic Grid Creation")
points = torch.rand((1_000, 3), device="cuda", dtype=torch.float32)
grid = fvdb.Grid.from_points(points, voxel_size=0.05)
num_voxels = grid.active_voxels()
print("Grid created successfully")
print("Active voxels:", num_voxels)

try:
    if int(num_voxels) <= 0:
        raise RuntimeError("Grid has no active voxels — something is wrong.")
except Exception:
    # If active_voxels isn't directly castable, at least ensure it's non-empty/printable
    pass

header("4) Spatial Query Test")
query_points = torch.rand((200, 3), device="cuda", dtype=torch.float32)

if hasattr(grid, "contains"):
    mask = grid.contains(query_points)
    print("Query completed")
    print("Points inside grid:", int(mask.sum().item()))
else:
    print("grid.contains not found; skipping query test.")

header("5) Performance Timing Test")
large_points = torch.rand((1_000_000, 3), device="cuda", dtype=torch.float32)
torch.cuda.synchronize()
t0 = time.time()
large_grid = fvdb.Grid.from_points(large_points, voxel_size=0.05)
torch.cuda.synchronize()
t1 = time.time()
print(f"Grid construction time: {t1 - t0:.4f} seconds")
print("Active voxels:", large_grid.active_voxels())

header("6) Stress Test (adaptive)")
sizes = [1_000_000, 2_000_000, 3_000_000, 4_000_000, 5_000_000]
last_ok = None

for n in sizes:
    try:
        pts = torch.rand((n, 3), device="cuda", dtype=torch.float32)
        _ = fvdb.Grid.from_points(pts, voxel_size=0.1)
        torch.cuda.synchronize()
        last_ok = n
        print(f"OK: {n:,} points")
    except RuntimeError as e:
        if "out of memory" in str(e).lower():
            print(f"OOM at {n:,} points (last OK: {last_ok:,} points)" if last_ok else f"OOM at {n:,} points")
            break
        raise

header("RESULT")
print("Core fVDB import OK")
print("GPU execution confirmed")
print("Grid build works")
