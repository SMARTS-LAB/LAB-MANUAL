# EXP 9: AMR-Mounted Manipulator Pick-and-Place Simulation in Gazebo Using ROS 2 Humble

## AIM

To download and build the TurtleBot3 manipulation packages from GitHub, spawn an Autonomous Mobile Robot (AMR) with a mounted robotic arm (TurtleBot3 Waffle Pi with OpenMANIPULATOR-X) in Gazebo, and write a ROS 2 Python node that drives the AMR to an object, picks it up using the arm and gripper, carries it to a new location, and places it down.

## PRINCIPLE

Mobile manipulation combines the mobility of an AMR with the dexterity of a robotic arm, allowing a robot to pick objects at one location and place them at another, as in warehouse and service robots. In this experiment, the OpenMANIPULATOR-X, a 4-DOF arm (joint1–joint4) with a 1-DOF parallel gripper, is mounted on top of a TurtleBot3 Waffle Pi differential-drive base.

In Gazebo, the arm and gripper are controlled through ros2_control. The gazebo_ros2_control plugin loads a controller manager with three main controllers: joint_state_broadcaster, which publishes the joint states; arm_controller, a JointTrajectoryController that moves joint1–joint4 along a trajectory received through the /arm_controller/follow_joint_trajectory action; and gripper_controller, a GripperActionController that opens and closes the gripper through the /gripper_controller/gripper_cmd action. The mobile base is driven by the Gazebo differential-drive plugin, which subscribes to /cmd_vel and publishes the robot's odometry on /odom.

The arm poses are specified in joint space. The joint angles for the pre-grasp and grasp poses were calculated from the arm's forward kinematics, using the link lengths of the OpenMANIPULATOR-X and its mounting position on the base, so that the gripper reaches an object placed 0.18 m in front of the robot with the gripper pointing downwards. The base motion is closed-loop: the node uses the /odom feedback to drive a set distance and to rotate by a set angle.

The pick-and-place sequence is: move the arm to the home pose and open the gripper; drive forward to the object; lower the arm to the pre-grasp and grasp poses; close the gripper; lift the object; turn the base 90° and drive to the drop location; lower the arm and open the gripper to release the object; and return the arm to the home pose.

## MATERIALS REQUIRED

- Laptop/Desktop with Ubuntu 22.04 LTS
- Internet connection
- Keyboard and Mouse

## SOFTWARE USED

- ROS 2 Humble
- Gazebo Classic 11 (gazebo_ros)
- ros2_control and ros2_controllers (gazebo_ros2_control)
- TurtleBot3 Manipulation and TurtleBot3 Simulations packages (GitHub)
- Python 3 (rclpy)
- Git, rosdep and Colcon Build System
- nano Text Editor
- Terminal

## PROCEDURE

**Step 1: Install the Required ROS 2 Packages**

**Command**

```bash
sudo apt update
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-ros2-control \
ros-humble-ros2-control ros-humble-ros2-controllers ros-humble-gripper-controllers \
ros-humble-dynamixel-sdk ros-humble-xacro
```

**Explanation**

These packages provide the Gazebo–ROS interface, the ros2_control framework and its Gazebo plugin, the joint trajectory and gripper controllers used to move the arm, the Dynamixel SDK used by the manipulator packages, and xacro, which is used to generate the robot description.

![Figure](images/record/image26.jpg)

**Step 2: Download the TurtleBot3 Manipulation Packages**

**Command**

```bash
cd ~/23BMH1029/src
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_manipulation.git
ls
```

**Explanation**

The turtlebot3_manipulation repository is cloned into the workspace used in the previous experiment. It contains the description, bringup, MoveIt configuration, and teleoperation packages for the TurtleBot3 with OpenMANIPULATOR-X. The Gazebo package for the mobile manipulator (turtlebot3_manipulation_gazebo) is part of the turtlebot3_simulations repository, which was cloned in the previous experiment. ls confirms that the src folder now contains turtlebot3, turtlebot3_simulations, and turtlebot3_manipulation.

![Figure](images/record/image65.jpg)

![Figure](images/record/image66.jpg)

**Step 3: Install Dependencies and Build the Workspace**

**Command**

```bash
cd ~/23BMH1029
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
```

**Explanation**

rosdep installs any missing dependencies of the newly added packages, and colcon build compiles the workspace. --symlink-install links the Python and launch files instead of copying them, so changes to them do not require a rebuild. The ROS installation and the workspace are then sourced.

![Figure](images/record/image67.jpg)

**Step 4: Launch the AMR-Mounted Manipulator in Gazebo**

**Command**

```bash
ros2 launch turtlebot3_manipulation_gazebo gazebo.launch.py \
world:=/opt/ros/humble/share/gazebo_ros/worlds/empty.world x_pose:=0.0 y_pose:=0.0
```

**Explanation**

This launch file generates the robot description of the TurtleBot3 Waffle Pi with OpenMANIPULATOR-X from xacro, starts the robot state publisher, opens Gazebo with an empty world, spawns the mobile manipulator at the origin using spawn_entity.py, and spawns the joint_state_broadcaster, arm_controller, and gripper_controller.

