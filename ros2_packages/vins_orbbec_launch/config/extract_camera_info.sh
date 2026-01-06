#!/bin/bash

# Script to extract camera calibration info from Orbbec camera
# This helps populate the VINS config with actual calibration values

echo "=== Orbbec Camera Calibration Extraction ==="
echo ""
echo "This script will extract camera calibration from your Orbbec camera."
echo "Make sure the camera is connected and the driver is running."
echo ""
echo "Starting camera driver (you may need to do this manually)..."
echo ""

# Set camera namespace (change if needed)
CAMERA_NS=${1:-camera}

echo "Camera namespace: $CAMERA_NS"
echo ""
echo "Waiting for camera topics to be available..."
sleep 2

echo ""
echo "=== LEFT IR Camera Info ==="
ros2 topic echo /${CAMERA_NS}/left_ir/camera_info --once 2>/dev/null | grep -A 20 "k:\|p:\|width:\|height:"

echo ""
echo "=== RIGHT IR Camera Info ==="
ros2 topic echo /${CAMERA_NS}/right_ir/camera_info --once 2>/dev/null | grep -A 20 "k:\|p:\|width:\|height:"

echo ""
echo "=== COLOR Camera Info ==="
ros2 topic echo /${CAMERA_NS}/color/camera_info --once 2>/dev/null | grep -A 20 "k:\|p:\|width:\|height:"

echo ""
echo "=== Camera Extrinsics (TF) ==="
echo "To get camera-to-IMU transform, run:"
echo "  ros2 run tf2_ros tf2_echo ${CAMERA_NS}_link ${CAMERA_NS}_gyro_frame"
echo "  ros2 run tf2_ros tf2_echo ${CAMERA_NS}_link ${CAMERA_NS}_accel_frame"
echo ""
echo "To get stereo baseline (left to right IR):"
echo "  ros2 run tf2_ros tf2_echo ${CAMERA_NS}_left_ir_frame ${CAMERA_NS}_right_ir_frame"
echo ""
echo "=== Update VINS Config ==="
echo "Update the values in: config/orbbec_335l_config.yaml"
echo "  - cam0_intrinsics: [fx, fy, cx, cy] from P matrix (first 4 values)"
echo "  - cam0_distortion_coeffs: [k1, k2, p1, p2, k3] from D array"
echo "  - T_cn_cnm1: stereo baseline transformation"
echo "  - T_imu_cam0: IMU to camera transformation"
