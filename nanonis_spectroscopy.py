import math
import re
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import matplotlib.font_manager as fm
import nanonispy2 as nap

from mpl_toolkits.axes_grid1.anchored_artists import AnchoredSizeBar

"""
=====================================================================
 STM/AFM Image + STS/Z Spectroscopy Plotting Tool for Nanonis Data
=====================================================================

This script overlays the positions of STS or Z-spectroscopy
measurements on an STM/AFM scan image and plots the corresponding
spectra in a separate panel.

Supported file formats:
    .sxm : Nanonis microscopy images
    .dat : Nanonis spectroscopy measurements

INSTRUCTIONS

1. Configure the input parameters below.
2. Set the data directory, image filename and spectroscopy prefix.
3. Select the spectroscopy type and microscopy channel.
4. Select individual spectroscopy points or leave the list empty.
5. Run the script.

Channel names may vary between Nanonis software versions and
experimental configurations. Inspect the original data headers
and adapt the channel names if necessary.
"""

# ===============================================================
# INPUT PARAMETERS
# ===============================================================

# Spectroscopy signal:
# 1 = Lock-in X channel
# 2 = Lock-in Y channel
# Interpretation depends on the experimental configuration.
signal = 1

# Spectroscopy type:
# 0 = Bias spectroscopy
# 1 = Z-spectroscopy
typeplot = 0

# Microscopy image channel:
# 1 = Current
# 2 = Z (topographic height)
# 3 = Frequency shift
# 4 = Excitation
channel = 3

# Vertical separation between bias spectroscopy curves.
separation_spec = 0

# Spectroscopy points to include:
# []              = all available points
# [0, 1, 2]       = selected points
# list(range(10)) = first ten points
spectr_points = []

# Scale bar length in nanometers.
image_scale_nm = 0.5

# ===============================================================
# PATH AND FILE SETUP
# ===============================================================

folder = r"path/to/experimental/data"

image = "image_name.sxm"

# Common prefix of the spectroscopy filenames.
# Example:
# STS_Au_0001.dat
# STS_Au_0002.dat
# prefix = "STS_Au_0"

data = "spectroscopy_0"

# ===============================================================
# FILE DISCOVERY
# ===============================================================

folder_path = Path(folder)

if not folder_path.is_dir():
    raise FileNotFoundError(
        f"Data directory not found: {folder_path}"
    )

if signal not in (1, 2):
    raise ValueError("signal must be 1 or 2.")

if typeplot not in (0, 1):
    raise ValueError("typeplot must be 0 or 1.")

if channel not in (1, 2, 3, 4):
    raise ValueError("channel must be between 1 and 4.")

if image_scale_nm <= 0:
    raise ValueError("image_scale_nm must be positive.")

# Locate the selected microscopy image.

image_files = [
    p for p in folder_path.rglob("*")
    if p.is_file() and p.name == image
]

if not image_files:
    raise FileNotFoundError(
        f"Image file not found: {image}"
    )

if len(image_files) > 1:
    raise ValueError(
        "Multiple images with the same filename were found. "
        "Please select a more specific data directory."
    )

image_path = image_files[0]


def natural_sort_key(path):
    """Sort numbered filenames in numerical order."""

    parts = re.split(r"(\d+)", path.name.lower())

    return [
        int(part) if part.isdigit() else part
        for part in parts
    ]


# Locate spectroscopy files.

spectroscopy_files = sorted(
    [
        p for p in folder_path.rglob("*")
        if p.is_file()
        and p.suffix.lower() == ".dat"
        and p.name.startswith(data)
    ],
    key=natural_sort_key
)

if not spectroscopy_files:
    raise FileNotFoundError(
        f"No spectroscopy files found with prefix: {data}"
    )

# Select spectroscopy measurements.

selected_points = (
    list(range(len(spectroscopy_files)))
    if len(spectr_points) == 0
    else list(spectr_points)
)

for index in selected_points:
    if index < 0 or index >= len(spectroscopy_files):
        raise IndexError(
            f"Invalid spectroscopy index: {index}"
        )

print(f"Image: {image_path.name}")
print(f"Spectroscopy files: {len(spectroscopy_files)}")
print(f"Selected spectra: {len(selected_points)}")

# ===============================================================
# READ SPECTROSCOPY DATA
# ===============================================================

spectra = []

for index in selected_points:

    file_path = spectroscopy_files[index]
    f = nap.read.Spec(str(file_path))

    record = {
        "filename": file_path.name,
        "x": float(f.header["X (m)"]),
        "y": float(f.header["Y (m)"])
    }

    # Bias spectroscopy
    if typeplot == 0:

        record["bias"] = np.array(
            f.signals["Bias calc (V)"]
        )

        # JT Nanonis channel convention
        if "Frequency Shift (Hz)" in f.signals:

            record["conductance"] = np.array(
                f.signals["Input 3 (V)"]
            )

        # Q+ Nanonis channel convention
        else:

            lockin_channel = (
                "LI Demod 1 X (A)"
                if signal == 1
                else "LI Demod 1 Y (A)"
            )

            record["conductance"] = np.array(
                f.signals[lockin_channel]
            )

    # Z-spectroscopy
    else:

        record["zrel"] = np.array(
            f.signals["Z rel (m)"]
        )

        if "Frequency Shift (Hz)" in f.signals:

            record["fshift"] = np.array(
                f.signals["Frequency Shift (Hz)"]
            )

        else:

            record["fshift"] = np.array(
                f.signals["OC M1 Freq. Shift (Hz)"]
            )

    spectra.append(record)

