#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import time
import sys
import signal

class ObstacleAvoidanceNode(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel_nav', 10)
        
        self.safe_distance = 0.5  # Meters
        self.move_speed = 0.2     # m/s
        self.turn_speed = 0.4     # rad/s
        
        self.get_logger().info('Obstacle Avoidance Node started. Monitoring /scan...')
        signal.signal(signal.SIGINT, self.signal_handler)

    def scan_callback(self, msg):
        twist = Twist()
        if not msg.ranges:
            return
        num_readings = len(msg.ranges)
        front_window = int(num_readings / 6)
        front_ranges = msg.ranges[-front_window:] + msg.ranges[:front_window]
        valid_front_ranges = [r for r in front_ranges if msg.range_min < r < msg.range_max]
        
        if not valid_front_ranges:
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            self.cmd_pub.publish(twist)
            return

        min_front_distance = min(valid_front_ranges)
        if min_front_distance < self.safe_distance:
            self.get_logger().warn(f'Obstacle detected at {min_front_distance:.2f}m! Turning away...')
            twist.linear.x = 0.0
            twist.angular.z = self.turn_speed
        else:
            twist.linear.x = self.move_speed
            twist.angular.z = 0.0
        self.cmd_pub.publish(twist)

    def signal_handler(self, sig, frame):
        print("\n[CRITICAL] Ctrl+C intercepted! Halting wheels before exiting...")
        stop_msg = Twist()
        for _ in range(20):
            self.cmd_pub.publish(stop_msg)
            time.sleep(0.02)
        print("[INFO] Robot safely stopped. Closing node.")
        self.destroy_node()
        rclpy.try_shutdown()
        sys.exit(0)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidanceNode()
    try:
        rclpy.spin(node)
    except Exception as e:
        print(f"Node encountered an error: {e}")
    finally:
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()
