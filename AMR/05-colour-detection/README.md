# EXP 5: Colour Detection and Tracking with BeetleBot Using ROS 2 Jazzy and OpenCV

## AIM

To develop and test a ROS 2 node on the BeetleBot (Lyra) mobile robot that detects colours in the live camera feed (/pi_camera/image_raw) using OpenCV and converts them into motion commands: GREEN for forward motion, RED for stop, and BLUE for backward motion.

## PRINCIPLE

In a reactive (behaviour-based) controller, the robot maps what it currently senses directly to an action, without a map or long-term plan. Here the sensor is the camera and the action is a velocity command. Each camera frame is converted from a ROS sensor_msgs/msg/Image message into an OpenCV image in BGR format using cv_bridge. To focus on the object directly in front of the robot, only the central region of interest (the middle 50% of the image width and height) is analysed.

The region of interest is converted from the BGR colour space to the HSV (Hue, Saturation, Value) colour space, because hue is largely independent of brightness. The cv2.inRange() function creates a binary mask for each colour using lower and upper HSV limits: green (H 35–85), blue (H 90–130), and red, which wraps around the hue scale and is therefore detected using two ranges (H 0–10 and H 170–180) combined with a bitwise OR. If a colour occupies more than 20% of the region of interest, the corresponding command is selected: green drives the robot forward at 0.2 m/s, red stops it, and blue drives it backward at 0.15 m/s. When no colour is detected, the robot keeps its previous command.

ROS 2 nodes exchange data over topics. The colour-control node subscribes to the camera image topic published by the camera node and publishes geometry_msgs/msg/Twist velocity commands that drive the robot base. Services are used for one-off request/response actions; the robot exposes the /lyra/arm and /lyra/disarm services of type std_srvs/srv/Trigger.

For safety, the Lyra software stack starts in a DISARMED state. A node named cmd_vel_gate sits between the command sources (joystick, navigation, and user nodes) and the motor driver, and passes velocity commands to the wheels only while the robot is armed. The current state is published on the /lyra/armed topic (std_msgs/msg/Bool). Consequently, a controller can be running and publishing correctly, yet the wheels will not move until the robot is armed.

## MATERIALS REQUIRED

- BeetleBot (Lyra) differential-drive mobile robot with wheel encoders
- Raspberry Pi 5 onboard computer (Ubuntu 24.04 LTS)
- OV5647 Pi camera (streamed at 320×240, BGR888)
- SLLidar LiDAR and IMU
- Laptop connected to the same Wi-Fi network
- Red, green, and blue coloured cards

## SOFTWARE USED

- ROS 2 Jazzy
- Python 3 (rclpy)
- OpenCV (cv2), cv_bridge and NumPy
- Colcon Build System
- nano Text Editor
- SSH and SCP
- Terminal

## PROCEDURE

**Step 1: Connect to the Robot and Launch the Base Stack**

**Command**

```bash
ssh veerobot@192.168.0.129
source /opt/ros/jazzy/setup.bash
source ~/lyra_ws/install/setup.bash
ros2 launch lyra_bringup robot.launch.py mode:=slam camera:=true imu:=true
```

**Explanation**

From the laptop, a remote session is opened on the robot's Raspberry Pi using SSH. The ROS 2 Jazzy environment and the Lyra workspace are sourced, and the bringup launch file is started in SLAM mode with the camera and IMU enabled. It starts the robot state publisher, wheel odometry, IMU filter, EKF, camera node, and the command-velocity gate. The log confirms that the gate is active and that the robot starts in the DISARMED state.

![Figure](images/emulator/exp5/e5_01_terminal1_launch.png)

<p style="text-align:center"><em>Starting the BeetleBot emulator (ROS_DOMAIN_ID=129). Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 2: Confirm That the Camera and LiDAR Are Ready**

**Explanation**

The launch continues through four stages: base robot, camera, LiDAR, and SLAM Toolbox. The camera is configured at 320×240 and the LiDAR reports health status OK, after which the stack prints "LYRA ROBOT READY - SLAM MODE". A missing camera calibration file is reported as a warning; this does not affect colour detection, which uses raw pixel values.

![Figure](images/record/image4.jpg)

**Step 3: Verify the Available Topics**

**Command**

```bash
ros2 topic list
```

**Explanation**

