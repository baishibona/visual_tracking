#!/usr/bin/env python3

"""
Simple test launch file for Orbbec Gemini 335L
This launches only the camera with stereo IR + IMU enabled for testing
"""

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Orbbec camera launch with test configuration
    orbbec_camera_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('orbbec_camera'),
                'launch',
                'gemini_330_series.launch.py'
            ])
        ]),
        launch_arguments={
            'camera_name': 'camera',

            # Enable streams
            'enable_color': 'true',
            'enable_depth': 'true',
            'enable_left_ir': 'true',
            'enable_right_ir': 'true',
            'enable_accel': 'true',
            'enable_gyro': 'true',

            # Stream settings
            'color_width': '640',
            'color_height': '480',
            'color_fps': '30',
            'depth_width': '640',
            'depth_height': '480',
            'depth_fps': '30',
            'left_ir_width': '640',
            'left_ir_height': '480',
            'left_ir_fps': '30',
            'right_ir_width': '640',
            'right_ir_height': '480',
            'right_ir_fps': '30',

            # IMU settings
            'accel_rate': '200hz',
            'gyro_rate': '200hz',
            'enable_sync_output_accel_gyro': 'true',

            # Synchronization
            'enable_frame_sync': 'true',
            'enable_sync_host_time': 'true',

            # Disable point cloud for testing
            'enable_point_cloud': 'false',

            # Disable laser (IR projector)
            'enable_laser': 'false',

            # Enable TF
            'publish_tf': 'true',
        }.items()
    )

    return LaunchDescription([
        orbbec_camera_launch,
    ])
