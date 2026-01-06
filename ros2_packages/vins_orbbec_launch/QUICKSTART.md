# Quick Start Guide - VINS with Orbbec 335L

## Step 1: Install Missing Dependencies

```bash
sudo apt install -y ros-humble-image-publisher nlohmann-json3-dev libaprutil1-dev
```

## Step 2: Install Camera udev Rules

```bash
cd ~/orbbec_workspace/OrbbecViewer_v1.10.27_202509260133_linux_x64_release/script
sudo bash install_udev_rules.sh
```

Then **replug your camera** or reboot.

## Step 3: Build Orbbec Camera Driver

```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select orbbec_camera_msgs orbbec_camera
source install/setup.bash
```

## Step 4: Test Camera

```bash
# Terminal 1: Launch camera
source ~/ros2_ws/install/setup.bash
ros2 launch vins_orbbec_launch orbbec_test.launch.py

# Terminal 2: Check topics
ros2 topic list
ros2 topic hz /camera/imu
ros2 topic hz /camera/color/image_raw
ros2 topic hz /camera/left_ir/image_raw

# View images (optional)
ros2 run rqt_image_view rqt_image_view
```

## Step 5: Extract Camera Calibration

```bash
# Terminal 1: Keep camera running
ros2 launch vins_orbbec_launch orbbec_test.launch.py

# Terminal 2: Extract calibration
cd ~/ros2_ws/src/vins_orbbec_launch/config
./extract_camera_info.sh camera
```

**Update the calibration values in `config/orbbec_335l_config.yaml`**

## Step 6: Install VINS-Fusion (if not already installed)

```bash
cd ~/ros2_ws/src
git clone https://github.com/zinuok/VINS-Fusion-ROS2.git
cd ~/ros2_ws
colcon build --packages-select vins
source install/setup.bash
```

## Step 7: Run VINS with Orbbec

```bash
source ~/ros2_ws/install/setup.bash
ros2 launch vins_orbbec_launch vins_orbbec.launch.py
```

## Troubleshooting

### Camera not found
```bash
# Check USB connection
lsusb | grep -i orbbec

# Should show: Bus XXX Device XXX: ID 2bc5:0804 Orbbec 3D Technology International, Inc Orbbec Gemini 335L
```

### Permission denied
```bash
# Check udev rules
ls -la /etc/udev/rules.d/99-obsensor-libusb.rules

# If missing, install udev rules (Step 2)
```

### Build errors
```bash
# Make sure all dependencies are installed
sudo apt install -y ros-humble-image-publisher nlohmann-json3-dev libaprutil1-dev

# Clean and rebuild
cd ~/ros2_ws
rm -rf build/ install/ log/
colcon build
```

## Topic Reference

After launching, these topics will be available:

- `/camera/color/image_raw` - RGB image
- `/camera/left_ir/image_raw` - Left IR (stereo)
- `/camera/right_ir/image_raw` - Right IR (stereo)
- `/camera/depth/image_raw` - Depth image
- `/camera/imu` - IMU data (accel + gyro)
- `/camera/*/camera_info` - Camera calibration

## Next Steps

1. **Camera-IMU Calibration**: For best VINS performance, calibrate with [Kalibr](https://github.com/ethz-asl/kalibr)
2. **Tune VINS Parameters**: Adjust `config/orbbec_335l_config.yaml` based on your environment
3. **Enable Loop Closure**: Set `loop_closure: true` in config (requires more compute)

## Support

- Orbbec ROS2 Driver: https://github.com/orbbec/OrbbecSDK_ROS2
- VINS-Fusion: https://github.com/HKUST-Aerial-Robotics/VINS-Fusion
- Issues: Check README.md for detailed troubleshooting
