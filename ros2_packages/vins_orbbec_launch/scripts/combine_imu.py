#!/usr/bin/env python3

"""
Combines separate accel and gyro topics into a single IMU message.
Subscribes to /camera/accel/imu_info and /camera/gyro/imu_info
Publishes combined IMU data to /camera/imu
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_msgs.msg import Header
import numpy as np

class IMUCombiner(Node):
    def __init__(self):
        super().__init__('imu_combiner')

        # Publishers
        self.imu_pub = self.create_publisher(Imu, '/camera/imu', 10)

        # Subscribers with QoS to handle mixed message types
        from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        self.accel_sub = self.create_subscription(
            Imu,
            '/camera/accel/imu_info',
            self.accel_callback,
            qos_profile
        )
        self.gyro_sub = self.create_subscription(
            Imu,
            '/camera/gyro/imu_info',
            self.gyro_callback,
            qos_profile
        )

        # Storage for latest messages
        self.latest_accel = None
        self.latest_gyro = None

        self.get_logger().info('IMU Combiner started')
        self.get_logger().info('  Subscribing to: /camera/accel/imu_info')
        self.get_logger().info('  Subscribing to: /camera/gyro/imu_info')
        self.get_logger().info('  Publishing to: /camera/imu')

    def accel_callback(self, msg):
        self.get_logger().info('Received accel data', once=True)
        self.latest_accel = msg
        self.try_combine()

    def gyro_callback(self, msg):
        self.get_logger().info('Received gyro data', once=True)
        self.latest_gyro = msg
        self.try_combine()

    def try_combine(self):
        """Combine accel and gyro into single IMU message"""
        if self.latest_accel is None or self.latest_gyro is None:
            return

        self.get_logger().info('Publishing combined IMU', once=True)

        # Create combined IMU message
        imu_msg = Imu()

        # Use the newer timestamp
        if self.latest_gyro.header.stamp > self.latest_accel.header.stamp:
            imu_msg.header = self.latest_gyro.header
        else:
            imu_msg.header = self.latest_accel.header

        # Copy angular velocity from gyro
        imu_msg.angular_velocity = self.latest_gyro.angular_velocity
        imu_msg.angular_velocity_covariance = self.latest_gyro.angular_velocity_covariance

        # Copy linear acceleration from accel
        imu_msg.linear_acceleration = self.latest_accel.linear_acceleration
        imu_msg.linear_acceleration_covariance = self.latest_accel.linear_acceleration_covariance

        # No orientation data
        imu_msg.orientation_covariance[0] = -1.0

        # Publish combined message
        self.imu_pub.publish(imu_msg)

def main(args=None):
    rclpy.init(args=args)
    node = IMUCombiner()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