![Figure](images/record/image68.jpg)

**Step 5: Verify the Controllers and Topics**

**Command**

```bash
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
ros2 control list_controllers
ros2 topic list
```

**Explanation**

In a new terminal, ros2 control list_controllers confirms that joint_state_broadcaster, arm_controller, and gripper_controller are active. ros2 topic list confirms that /cmd_vel, /odom, /scan, /joint_states, and the arm_controller and gripper_controller topics are available.

![Figure](images/record/image69.jpg)

**Step 6: Test the Arm and Gripper Manually**

**Command**

```bash
ros2 topic pub --once /arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory \
"{joint_names: [joint1, joint2, joint3, joint4], points: [{positions: [0.0, -1.0, 0.7, 0.3], time_from_start: {sec: 2}}]}"

ros2 action send_goal /gripper_controller/gripper_cmd control_msgs/action/GripperCommand \
"{command: {position: 0.019, max_effort: 1.0}}"
```

**Explanation**

The first command publishes a single joint trajectory point to the arm controller, moving the arm to the home pose over 2 seconds. The second command sends a goal to the gripper action server to open the gripper (0.019 m); a position of -0.01 m closes it. This confirms that the arm and gripper respond to commands before the pick-and-place node is written.

![Figure](images/record/image70.jpg)

![Figure](images/record/image71.jpg)

**Step 7: Create the Pick-and-Place Package**

**Command**

```bash
cd ~/23BMH1029/src
ros2 pkg create --build-type ament_python amr_pick_place \
--dependencies rclpy geometry_msgs nav_msgs control_msgs trajectory_msgs
mkdir -p amr_pick_place/models
```

**Explanation**

ros2 pkg create creates a new Python package named amr_pick_place with the message and action packages it depends on. A models folder is created inside it to store the object model.

![Figure](images/record/image73.jpg)

**Step 8: Create the Object Model**

**Command**

```bash
nano amr_pick_place/models/pick_box.sdf
```

**Explanation**

An SDF model of a small red cube (2.5 cm side, 20 g) is written. High friction coefficients (mu = 2.0) and contact parameters are set so that the object does not slip out of the gripper when it is lifted.

![Figure](images/record/image62.jpg)

![Figure](images/record/image63.jpg)

**Code**

```xml
<?xml version="1.0"?>
<sdf version="1.6">
  <model name="pick_box">
    <link name="link">
      <inertial>
        <mass>0.02</mass>
        <inertia>
          <ixx>2.1e-6</ixx><iyy>2.1e-6</iyy><izz>2.1e-6</izz>
          <ixy>0</ixy><ixz>0</ixz><iyz>0</iyz>
        </inertia>
      </inertial>
      <collision name="collision">
        <geometry><box><size>0.025 0.025 0.025</size></box></geometry>
        <surface>
          <friction><ode><mu>2.0</mu><mu2>2.0</mu2></ode></friction>
          <contact><ode><kp>1000000</kp><kd>100</kd><min_depth>0.001</min_depth><max_vel>0.1</max_vel></ode></contact>
        </surface>
      </collision>
      <visual name="visual">
        <geometry><box><size>0.025 0.025 0.025</size></box></geometry>
        <material><ambient>1 0 0 1</ambient><diffuse>1 0 0 1</diffuse></material>
      </visual>
    </link>
  </model>
</sdf>
```

**Step 9: Spawn the Object in Front of the Robot**

**Command**

```bash
ros2 run gazebo_ros spawn_entity.py -entity pick_box \
-file ~/23BMH1029/src/amr_pick_place/models/pick_box.sdf -x 0.68 -y 0.0 -z 0.0125
```

**Explanation**

The cube is spawned on the ground 0.68 m in front of the robot. After the robot drives forward 0.50 m, the cube is 0.18 m in front of it, which is within the grasp pose of the arm. -z 0.0125 places the cube's centre at half its height so that it rests on the ground.

![Figure](images/record/image64.jpg)

**Step 10: Write the Pick-and-Place Node**

**Command**

```bash
cd ~/23BMH1029/src/amr_pick_place/amr_pick_place/
nano pick_and_place.py
```

**Explanation**

The pick-and-place node given below is written in the package's Python module folder.

**Code**

```python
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
```

**Explanation**

The joint angles for the HOME, PRE_GRASP, and GRASP poses and the gripper open/close positions are defined at the top of the file. The node creates action clients for /arm_controller/follow_joint_trajectory (control_msgs/action/FollowJointTrajectory) and /gripper_controller/gripper_cmd (control_msgs/action/GripperCommand), a publisher on /cmd_vel, and a subscriber on /odom.

odom_callback stores the robot's x, y position and converts the orientation quaternion into the yaw angle. send_and_wait sends an action goal and blocks until the result is received, so that each motion finishes before the next one starts. move_arm builds a single-point joint trajectory that reaches the target joint angles in the given time, and gripper sends the target finger position with a limited effort.