In a second terminal (logged in to the robot through SSH), the topic list is checked to ensure that the sensor data is available. The key topics for this experiment are /pi_camera/image_raw (camera images, the input to the colour-detection node), /cmd_vel (velocity commands to the robot base through the gate), /lyra/armed (Boolean arm state of the robot), /scan (LiDAR scan data used by SLAM Toolbox), and /imu/data, /wheel/odom, and /odometry/filtered (IMU, wheel odometry, and EKF-fused odometry).

![Figure](images/emulator/exp5/e5_02_topic_list.png)

<p style="text-align:center"><em>Active topics, including /pi_camera/image_raw. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 4: Create the Colour-Detection Package**

**Command**

```bash
mkdir -p ~/lyra_ws/src && cd ~/lyra_ws/src
ros2 pkg create color_detection --build-type ament_python \
--dependencies rclpy sensor_msgs geometry_msgs cv_bridge
```

**Explanation**

A new ament_python package named color_detection is created inside the workspace source folder, with the dependencies needed for image processing and motion commands. This generates package.xml, setup.py, setup.cfg, the color_detection/ Python module folder, and the standard test files. The licence warning shown is only a reminder to replace the TODO placeholder and is harmless.

![Figure](images/emulator/exp5/e5_03_pkg_create.png)

<p style="text-align:center"><em>Creating the color_detection package. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 5: Transfer the Control Script to the Robot**

**Command**

```bash
find ~ -iname "color_detection_beetlebot.txt"
scp ~/Downloads/color_detection_beetlebot.txt \
veerobot@192.168.0.129:~/lyra_ws/src/color_detection/color_detection/color_control.py
```

**Explanation**

The control program, written on the laptop as color_detection_beetlebot.txt, is located using find and copied to the robot with scp (secure copy), from a laptop terminal, where it is saved as color_control.py inside the package. The transfer completes at 100% (5877 bytes).

![Figure](images/emulator/exp5/e5_04_copy_script.png)

<p style="text-align:center"><em>Locating the control script and copying it into the package (cp used instead of scp, as no robot is involved). Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Code**