# ===============================================================
# READ MICROSCOPY IMAGE
# ===============================================================

a = nap.read.Scan(str(image_path))

pixels = np.asarray(
    a.header["scan_pixels"],
    dtype=int
)

# Preserve the original scan geometry conventions.

if "OC_M1_Freq._Shift" in a.signals:

    offset = a.header["scan_offset"]
    scanrange = a.header["scan_range"]

    xcenter = float(offset[0])
    ycenter = float(offset[1])

    xwidth = float(scanrange[0])
    yheight = float(scanrange[1])

else:

    scanfield = a.header["scan>scanfield"].split(";")

    xcenter = float(scanfield[0])
    ycenter = float(scanfield[1])

    xwidth = float(scanfield[2])
    yheight = float(scanfield[3])

angle = math.radians(
    180 + float(a.header["scan_angle"])
)

direction = a.header["scan_dir"]

# Pixel density in pixels per meter.

xl = pixels[0] / xwidth
yl = pixels[1] / yheight

# Physical coordinates of the scan origin.

x0 = xcenter - xwidth / 2
y0 = ycenter - yheight / 2

# ===============================================================
# COORDINATE TRANSFORMATION
# ===============================================================

xspec = np.array(
    [record["x"] for record in spectra]
)

yspec = np.array(
    [record["y"] for record in spectra]
)

xval = (xspec - x0) * xl
yval = (yspec - y0) * yl

# Rotate spectroscopy positions into image coordinates.
# The original rotation convention is preserved.

cx = xwidth * xl / 2
cy = yheight * yl / 2

xpixel = cx - (
    np.cos(angle) * (xval - cx)
    - np.sin(angle) * (yval - cy)
)

ypixel = cy - (
    np.sin(angle) * (xval - cx)
    + np.cos(angle) * (yval - cy)
)

# Keep only spectroscopy measurements inside the image.

valid_spectra = []

for i, record in enumerate(spectra):

    if (
        0 <= xpixel[i] < pixels[0]
        and 0 <= ypixel[i] < pixels[1]
    ):

        record["xpixel"] = xpixel[i]
        record["ypixel"] = ypixel[i]

        valid_spectra.append(record)

print(f"Spectra inside image: {len(valid_spectra)}")

if not valid_spectra:
    print("Warning: No selected spectra fall inside the image.")

# ===============================================================
# SELECT MICROSCOPY CHANNEL
# ===============================================================

channel_options = {

    1: ("Current", "Current"),

    2: ("Z", "STM / Topography"),

    3: ("OC_M1_Freq._Shift", "Frequency shift"),

    4: ("OC_M1_Excitation", "Excitation")

}

channel_name, title = channel_options[channel]

if channel_name not in a.signals:

    raise KeyError(
        f"Image channel '{channel_name}' not found.\n"
        f"Available channels: {list(a.signals.keys())}"
    )

plot = np.asarray(
    a.signals[channel_name]["forward"]
)

# Preserve the original image orientation convention.
# The topography channel is treated differently in the
# original implementation.

if direction != "up" and channel != 2:
    plot = plot[::-1]

# ===============================================================
# PLOTTING
# ===============================================================

fig = plt.figure(figsize=(20, 20))

if pixels[0] > pixels[1]:

    ax1 = fig.add_subplot(211)
    ax2 = fig.add_subplot(212)

else:

    ax1 = fig.add_subplot(221)
    ax2 = fig.add_subplot(222)

# Microscopy image.

ax1.imshow(
    plot,
    interpolation="none",
    origin="lower"
)

ax1.tick_params(
    left=False,
    right=False,
    bottom=False,
    labelleft=False,
    labelbottom=False
)

ax1.set_title(title, fontsize=22)

# Physical scale bar.

fontprops = fm.FontProperties(size=25)

scalebar = AnchoredSizeBar(
    ax1.transData,
    (xl * 1e-9) * image_scale_nm,
    f"{image_scale_nm:g} nm",
    "lower right",
    pad=0.3,
    color="white",
    frameon=False,
    size_vertical=2,
    fontproperties=fontprops
)

ax1.add_artist(scalebar)

# Match the marker color to its corresponding spectrum.

colors = plt.rcParams[
    "axes.prop_cycle"
].by_key()["color"]

for i, record in enumerate(valid_spectra):

    color = colors[i % len(colors)]

    # Spectroscopy acquisition position.

    ax1.plot(
        record["xpixel"],
        record["ypixel"],
        "o",
        color=color,
        markersize=12,
        path_effects=[
            pe.Stroke(linewidth=5, foreground="white"),
            pe.Normal()
        ]
    )

    # Bias spectroscopy.

    if typeplot == 0:

        ax2.plot(
            record["bias"] * 1000,
            record["conductance"] + i * separation_spec,
            color=color,
            linewidth=2
        )

    # Z-spectroscopy.

    else:

        ax2.plot(
            record["zrel"] * 1e9,
            record["fshift"],
            color=color,
            linewidth=2.5
        )

# Axis labels.

if typeplot == 0:

    ax2.set_xlabel(
        "Bias [mV]",
        fontsize=22
    )

    ax2.set_ylabel(
        "Spectroscopy signal [a.u.]",
        fontsize=22
    )

else:

    ax2.set_xlabel(
        "Z rel [nm]",
        fontsize=22
    )

    ax2.set_ylabel(
        "Frequency shift [Hz]",
        fontsize=22
    )

ax2.tick_params(
    axis="both",
    labelsize=20
)

plt.tight_layout()
plt.show()
