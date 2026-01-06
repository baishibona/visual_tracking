# iServe Tracking - VINS-Fusion + Orbbec Docker Environment

**Docker Image:** `iserve/tracking:latest`

This Docker setup provides a complete ROS2 Humble environment with:
- Orbbec SDK ROS2 driver
- VINS-Fusion ROS2 (with Humble compatibility fixes)
- vins_orbbec_launch package
- All dependencies (Ceres Solver, etc.)

## Quick Start

### 1. Build the Docker image

```bash
cd ~/orbbec_workspace/docker
chmod +x build.sh run.sh
./build.sh
```

This will:
- Build the Docker image with all dependencies
- Compile Orbbec driver
- Compile VINS-Fusion
- Build vins_orbbec_launch package

### 2. Run the container

```bash
./run.sh
```

### 3. Access the container

```bash
docker exec -it iserve_tracking bash
```

### 4. Launch VINS with Orbbec camera

Inside the container:

```bash
# Test camera only
ros2 launch vins_orbbec_launch orbbec_test.launch.py

# Launch VINS with camera
ros2 launch vins_orbbec_launch vins_orbbec.launch.py
```

### 5. Visualize in RViz2

In another terminal:

```bash
docker exec -it vins_orbbec bash
rviz2 -d /ros2_ws/install/vins_orbbec_launch/share/vins_orbbec_launch/rviz/vins_visualization.rviz
```

## Container Management

**Start container:**
```bash
docker-compose up -d
```

**Stop container:**
```bash
docker-compose down
```

**View logs:**
```bash
docker-compose logs -f
```

**Rebuild after changes:**
```bash
docker-compose build --no-cache
```

## Accessing Camera

The container runs in privileged mode with:
- `/dev` mounted for USB device access
- Host network mode for ROS2 communication
- USB devices passed through

Make sure udev rules are installed on the host:
```bash
cd ~/orbbec_workspace/OrbbecViewer_v1.10.27_202509260133_linux_x64_release/script
sudo bash install_udev_rules.sh
```

## Development

The `vins_orbbec_launch` package is mounted from the host:
- Edit files on host: `~/ros2_ws/src/vins_orbbec_launch/`
- Rebuild inside container:
  ```bash
  cd /ros2_ws
  colcon build --packages-select vins_orbbec_launch
  source install/setup.bash
  ```

## Troubleshooting

**Camera not found:**
- Check USB connection: `lsusb | grep Orbbec`
- Verify udev rules are installed on host
- Replug camera or restart container

**GUI not working:**
- Run `xhost +local:docker` on host
- Check DISPLAY variable is set

**ROS2 nodes not communicating:**
- Container uses host network mode
- Check ROS_DOMAIN_ID matches (default: 0)
