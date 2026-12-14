# STM/AFM Image and Spectroscopy Analysis

Python-based tool for processing and visualizing experimental scanning tunneling microscopy (STM), atomic force microscopy (AFM) and spectroscopy data acquired with Nanonis systems.

<p align="center">
  <img src="AFM_STS_image_nanonis(1).png" width="800" alt="Combined AFM image and spectroscopy visualization">
</p>

## Overview

Scanning probe microscopy provides spatially resolved information about the electronic, structural and physical properties of materials at the atomic scale.

This project combines microscopy images and local spectroscopy measurements within a unified visualization, allowing individual spectra to be directly associated with their acquisition positions.

The tool was developed for experimental research involving atomic-scale characterization, scanning probe microscopy and quantum materials.

## Features

- Reading Nanonis scan files (.sxm).
- Reading Nanonis spectroscopy files (.dat).
- Automatic discovery of spectroscopy files.
- Extraction of experimental signals and acquisition coordinates.
- Spatial mapping of spectroscopy measurements onto microscopy images.
- Coordinate transformation accounting for scan dimensions, offsets and rotation.
- Scanning tunneling spectroscopy (STS).
- Distance-dependent spectroscopy (Z-spectroscopy).
- Visualization of differential conductance and frequency shift.
- Selection of individual spectroscopy measurements.
- Adjustable vertical separation of bias spectroscopy curves.
- Physical scale bars in nanometers.
- Handling of selected Nanonis channel naming conventions.

## Example results

<p align="center">
  <img src="stm_sts(1).png" width="800" alt="STM image and spatially resolved spectroscopy">
</p>

The combined visualization connects local spectroscopic measurements with their spatial context, facilitating the interpretation of experimental data.

## Supported data

| File format | Description |
|---|---|
| .sxm | Nanonis scanning probe microscopy image |
| .dat | Nanonis spectroscopy measurement |

Available microscopy channels include:

- Tunneling current
- Topographic height
- Frequency shift
- Excitation

Spectroscopy channels include lock-in amplifier signals, current, bias voltage, frequency shift and relative tip-sample displacement.

Channel availability depends on the experimental configuration and Nanonis software version.

## Computational methodology

The analysis workflow consists of:

1. Discovering experimental image and spectroscopy files.
2. Reading data and acquisition metadata using nanonispy2.
3. Extracting spectroscopy positions in physical coordinates.
4. Transforming physical coordinates into image pixel coordinates.
5. Accounting for scan rotation and acquisition direction.
6. Selecting spectroscopy measurements within the image.
7. Generating combined spatial and spectroscopic visualizations.

## Installation

The project requires Python 3 and the following libraries:

- NumPy
- Matplotlib
- nanonispy2

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Open `nanonis_spectroscopy.py` in your preferred Python environment.

Configure the input parameters at the beginning of the script:

```python
folder = r"path/to/experimental/data"
image = "image_name.sxm"
data = "spectroscopy_0"

signal = 1
typeplot = 0
channel = 3

separation_spec = 0
spectr_points = []
image_scale_nm = 0.5
```

Run the script:

```bash
python nanonis_spectroscopy.py
```

Alternatively, execute the script in a Jupyter Notebook.

## Configuration

| Parameter | Description |
|---|---|
| folder | Directory containing experimental data |
| image | Nanonis scan filename |
| data | Shared prefix of spectroscopy filenames |
| signal | Lock-in signal selection, depending on the available channels |
| typeplot | 0: bias spectroscopy; 1: Z-spectroscopy |
| channel | 1: current; 2: height; 3: frequency shift; 4: excitation |
| separation_spec | Vertical separation between bias spectroscopy curves |
| spectr_points | Indices of selected spectroscopy measurements |
| image_scale_nm | Physical scale bar length in nanometers |

An empty `spectr_points` list selects all discovered spectroscopy measurements.

## Scientific applications

- Atomic-scale material characterization.
- Surface science and molecular nanostructures.
- Local electronic structure measurements.
- Experimental quantum magnetism.
- Spatially resolved spectroscopy.
- Correlation between microscopy contrast and spectroscopic signals.
- Scientific data exploration and visualization.

## Repository structure

| File | Description |
|---|---|
| `nanonis_spectroscopy.py` | Experimental data processing and visualization |
| `AFM_STS_image_nanonis.png` | Example experimental visualization |
| `stm_sts.png` | Additional microscopy and spectroscopy example |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Git exclusion rules |
| `README.md` | Project documentation |

## Limitations

The script was developed for specific experimental configurations. Nanonis channel names and metadata structures may vary between instruments and software versions.

Users may need to adapt channel names and coordinate conventions to their own experimental setup.

The interpretation of lock-in signals as differential conductance or higher derivatives depends on the experimental acquisition settings and calibration.

The repository contains example visualizations but does not include the underlying experimental datasets.

## Author

Andrés Pinar Solé, PhD

Experimental physics, scanning probe microscopy, scientific programming and experimental data analysis.

[GitHub profile](https://github.com/APinarSole) | [Personal website](https://andrespinarsole.wordpress.com/)
