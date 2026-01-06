# VINS-Fusion with Orbbec Gemini 335L

This package provides ROS2 launch files and configurations for running VINS-Fusion (or similar VIO systems) with the Orbbec Gemini 335L camera, similar to how it's done with RealSense cameras.

## Features

- Launch files for Orbbec Gemini 335L camera with VINS-optimized settings
- Pre-configured for stereo visual-inertial odometry (VIO)
- IMU integration (accel + gyro at 200Hz)
- Camera calibration configuration templates

## Prerequisites

### 1. Install Dependencies

First, install the required ROS2 packages:

```bash
sudo apt install -y \
    ros-humble-image-publisher \
    nlohmann-json3-dev \
    libaprutil1-dev
```

### 2. Install Orbbec Camera Driver

The OrbbecSDK_ROS2 is already cloned in your workspace. Build it:

```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select orbbec_camera_msgs orbbec_camera
source install/setup.bash
```

### 3. Install Orbbec Viewer udev Rules

For proper camera access without sudo:

```bash
cd ~/orbbec_workspace/OrbbecViewer_v1.10.27_202509260133_linux_x64_release/script
sudo bash install_udev_rules.sh
```

Then reconnect your camera or reboot.

### 4. Install VINS-Fusion (Optional - ROS2 Port)

If you want to run VINS-Fusion, you'll need a ROS2 port. Some options:

- [VINS-Fusion-ROS2](https://github.com/zinuok/VINS-Fusion-ROS2) (Community port)
- Or any other VIO system that accepts similar input topics

```bash
cd ~/ros2_ws/src
git clone https://github.com/zinuok/VINS-Fusion-ROS2.git
cd ~/ros2_ws
colcon build --packages-select vins
```

## Building This Package

```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select vins_orbbec_launch
source install/setup.bash
```

## Usage

### 1. Test Camera Only

First, verify the camera works:

```bash
# Launch just the Orbbec camera
ros2 launch orbbec_camera gemini_330_series.launch.py

# In another terminal, check topics
ros2 topic list
ros2 topic hz /camera/color/image_raw
ros2 topic hz /camera/imu
```

### 2. Extract Camera Calibration

Run the calibration extraction script:

```bash
# Make sure camera is running first
ros2 launch orbbec_camera gemini_330_series.launch.py

# In another terminal
cd ~/ros2_ws/src/vins_orbbec_launch/config
./extract_camera_info.sh camera
```

This will print camera intrinsics and extrinsics. Update the values in `config/orbbec_335l_config.yaml`.

Key values to extract:
- **Camera intrinsics** (from `camera_info` topics): fx, fy, cx, cy, distortion coefficients
- **Stereo baseline** (TF between left and right IR cameras)
- **Camera-to-IMU transform** (TF between camera and IMU)

### 3. Launch VINS with Orbbec

Once you have VINS-Fusion installed and calibration configured:

```bash
ros2 launch vins_orbbec_launch vins_orbbec.launch.py
```

With custom camera namespace:

```bash
ros2 launch vins_orbbec_launch vins_orbbec.launch.py camera_name:=my_camera
```

## Configuration

### Camera Settings

The launch file is pre-configured with VINS-optimized settings:

- **Color**: 640x480 @ 30Hz
- **Depth**: 640x480 @ 30Hz
- **Left IR**: 640x480 @ 30Hz (for stereo)
- **Right IR**: 640x480 @ 30Hz (for stereo)
- **IMU**: 200Hz (accel + gyro)
- **Frame sync**: Enabled
- **Time sync**: Enabled

To modify these, edit `launch/vins_orbbec.launch.py`.

### VINS Configuration

The VINS configuration is in `config/orbbec_335l_config.yaml`. Key parameters:

- `use_stereo`: Set to `true` for stereo VINS, `false` for mono
- `cam0_topic`, `cam1_topic`: Camera topics
- `imu_topic`: IMU topic
- Camera intrinsics and extrinsics (must be calibrated!)

## Topic Mapping

The Orbbec camera publishes to these topics (with default namespace `camera`):

| Topic | Description |
|-------|-------------|
| `/camera/color/image_raw` | Color camera (RGB) |
| `/camera/depth/image_raw` | Depth image |
| `/camera/left_ir/image_raw` | Left IR camera (for stereo) |
| `/camera/right_ir/image_raw` | Right IR camera (for stereo) |
| `/camera/imu` | IMU data (accel + gyro) |
| `/camera/depth/points` | Point cloud (disabled by default) |

## Comparison with RealSense

The Orbbec Gemini 335L is similar to the RealSense D435i:

| Feature | RealSense D435i | Orbbec Gemini 335L |
|---------|-----------------|---------------------|
| Depth Technology | Stereo | Stereo |
| RGB Camera | Yes | Yes |
| IR Cameras | 2x stereo | 2x stereo |
| IMU | Yes (accel + gyro) | Yes (accel + gyro) |
| Depth Range | 0.3-3m | 0.4-3.5m |
| Resolution | Up to 1280x720 | Up to 1280x800 |
| ROS2 Support | realsense2_camera | orbbec_camera |

The launch file and configuration are designed to be nearly identical to a RealSense setup.

## Troubleshooting

### Camera not detected

```bash
# Check if camera is connected
lsusb | grep -i orbbec

# Check udev rules
ls -la /etc/udev/rules.d/ | grep orbbec

# If missing, install udev rules (see Prerequisites)
```

### No IMU data

Make sure the IMU is enabled in the launch file:
- `enable_accel: 'true'`
- `enable_gyro: 'true'`
- `enable_sync_output_accel_gyro: 'true'`

### Poor VINS performance

1. **Calibrate your camera**: Use the `extract_camera_info.sh` script
2. **Check image quality**: Ensure proper lighting and camera settings
3. **Verify time synchronization**: Make sure `enable_sync_host_time: 'true'`
4. **IMU calibration**: Run IMU calibration if needed

## Camera Calibration

For best results, perform a full camera-IMU calibration using tools like:

- [Kalibr](https://github.com/ethz-asl/kalibr) (recommended)
- [camera_calibration](http://wiki.ros.org/camera_calibration) (ROS package)

The Orbbec camera comes with factory calibration, but for SLAM/VIO, custom calibration usually gives better results.

## License

MIT License

## References

- [OrbbecSDK_ROS2](https://github.com/orbbec/OrbbecSDK_ROS2)
- [VINS-Fusion](https://github.com/HKUST-Aerial-Robotics/VINS-Fusion)
- [Orbbec Developer Documentation](https://www.orbbec.com/developers/)
