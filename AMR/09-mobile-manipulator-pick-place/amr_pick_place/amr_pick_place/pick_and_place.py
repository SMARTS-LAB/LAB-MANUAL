#!/usr/bin/env python3
import math

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.duration import Duration

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from control_msgs.action import FollowJointTrajectory, GripperCommand
from trajectory_msgs.msg import JointTrajectoryPoint

# ------------------------------------------------
# ARM POSES (joint1, joint2, joint3, joint4) in rad
# ------------------------------------------------
ARM_JOINTS = ['joint1', 'joint2', 'joint3', 'joint4']

HOME = [0.0, -1.0, 0.7, 0.3]        # arm folded above the base
PRE_GRASP = [0.0, 0.88, -0.58, 1.04]  # gripper 7 cm above the object
GRASP = [0.0, 1.18, -0.62, 0.79]      # gripper around the object

# Gripper positions (gripper_left_joint, m)
GRIPPER_OPEN = 0.019
GRIPPER_CLOSE = -0.01

# Mobile base motion
DRIVE_TO_OBJECT = 0.50   # m
DRIVE_TO_DROP = 0.30     # m
TURN_TO_DROP = math.pi / 2   # rad (90 deg left)

class PickAndPlace(Node):

    def __init__(self):
        super().__init__('amr_pick_and_place')

        self.arm_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )

        self.gripper_client = ActionClient(
            self,
            GripperCommand,
            '/gripper_controller/gripper_cmd'
        )

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.x = None
        self.y = None
        self.yaw = None

        self.get_logger().info('AMR PICK AND PLACE NODE STARTED')

    # ------------------------------------------------
    # ODOMETRY
    # ------------------------------------------------
    def odom_callback(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        self.x = p.x
        self.y = p.y
        self.yaw = math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        )

    def wait_for_odom(self):
        while rclpy.ok() and self.yaw is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    # ------------------------------------------------
    # ACTION HELPER
    # ------------------------------------------------
    def send_and_wait(self, client, goal):
        client.wait_for_server()
        send_future = client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)
        handle = send_future.result()
        if not handle.accepted:
            self.get_logger().error('Goal rejected')
            return
        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

    # ------------------------------------------------
    # ARM AND GRIPPER
    # ------------------------------------------------
    def move_arm(self, positions, duration=2.0):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = ARM_JOINTS
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(seconds=duration).to_msg()
        goal.trajectory.points = [point]
        self.send_and_wait(self.arm_client, goal)

    def gripper(self, position):
        goal = GripperCommand.Goal()
        goal.command.position = position
        goal.command.max_effort = 1.0
        self.send_and_wait(self.gripper_client, goal)

    # ------------------------------------------------
    # MOBILE BASE
    # ------------------------------------------------
    def stop_base(self):
        self.cmd_pub.publish(Twist())

    def drive(self, distance, speed=0.1):
        self.wait_for_odom()
        x0, y0 = self.x, self.y
        twist = Twist()
        twist.linear.x = speed
        while rclpy.ok() and math.hypot(self.x - x0, self.y - y0) < distance:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.05)
        self.stop_base()

    def turn(self, angle, speed=0.4):
        self.wait_for_odom()
        target = self.yaw + angle
        twist = Twist()
        while rclpy.ok():
            error = math.atan2(math.sin(target - self.yaw),
                               math.cos(target - self.yaw))
            if abs(error) < 0.02:
                break
            twist.angular.z = speed if error > 0 else -speed
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.05)
        self.stop_base()

    # ------------------------------------------------
    # PICK AND PLACE SEQUENCE
    # ------------------------------------------------
    def run(self):
        self.get_logger().info('1. Home pose, open gripper')
        self.move_arm(HOME)
        self.gripper(GRIPPER_OPEN)

        self.get_logger().info('2. Driving to the object')
        self.drive(DRIVE_TO_OBJECT)

        self.get_logger().info('3. Picking the object')
        self.move_arm(PRE_GRASP)
        self.move_arm(GRASP, 1.5)
        self.gripper(GRIPPER_CLOSE)
        self.move_arm(PRE_GRASP, 1.5)
        self.move_arm(HOME)

        self.get_logger().info('4. Moving to the drop location')
        self.turn(TURN_TO_DROP)
        self.drive(DRIVE_TO_DROP)

        self.get_logger().info('5. Placing the object')
        self.move_arm(PRE_GRASP)
        self.move_arm(GRASP, 1.5)
        self.gripper(GRIPPER_OPEN)
        self.move_arm(PRE_GRASP, 1.5)
        self.move_arm(HOME)

        self.get_logger().info('PICK AND PLACE COMPLETED')

def main(args=None):

    rclpy.init(args=args)

    node = PickAndPlace()

    try:
        node.run()

    except KeyboardInterrupt:
        pass

    finally:

        # SAFETY STOP
        node.stop_base()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
