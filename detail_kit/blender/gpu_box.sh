#!/bin/bash
# Runs ON a rented GPU box: installs Blender + our textures, then renders a frame range with OptiX.  gpu_box.sh setup | render SCRIPT ARGS...
cd /workspace/kit/blender 2>/dev/null || true
case $1 in
 setup) python3 --version; pip install -q uv; uv venv -q --python 3.13 /workspace/bv; uv pip install -q --python /workspace/bv/bin/python bpy==5.2.6 numpy; /workspace/bv/bin/python -c "import bpy; from kit import *; reset(64,64,1); print('render device:', gpu())";;
 render) shift; nohup /workspace/bv/bin/python "$@" > /workspace/render_$$.log 2>&1 & echo started;;
esac