```python
import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist

from cv_bridge import CvBridge
import cv2
import numpy as np

class ColorControlNode(Node):

    def __init__(self):
        super().__init__('color_control_node')

        self.camera_sub = self.create_subscription(
            Image,
            '/pi_camera/image_raw',
            self.camera_callback,
            10
        )

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel_nav',
            10
        )

        self.bridge = CvBridge()

        self.forward_speed = 0.2
        self.reverse_speed = 0.15

        # 1 = FORWARD
        # 0 = STOP
        # -1 = BACKWARD
        #
        # Initially stopped for safety
        self.last_command = 0

        self.get_logger().info(
            'COLOR CONTROL STARTED'
        )

        self.get_logger().info(
            'GREEN = FORWARD | RED = STOP | BLUE = BACKWARD'
        )

    def camera_callback(self, msg):

        try:
            frame = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding='bgr8'
            )

        except Exception as e:
            self.get_logger().error(
                f'Camera conversion error: {e}'
            )
            return

        # ------------------------------------------------
        # CENTER REGION OF CAMERA IMAGE
        # ------------------------------------------------

        height, width = frame.shape[:2]

        x1 = int(width * 0.25)
        x2 = int(width * 0.75)

        y1 = int(height * 0.25)
        y2 = int(height * 0.75)

        roi = frame[y1:y2, x1:x2]

        # ------------------------------------------------
        # BGR → HSV
        # ------------------------------------------------

        hsv = cv2.cvtColor(
            roi,
            cv2.COLOR_BGR2HSV
        )

        # =================================================
        # GREEN → FORWARD
        # =================================================

        green_lower = np.array([35, 80, 60])
        green_upper = np.array([85, 255, 255])

        green_mask = cv2.inRange(
            hsv,
            green_lower,
            green_upper
        )

        # =================================================
        # RED → STOP
        # =================================================

        red_lower1 = np.array([0, 100, 80])
        red_upper1 = np.array([10, 255, 255])

        red_lower2 = np.array([170, 100, 80])
        red_upper2 = np.array([180, 255, 255])

        red_mask1 = cv2.inRange(
            hsv,
            red_lower1,
            red_upper1
        )

        red_mask2 = cv2.inRange(
            hsv,
            red_lower2,
            red_upper2
        )

        red_mask = red_mask1 | red_mask2

        # =================================================
        # BLUE → BACKWARD
        # =================================================

        blue_lower = np.array([90, 80, 60])
        blue_upper = np.array([130, 255, 255])

        blue_mask = cv2.inRange(
            hsv,
            blue_lower,
            blue_upper
        )

        # ------------------------------------------------
        # COLOR PERCENTAGES
        # ------------------------------------------------

        total_pixels = roi.shape[0] * roi.shape[1]

        green_percentage = (
            cv2.countNonZero(green_mask)
            / total_pixels
        )

        red_percentage = (
            cv2.countNonZero(red_mask)
            / total_pixels
        )

        blue_percentage = (
            cv2.countNonZero(blue_mask)
            / total_pixels
        )

        # ------------------------------------------------
        # COLOR DECISION
        # ------------------------------------------------

        threshold = 0.20

        # GREEN → FORWARD
        if green_percentage > threshold:

            if self.last_command != 1:
                self.get_logger().info(
                    'GREEN detected → FORWARD'
                )

            self.last_command = 1

        # RED → STOP
        elif red_percentage > threshold:

            if self.last_command != 0:
                self.get_logger().info(
                    'RED detected → STOP'
                )

            self.last_command = 0

        # BLUE → BACKWARD
        elif blue_percentage > threshold:

            if self.last_command != -1:
                self.get_logger().info(
                    'BLUE detected → BACKWARD'
                )

            self.last_command = -1

        # ------------------------------------------------
        # NO COLOR
        #
        # DO NOTHING.
        #
        # The robot keeps its previous command.
        # ------------------------------------------------

        # ------------------------------------------------
        # MOVEMENT COMMAND
        # ------------------------------------------------

        twist = Twist()

        if self.last_command == 1:

            # FORWARD
            twist.linear.x = self.forward_speed
            twist.angular.z = 0.0

        elif self.last_command == -1:

            # BACKWARD
            twist.linear.x = -self.reverse_speed
            twist.angular.z = 0.0

        else:

            # STOP
            twist.linear.x = 0.0
            twist.angular.z = 0.0

        self.cmd_pub.publish(twist)

def main(args=None):

    rclpy.init(args=args)

    node = ColorControlNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        # SAFETY STOP
        stop = Twist()

        for _ in range(10):
            node.cmd_pub.publish(stop)

        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

**Explanation**

The node's \_\_init\_\_ method subscribes to /pi_camera/image_raw and creates a publisher on /cmd_vel_nav. It sets forward_speed = 0.2 m/s and reverse_speed = 0.15 m/s, and initializes last_command to 0 (stop) for safety.

On every incoming image, camera_callback converts the ROS image into an OpenCV BGR frame using CvBridge, crops the central region of interest, and converts it to HSV. Binary masks are created for green, red (two hue ranges combined), and blue, and the percentage of pixels in each mask is calculated.

If green covers more than 20% of the region, last_command is set to 1 (forward); if red does, it is set to 0 (stop); if blue does, it is set to -1 (backward). A log message is printed only when the command changes. A Twist message is then published with linear.x = 0.2, 0.0, or -0.15 m/s according to last_command. If no colour is detected, the previous command is retained.

In main(), the node is spun until Ctrl+C is pressed. The finally block publishes ten zero-velocity Twist messages before the node is destroyed, ensuring that the robot comes to a complete stop.

**Step 6: Register the Executable and Build the Package**

**Command**

```bash
nano ~/lyra_ws/src/color_detection/setup.py
'color_control = color_detection.color_control:main',
cd ~/lyra_ws
colcon build --packages-select color_detection
source install/setup.bash
ros2 pkg executables color_detection
ros2 topic echo /lyra/armed --once
```

**Explanation**

The setup.py file is edited so that the script is exposed as the ROS 2 executable color_control, by adding the entry point color_control = color_detection.color_control:main under console_scripts. The package is then built and the workspace sourced. The build finishes in about 3 s, and ros2 pkg executables lists color_detection color_control, confirming that the node is registered. Reading the first lines of the file confirms that the script was transferred correctly. The arm state is checked with ros2 topic echo /lyra/armed --once, which returns data: false (robot disarmed).

![Figure](images/emulator/exp5/e5_05_register_build.png)

<p style="text-align:center"><em>Registering color_control in setup.py, building, and listing the executable. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 7: Arm the Robot**

**Command**

```bash
ros2 service type /lyra/arm
ros2 service call /lyra/arm std_srvs/srv/Trigger {}
ros2 topic echo /lyra/armed --once
ros2 service call /lyra/disarm std_srvs/srv/Trigger {}
```

**Explanation**

Because the cmd_vel_gate blocks motion while the robot is disarmed, the robot is armed through the Trigger service. The service type is first confirmed, the arm service is called, and /lyra/armed is read back. The arm call returns success=True with the message "ARM command sent", and /lyra/armed changes to true. The disarm service works in the same way and is used as the manual safety stop at the end of every test.

![Figure](images/emulator/exp5/e5_06_armed_check_arm.png)

<p style="text-align:center"><em>Checking /lyra/armed and arming the robot. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 8: Run the Colour-Control Node**

**Command**

```bash
ros2 run color_detection color_control
```

**Explanation**

With the robot armed, the node is started in a separate terminal. It prints its start-up banner "GREEN = FORWARD | RED = STOP | BLUE = BACKWARD" and then logs a message each time the detected colour changes. Coloured cards are shown to the camera in turn, and the robot's response is observed.

![Figure](images/emulator/exp5/e5_green_05_node_log.png)

<p style="text-align:center"><em>color_control running: a green object is detected and the robot drives FORWARD. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 9: Observe the Colour Responses**

**Explanation**

When a green card is shown, the node logs "GREEN detected → FORWARD" and the robot moves forward. When a red card is shown, it logs "RED detected → STOP" and the robot halts. When a blue card is shown, it logs "BLUE detected → BACKWARD" and the robot reverses. The sequence of GREEN, BLUE, and RED detections in the log matches the order in which the cards are presented, and a new command is reported as soon as the colour in view changes. With /lyra/armed = false, the robot does not move even though the node is running; it responds only after the arm service call.

**Step 10: Stop the Robot Safely**

**Command**

```bash
Ctrl+C
ros2 service call /lyra/disarm std_srvs/srv/Trigger {}
```

**Explanation**

Pressing Ctrl+C stops the node, and the finally block publishes zero-velocity commands so that the wheels are halted. The disarm service call disables the motors at the end of the experiment.

## RESULT

A colour-based reactive controller was successfully implemented on the BeetleBot using ROS 2 Jazzy and OpenCV. The robot stack was brought up remotely, the sensor topics were verified, and a new color_detection package was created, built, and run. The robot responded correctly to GREEN (forward), RED (stop), and BLUE (backward), with every colour change reported in the log. The experiment also demonstrated the importance of the arm/disarm safety gate and of correct file transfer and workspace sourcing when deploying code to an embedded robot.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the robot (SSH) with the camera enabled in bring-up. The node reads `/pi_camera/image_raw`, looks at the centre half of the image, and when one colour covers more than 20 % of it: **green → forward 0.2 m/s, red → stop, blue → backward 0.15 m/s**.

**Files for this experiment:** [`05-colour-detection/color_detection/`](./color_detection/), a complete `ament_python` package (the record created it with `ros2 pkg create` and pasted the node in).

```bash
# PC: copy the whole package into the robot's workspace
scp -r 05-colour-detection/color_detection veerobot@192.168.0.<n>:~/lyra_ws/src/

