#!/usr/bin/env bash
# Idempotent setup for a fresh cloud session.
set -e
cd "$(dirname "$0")"
(cd engine_3d && npm install --silent three@0.170 topojson-client world-atlas)
python3 -c "import numpy" 2>/dev/null || pip install -q numpy
echo "setup done"
