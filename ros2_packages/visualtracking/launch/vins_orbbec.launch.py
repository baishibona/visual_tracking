#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def launch_setup(context, *args, **kwargs):
    # Get package directories
    vins_launch_dir = get_package_share_directory('visualtracking')
    orbbec_camera_dir = get_package_share_directory('orbbec_camera')

    # Launch configuration variables
    camera_name = LaunchConfiguration('camera_name').perform(context)
    vins_config_file = LaunchConfiguration('vins_config_file').perform(context)

    # Default VINS config if not specified
    if not vins_config_file:
        vins_config_file = os.path.join(vins_launch_dir, 'config', 'orbbec_335l_config.yaml')

    # Orbbec camera launch - Gemini 330 series (includes 335L)
    orbbec_camera_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('orbbec_camera'),
                'launch',
                'gemini_330_series.launch.py'
            ])
        ]),
        launch_arguments={
            'camera_name': camera_name,
            # Enable required streams for VINS
            'enable_color': 'true',
            'enable_depth': 'true',
            'enable_left_ir': 'true',  # For stereo VINS
            'enable_right_ir': 'true', # For stereo VINS
            'enable_accel': 'true',    # IMU data
            'enable_gyro': 'true',     # IMU data

            # Stream configurations optimized for VINS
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

            # IMU configuration
            'accel_rate': '200hz',
            'gyro_rate': '200hz',
            'enable_sync_output_accel_gyro': 'true',

            # Depth alignment and frame sync
            'depth_registration': 'false',  # VINS doesn't need aligned depth
            'enable_frame_sync': 'true',
            'enable_sync_host_time': 'true',

            # Point cloud (optional, can disable for VINS)
            'enable_point_cloud': 'false',
            'enable_colored_point_cloud': 'false',

            # Disable laser (IR projector) for VINS
            'enable_laser': 'false',

            # TF publishing
            'publish_tf': 'true',
        }.items()
    )

    # VINS-Fusion node in stereo mode
    vins_node = Node(
        package='vins',
        executable='vins_node',
        name='vins_estimator',
        output='screen',
        arguments=[vins_config_file],
    )

    # Loop Fusion node (for loop closure detection and pose graph optimization)
    loop_fusion_node = Node(
        package='loop_fusion',
        executable='loop_fusion_node',
        name='loop_fusion',
        output='screen',
        arguments=[vins_config_file],
    )

    # Build launch actions
    launch_actions = [
        orbbec_camera_launch,
        vins_node,
        loop_fusion_node,
    ]

    # Optionally add RViz2
    enable_rviz = LaunchConfiguration('enable_rviz').perform(context)
    if enable_rviz.lower() == 'true':
        rviz_config_file = os.path.join(vins_launch_dir, 'rviz', 'vins_visualization.rviz')
        rviz_node = Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file],
        )
        launch_actions.append(rviz_node)

    return launch_actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'camera_name',
            default_value='camera',
            description='Camera namespace'
        ),
        DeclareLaunchArgument(
            'vins_config_file',
            default_value='',
            description='Path to VINS configuration YAML file'
        ),
        DeclareLaunchArgument(
            'enable_rviz',
            default_value='false',
            description='Enable RViz2 visualization'
        ),
        OpaqueFunction(function=launch_setup)
    ])
