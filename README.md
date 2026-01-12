# Visual Tracking - VINS-Fusion Docker Environment

**Docker Image:** `bonaiserve/visual_tracking:latest`

This Docker setup provides a complete ROS2 Humble environment with:
- Orbbec SDK ROS2 driver
- RealSense SDK ROS2 driver
- VINS-Fusion ROS2 (with Humble compatibility fixes)
- visualtracking package
- All dependencies (Ceres Solver, etc.)

## Quick Start

### 1. Pull or Build the Docker image

**Pull from Docker Hub:**
```bash
docker pull bonaiserve/visual_tracking:latest
```

**Or build locally:**
```bash
docker compose build
```

### 2. Run the container

```bash
# Orbbec camera
docker compose up orbbec

# RealSense camera
docker compose up realsense

# RealSense stereo (no IMU)
docker compose up realsense_stereo

# Development shell
docker compose run --rm dev
```

### 3. Access the container

```bash
docker exec -it vins_orbbec bash
```

### 4. Launch VINS with camera

Inside the container:

```bash
# Test camera only
ros2 launch visualtracking orbbec_test.launch.py

# Launch VINS with camera
ros2 launch visualtracking vins_orbbec.launch.py
```

## Container Management

**Start container:**
```bash
docker compose up -d orbbec
```

**Stop container:**
```bash
docker compose down
```

**View logs:**
```bash
docker compose logs -f
```

**Rebuild after changes:**
```bash
docker compose build --no-cache
```

## Accessing Camera

The container runs in privileged mode with:
- `/dev` mounted for USB device access
- Host network mode for ROS2 communication
- USB devices passed through

## Troubleshooting

**Camera not found:**
- Check USB connection: `lsusb | grep Orbbec` or `lsusb | grep RealSense`
- Replug camera or restart container

**GUI not working:**
- Run `xhost +local:docker` on host
- Check DISPLAY variable is set

**ROS2 nodes not communicating:**
- Container uses host network mode
- Check ROS_DOMAIN_ID matches (default: 0)

## Publishing to Docker Hub

**Tag and push an image:**
```bash
# Tag with architecture
docker tag bonaiserve/visual_tracking:latest bonaiserve/visual_tracking:x86
docker push bonaiserve/visual_tracking:x86

# For ARM builds
docker tag bonaiserve/visual_tracking:latest bonaiserve/visual_tracking:arm64
docker push bonaiserve/visual_tracking:arm64
```

**Create multi-arch manifest:**
```bash
docker manifest create bonaiserve/visual_tracking:latest \
    bonaiserve/visual_tracking:x86 \
    bonaiserve/visual_tracking:arm64

docker manifest push bonaiserve/visual_tracking:latest
```

**Update existing manifest (e.g., add arm64 later):**
```bash
docker push bonaiserve/visual_tracking:arm64

docker manifest create --amend bonaiserve/visual_tracking:latest \
    bonaiserve/visual_tracking:x86 \
    bonaiserve/visual_tracking:arm64

docker manifest push bonaiserve/visual_tracking:latest
```
