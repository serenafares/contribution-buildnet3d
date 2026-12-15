# Scene Illumination & Solar Heat Flux for BuildNet3D

Code and data for the bachelor project **"Solar Radiation Estimation via Relighting-Guided Scene Illumination Modeling"** (CIVIL 390, EPFL, June 2026), supervised by Prof. Olga Fink and Chenghao Xu.

📄 [**Project report (PDF)**](Report_Bachelor_Project.pdf) &nbsp;·&nbsp; 📊 [**Presentation slides (PDF)**](Projet%20bachelor.pdf)

This repository is a contribution to [BuildNet3D](https://github.com/EPFL-IMOS/buildnet3d). It extends the BuildNet3D `BlenderProc` image generator with **physically based, time-varying solar illumination**, and adds a pipeline that computes the **solar radiative heat flux** over each face of a semantic building mesh.

The project has two steps:

1. **Scene illumination.** Render the same building from the same viewpoints at every 30 minutes of a day, lit by a sun and sky that follow the real solar position and clear-sky irradiance at a given location.
2. **Solar radiation estimation.** Compute the incident and absorbed solar heat flux on every face of the building envelope, including shadows, and render it as heat maps and time-lapse videos.

<p align="center">
  <img src="renders/06h00/images/0011.png" width="24%">
  <img src="renders/12h00/images/0011.png" width="24%">
  <img src="renders/18h00/images/0011.png" width="24%">
  <img src="heatflux_video/incident/0176.png" width="24%">
</p>
<p align="center"><em>Camera pose 11 at 06:00, 12:00 and 18:00 UTC, and incident heat flux at 12:00 UTC (Lausanne, 21 June 2024).</em></p>

## Physical model

### Lighting (`generate.py`)

- **Solar position** from `pvlib` for any latitude, longitude, altitude and UTC time.
- **Two-component daylight model** using the Ineichen clear-sky model:
  - direct beam (DNI) → Blender `SUN` lamp,
  - diffuse sky (DHI) → Nishita procedural sky.
- **Sun colour** driven by solar elevation (warm at sunrise and sunset, white at noon).
- **Civil twilight handling**: the day is rendered between civil twilight bounds (solar zenith ≤ 96°), with a night-sky fallback.
- **Radiometric calibration**: a single scalar `k_sun` maps W/m² to Blender lamp energy; `nishita_fill_factor` and `shadow_fill_boost` couple the sky to the sun and soften shadows at golden hour.
- **Geometric consistency**: meteorological azimuth convention, OBJ → Blender axis remapping, and a `north_offset_deg` that aligns the mesh with geographic North (180° for `House.obj`).

### Heat flux (`heat_flux.py`)

For each face *i* of the mesh:

```
Incident irradiance   E_i = DNI · max(0, n_i · s) · shadow_i  +  DHI · (1 + cos θ_i) / 2    [W/m²]
Absorbed heat flux    q_i = α_i · E_i                                                       [W/m²]
```

where `n_i` is the outward face normal, `s` the unit vector toward the sun, `shadow_i` a ray-cast visibility test (BVH) from the face centroid toward the sun, `θ_i` the face tilt, and `α_i` the absorptivity of the face's semantic class:

| Class | Front / Back / East / West | Roof | Window | Door | Others |
|---|---|---|---|---|---|
| α | 0.75 (brick) | 0.90 (dark slate) | 0.10 (glass) | 0.80 (wood) | 0.75 |

Incident and absorbed maps share the same Turbo colour scale, so the two are directly comparable.

## Installation

The scripts are written to run inside a BuildNet3D checkout (they import `buildnet3d.utils` and default to `bproc_generator/data/example/House.obj`).

```bash
# Clone BuildNet3D and follow its installation instructions
git clone --recursive git@github.com:EPFL-IMOS/buildnet3d.git

# Copy this contribution into the generator folder
cp generate.py heat_flux.py video.py buildnet3d/bproc_generator/

# Extra dependencies
pip install blenderproc pvlib pandas h5py pillow tyro moviepy
```

## Usage

### 1. Render a full day of illumination

```bash
blenderproc run bproc_generator/generate.py \
    --latitude 46.5 --longitude 6.6 --altitude 400 \
    --date 2024-06-21 \
    --num-frames 20 \
    --output-path outputs/generated
```

Camera poses are sampled **once** and reused at every timestep, so each viewpoint can be compared across the day. Useful options: `--turbidity` (2 = very clear, 5 = hazy), `--k-sun`, `--north-offset-deg`, `--use-nishita-sky`, `--use-sun`. Run with `--help` for the full list.

### 2. Compute the solar heat flux

```bash
python bproc_generator/heat_flux.py \
    --latitude 46.5 --longitude 6.6 --date 2024-06-21 \
    --renders-path outputs/generated \
    --output-path outputs/heatflux \
    --pose-index 11 \
    --interval-minutes 3
```

`--renders-path` points to the output of step 1, from which the camera pose and intrinsics are read (existing files are never modified). A smaller `--interval-minutes` gives smoother videos.

### 3. Make time-lapse videos

```bash
# Plain video
ffmpeg -r 10 -i outputs/heatflux/incident/%04d.png -pix_fmt yuv420p outputs/heatflux/incident.mp4

# Video with a clock overlay (edit the folder paths and start/end times at the bottom of video.py)
python video.py
```

## Output structure

```
outputs/generated/                  # generate.py
├── day_summary.json                # solar position + DNI/DHI/GHI for every timestep
├── 10h00/
│   ├── images/      0000.png …           RGB
│   ├── depths/      0000_depth.png …     depth (mm, uint16)
│   ├── normals/     0000_normal.png …    surface normals
│   ├── semantics/   0000_mask.png …      semantic labels
│   ├── instances/   0000.png …           instance segmentation
│   └── meta_data.json                    camera poses, intrinsics, sun & irradiance
├── 10h30/
└── …

outputs/heatflux/                   # heat_flux.py
├── incident/   0000.png …          E_i, one frame per timestep
├── absorbed/   0000.png …          q_i, one frame per timestep
└── summary.json                    per-frame solar values and max flux
```

## What's in this repository

| Path | Content |
|---|---|
| `generate.py` | Physically based day-long BlenderProc renderer |
| `heat_flux.py` | Per-face incident and absorbed solar heat flux, shadows, heat-map rendering |
| `video.py` | Turns image sequences into MP4 videos with a time overlay |
| `renders/` | Full-day renders of `House.obj`, Lausanne (46.5° N, 6.6° E), 21 June 2024: 34 timesteps from 03:30 to 20:00 UTC × 20 camera poses, with RGB, depth, normals, semantics, instances and per-timestep heat flux maps (`heatflux/`) |
| `day_summary.json` | Solar table for the renders above |
| `heatflux_video/`, `heatflux_video2/`, `heatflux_video3/` | Heat flux frames and videos (incident and absorbed) for camera poses 11, 17 and 3, 21 June 2024, one frame every 3 minutes |
| `rgb/`, `rgb2/`, `rgb3/` | RGB frame sequences for the RGB time-lapse videos |
| `heatflux_colorbar.png` | Colour scale for the heat flux maps |
| [`Report_Bachelor_Project.pdf`](Report_Bachelor_Project.pdf) | Full project report |
| [`Projet bachelor.pdf`](Projet%20bachelor.pdf) | Project presentation slides |

## Acknowledgements

This work builds on [BuildNet3D](https://github.com/EPFL-IMOS/buildnet3d) and its multi-modal image generator, developed at the EPFL Intelligent Maintenance and Operations Systems (IMOS) lab. Many thanks to Prof. Olga Fink and Chenghao Xu for supervising the project.

## Citation

If you use this work, please also cite the original BuildNet3D paper:

```bibtex
@article{XU2025112731,
      title = {Exploiting semantic scene reconstruction for estimating building envelope characteristics},
      journal = {Building and Environment},
      volume = {275},
      pages = {112731},
      year = {2025},
      issn = {0360-1323},
      doi = {https://doi.org/10.1016/j.buildenv.2025.112731},
      url = {https://www.sciencedirect.com/science/article/pii/S0360132325002136},
      author = {Chenghao Xu and Malcolm Mielle and Antoine Laborde and Ali Waseem and Florent Forest and Olga Fink},
}
```
