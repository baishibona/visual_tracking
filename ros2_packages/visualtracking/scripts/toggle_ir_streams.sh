#!/bin/bash
# Script to toggle IR streams to ensure they start publishing

sleep 5  # Wait for camera to initialize

echo "Toggling left IR stream..."
ros2 service call /camera/toggle_left_ir std_srvs/srv/SetBool "{data: false}"
sleep 0.5
ros2 service call /camera/toggle_left_ir std_srvs/srv/SetBool "{data: true}"

echo "Toggling right IR stream..."
ros2 service call /camera/toggle_right_ir std_srvs/srv/SetBool "{data: false}"
sleep 0.5
ros2 service call /camera/toggle_right_ir std_srvs/srv/SetBool "{data: true}"

echo "IR streams toggled successfully"