# Terminal 1 - robot: bring-up WITH the camera
ros2 launch lyra_bringup robot.launch.py mode:=slam camera:=true imu:=true

# Terminal 2 - robot
sudo apt install -y ros-jazzy-cv-bridge python3-opencv      # only if missing
cd ~/lyra_ws && colcon build --packages-select color_detection && source install/setup.bash
export ROS_DOMAIN_ID=<n>
ros2 pkg executables color_detection                      # -> color_detection color_control
ros2 service call /lyra/arm std_srvs/srv/Trigger
ros2 run color_detection color_control                    # hold a green / red / blue card in front of the camera
```

**Expected:** the log prints the colour it sees and the command it sends; the wheels follow the card colour. `Ctrl+C` sends ten zero commands before exiting.

### If it does not work

| Symptom | Fix |
|---|---|
| `No module named cv2` / `cv_bridge` | `sudo apt install ros-jazzy-cv-bridge python3-opencv` |
| No image (`ros2 topic hz /pi_camera/image_raw` silent) | Bring-up without `camera:=true` |
| Always "no colour" | Card too small or far away (needs > 20 % of the centre box); poor light changes the HSV values |
| Red not detected | Red wraps around hue 0/180: both HSV ranges must stay in the code |

### VIVA QUESTIONS

1. Why HSV rather than RGB? Why does red need two ranges?
2. What does the 20 % threshold do? What happens at 5 %?
3. How does this node stop on `Ctrl+C`, compared with Experiment 4?
4. Where does the latency between camera and wheels come from?
5. When would you use OpenCV, and when PCL?

<div class="pagebreak"></div>
