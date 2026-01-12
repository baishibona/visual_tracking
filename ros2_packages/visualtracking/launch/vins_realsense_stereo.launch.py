#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def launch_setup(context, *args, **kwargs):
    # Get package directories
    vins_launch_dir = get_package_share_directory('visualtracking')

    # Launch configuration variables
    camera_name = LaunchConfiguration('camera_name').perform(context)
    vins_config_file = LaunchConfiguration('vins_config_file').perform(context)

    # Default VINS config if not specified (D435 stereo-only, no IMU)
    if not vins_config_file:
        vins_config_file = os.path.join(vins_launch_dir, 'config', 'realsense_d435_config.yaml')

    # RealSense D435 camera node (stereo only, no IMU)
    # Topics: /camera/camera/infra1/image_rect_raw, /camera/camera/infra2/image_rect_raw
    realsense_node = Node(
        package='realsense2_camera',
        executable='realsense2_camera_node',
        name='camera',
        output='screen',
        parameters=[{
            # Camera naming - this controls topic names and frame_ids
            'camera_name': camera_name,
            'camera_namespace': '',

            # Reset camera on startup (helps with USB issues)
            'initial_reset': True,

            # Stream enable/disable (stereo only, no IMU)
            'enable_color': False,
            'enable_depth': False,
            'enable_infra1': True,
            'enable_infra2': True,
            'enable_gyro': False,
            'enable_accel': False,

            # Stream profiles
            'depth_module.infra_profile': '640x480x30',

            # IR projector OFF
            'depth_module.emitter_enabled': False,
            'depth_module.laser_power': 0.0,

            # TF
            'publish_tf': True,
            'tf_publish_rate': 0.0,
            'base_frame_id': 'camera_link',
        }]
    )

    # VINS-Fusion node (stereo-only mode)
    vins_node = Node(
        package='vins',
        executable='vins_node',
        name='vins_estimator',
        output='screen',
        arguments=[vins_config_file],
    )

    # Loop Fusion node (for loop closure detection and pose graph optimization)
    # Using ExecuteProcess with stdin from /dev/null to avoid getchar() issues
    loop_fusion_node = ExecuteProcess(
        cmd=['bash', '-c',
             f'exec /ros2_ws/install/loop_fusion/lib/loop_fusion/loop_fusion_node {vins_config_file} </dev/null'],
        output='screen',
    )

    # Static TF: world -> odom
    static_tf_world = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='world_frame',
        arguments=['0', '0', '0', '0', '0', '0', 'world', 'odom'],
    )

    return [
        realsense_node,
        vins_node,
        loop_fusion_node,
        static_tf_world,
    ]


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
        OpaqueFunction(function=launch_setup)
    ])
