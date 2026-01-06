#!/bin/bash

# Run script for VINS-Orbbec Docker container

set -e

# Change to script directory
cd "$(dirname "$0")"

# Allow X11 forwarding
xhost +local:docker

echo "Starting iServe Tracking container..."
docker-compose up -d

echo ""
echo "Container started! To access:"
echo "  docker exec -it iserve_tracking bash"
echo ""
echo "To stop:"
echo "  docker-compose down"
echo ""
