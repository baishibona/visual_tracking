#!/bin/bash

# Build script for VINS-Orbbec Docker image

set -e

echo "========================================="
echo "Building iServe Tracking Docker Image"
echo "========================================="
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Build the Docker image
echo "[1/2] Building Docker image..."
# Build from docker directory (all paths are relative)
docker build -f Dockerfile -t iserve/tracking:latest .

echo ""
echo "========================================="
echo "✓ Build Complete!"
echo "========================================="
echo ""
echo "To run the container:"
echo "  cd ~/orbbec_workspace/docker"
echo "  docker-compose up -d"
echo "  docker exec -it iserve_tracking bash"
echo ""
echo "Inside container, run:"
echo "  ros2 launch vins_orbbec_launch vins_orbbec.launch.py"
echo ""
