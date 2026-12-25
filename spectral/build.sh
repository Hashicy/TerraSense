#!/bin/sh
# Run from the repository root after generating the sample GeoTIFFs.
set -eu
Q=/Applications/QGIS-final-4_0_3.app/Contents
export PYTHONHOME="$Q/Resources"
export PYTHONPATH="$Q/Resources/python3.11:$Q/Resources/python3.11/site-packages:$Q/Resources/python3.11/lib-dynload"
export QT_PLUGIN_PATH="$Q/PlugIns" QT_QPA_PLATFORM=offscreen PROJ_DATA="$Q/Resources/qgis/proj"
"$Q/MacOS/python3.12" scripts/portable.py
cd spectral
"$Q/MacOS/python3.12" build.py