drive publishes a forward velocity of 0.1 m/s until the distance travelled (from /odom) reaches the target, and turn rotates the base at 0.4 rad/s until the yaw error is less than 0.02 rad. run executes the complete pick-and-place sequence and logs each stage. In main(), the base is stopped before the node is destroyed, as a safety measure.

![Figure](images/record/image52.jpg)

**Step 11: Register the Entry Point in setup.py**

**Command**

```bash
cd ~/23BMH1029/src/amr_pick_place/
nano setup.py
'pick_and_place = amr_pick_place.pick_and_place:main',
```

**Explanation**

Inside entry_points → console_scripts, the line pick_and_place = amr_pick_place.pick_and_place:main is added. This registers pick_and_place as a command that runs the main() function of the node, so it can be launched using ros2 run amr_pick_place pick_and_place.

**Step 12: Build the Package and Run the Node**

**Command**

```bash
cd ~/23BMH1029
colcon build --packages-select amr_pick_place
source install/setup.bash
ros2 run amr_pick_place pick_and_place
```

**Explanation**

The colcon build --packages-select amr_pick_place command builds only the new package, and the workspace is re-sourced so that the entry point is available. When the node runs, it logs each stage: home pose, driving to the object, picking, moving to the drop location, placing, and "PICK AND PLACE COMPLETED".

![Figure](images/record/image53.jpg)

**Step 13: Observe the Pick-and-Place Operation**

**Explanation**

In Gazebo, the AMR drives forward and stops in front of the red cube. The arm lowers, the gripper closes around the cube, and the arm lifts it above the base. The robot then turns 90° to the left, drives 0.30 m to the drop location, lowers the arm, opens the gripper to release the cube on the ground, and returns the arm to the home pose.

![Figure](images/record/image54.jpg)

## RESULT

The TurtleBot3 manipulation packages were cloned from GitHub and built, and the TurtleBot3 Waffle Pi with the OpenMANIPULATOR-X arm was spawned in Gazebo with its arm and gripper controllers active through ros2_control. An object was spawned in front of the robot, and a ROS 2 Python node was written using the FollowJointTrajectory and GripperCommand action clients together with odometry-based base control. The AMR drove to the object, picked it up, carried it to a new location, and placed it down, demonstrating mobile manipulation (pick-and-place) in simulation using ROS 2 Humble.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the PC only (Ubuntu 22.04 + ROS 2 Humble + Gazebo Classic), on top of the Experiment 8 workspace.

**Files for this experiment:** [`09-mobile-manipulator-pick-place/amr_pick_place/`](./amr_pick_place/), a complete `ament_python` package with the node and the `pick_box.sdf` object.

What the node does, in order: arm home + gripper open → drive 0.50 m to the box (odometry) → pre-grasp, grasp, close gripper, lift → turn 90° left and drive 0.30 m → place, open gripper, arm home. It uses the `arm_controller` and `gripper_controller` actions and `/cmd_vel` + `/odom`.

```bash
sudo apt install -y ros-humble-gazebo-ros2-control ros-humble-ros2-control ros-humble-ros2-controllers \
  ros-humble-gripper-controllers ros-humble-dynamixel-sdk ros-humble-xacro
cd ~/amr_ws/src
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_manipulation.git
cp -r <this repo>/AMR/09-mobile-manipulator-pick-place/amr_pick_place .
cd ~/amr_ws && rosdep install --from-paths src --ignore-src -r -y && colcon build --symlink-install
source install/setup.bash

# Terminal 1: robot with arm in an empty world
ros2 launch turtlebot3_manipulation_gazebo gazebo.launch.py \
  world:=/opt/ros/humble/share/gazebo_ros/worlds/empty.world x_pose:=0.0 y_pose:=0.0
# Terminal 2: check, spawn the box, run
ros2 control list_controllers       # arm_controller, gripper_controller, ... active
ros2 run gazebo_ros spawn_entity.py -entity pick_box \
  -file ~/amr_ws/src/amr_pick_place/models/pick_box.sdf -x 0.68 -y 0.0 -z 0.0125
ros2 run amr_pick_place pick_and_place
```

**Expected:** the log prints steps 1–5 and `PICK AND PLACE COMPLETED`; in Gazebo the box ends up to the left of where it started.

### If it does not work

| Symptom | Fix |
|---|---|
| Node waits forever at step 1 | Controllers not active: `ros2 control list_controllers`; restart terminal 1 |
| Gripper closes but the box slips | Box mass/friction in `pick_box.sdf`; slow the lift (`duration`) |
| Misses the box | The box must be spawned at `x 0.68` with the robot at the origin; `DRIVE_TO_OBJECT` assumes that |
| `spawn_entity.py` not found | `sudo apt install ros-humble-gazebo-ros-pkgs` |

### VIVA QUESTIONS

1. What is a mobile manipulator, and why combine base motion and arm motion?
2. What does a `FollowJointTrajectory` goal contain?
3. Why use odometry feedback for the drive instead of a timed command?
4. What would you add to pick an object whose position is not known in advance?

<div class="pagebreak"></div>
