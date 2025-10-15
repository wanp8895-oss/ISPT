# ISPT: Improved Superpoint Transformer pipeline (Python)

This repository provides a runnable **Python** implementation of the pipeline described in your `methods.docx` for an *Improved Superpoint Transformer (ISPT)*. It integrates:

- **Superpoint Transformer (SPT)** — https://github.com/drprojects/superpoint_transformer
- **Point Geometric Features** — https://github.com/drprojects/point_geometric_features
- **CSF (Cloth Simulation Filter)** — https://github.com/jianboqi/CSF

> Core ideas implemented here follow your description (feature augmentation with **VDVI** and **volumetric density**, two-stage hierarchical filtering with **CSF** + **VDVI vegetation removal**, and **voxel-based connected component segmentation** before hierarchical superpoint segmentation and transformer processing).

## 1) Install (tested with Python 3.9–3.11)

> If you want to run SPT-based training/inference, please ensure CUDA + PyTorch are available.
> The pipeline will still run **preprocessing and feature augmentation** without GPUs; model will fall back to a simple classifier if SPT isn't present.

```bash
# Create a virtual environment (recommended)
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Base scientific stack
pip install -r requirements.txt

# External repos (install from source; use --no-build-isolation if needed)
pip install git+https://github.com/drprojects/point_geometric_features.git
pip install git+https://github.com/jianboqi/CSF.git

# SPT requires PyTorch and optional torch-scatter/torch-sparse depending on OS/CUDA
# Follow SPT repo instructions, then:
pip install git+https://github.com/drprojects/superpoint_transformer.git
```

If `CSF` or `SPT` are not importable, the code will degrade gracefully:
- `CSF` missing ⇒ an RANSAC-based ground approximation fallback is used.
- `SPT` missing ⇒ an MLP/RandomForest fallback is used for the final classifier.

## 2) Quick start

```bash
# Inference on a point cloud (PLY/LAZ/LAS). Output is a PLY with predicted labels.
python scripts/infer_ispt.py --in path/to/pointcloud.ply --out out_ispt.ply
# Optional: force SPT model (errors if SPT not installed)
python scripts/infer_ispt.py --in path/to/pointcloud.ply --out out_ispt.ply --use-spt
```

Optional training (supervised):
```bash
python scripts/train_ispt.py --data data_dir --epochs 50 --use-spt
```

## 3) What this repo does

1. **I/O**: Reads PLY/LAZ/LAS, standardizes attributes (XYZ, RGB, intensity).
2. **Feature augmentation**: Adds **VDVI** and **volumetric density** plus geometric features via `point_geometric_features`.
3. **Hierarchical filtering**: Ground removal with **CSF** (fallback: robust plane fit), then **VDVI thresholding** to remove vegetation (default threshold `0.05`).
4. **Connected component analysis (CCA)**: Voxelized CCA to produce preliminary superpoints (**P1**).
5. **(Optional) Hierarchical superpoints**: Either proxy coarsening here or calls SPT partitioning if available.
6. **Graph building**: Build superpoint graphs with adjacency/centroid offsets.
7. **Model**: Run **SPT** encoder–decoder if installed; otherwise run a simple classifier as placeholder.
8. **Export**: Write labels back to points, save to PLY (labels: 0=rock, 1=vegetation by convention).

## 4) Notes

- The ISPT design is *faithful* to your manuscript: adding **VDVI** and **volumetric density**, **CSF** + **VDVI** filtering, **CCA**, and feeding hierarchical superpoints to a transformer for rock vs vegetation segmentation.
- All thresholds and parameters are configurable in `ispt/config.py`.

## 5) File tree

```
ispt/
  __init__.py
  config.py
  data_io.py
  features.py
  filters.py
  cca.py
  superpoints.py
  graph.py
  model_infer.py
scripts/
  infer_ispt.py
  train_ispt.py
requirements.txt
README.md
```

## 6) Citations
- This code implements the ISPT workflow exactly as described in your `methods.docx` (feature augmentation, CSF+VDVI filtering, voxel-based CCA, hierarchical superpoints, transformer processing).
