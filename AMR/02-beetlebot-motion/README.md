# EXP 2: Controlling BeetleBot Motion Using ROS 2 Humble and Visualizing Robot State in RViz2

## AIM

To establish communication with the BeetleBot through SSH, initialize the robot using the Lyra bringup package, visualize the robot model and sensor data in RViz2, monitor active ROS topics and camera feed, and control the robot using ROS 2 velocity commands.

## PRINCIPLE

ROS 2 allows a computer to communicate with a robot over a network using distributed nodes. After connecting to the BeetleBot through SSH, the robot's software packages are loaded and the hardware bringup file initializes essential components such as the LiDAR, wheel motors, IMU, and communication interfaces.

The robot receives movement commands through the /cmd_vel_nav topic. These commands are published using the geometry_msgs/Twist message, where the linear velocity controls forward or backward movement and the angular velocity controls turning.

RViz2 is the visualization software provided with ROS 2. It displays the robot model, coordinate frames, odometry, occupancy map, and sensor data in real time. This enables users to verify that the robot is operating correctly while executing motion commands.

## MATERIALS REQUIRED

- BeetleBot Mobile Robot
- Laptop/Desktop with Ubuntu 22.04 LTS
- Wi-Fi connection to BeetleBot
- Keyboard and Mouse

## SOFTWARE USED

- Ubuntu 22.04 LTS
- ROS 2 Humble
- RViz2

## PROCEDURE

**Step 1: Connect to the BeetleBot using SSH**

**Command**

```bash
ssh veerobot@192.168.0.122
```

**Explanation**

This command establishes a secure remote terminal session with the BeetleBot over the local network. Once connected, all subsequent ROS commands will be executed directly on the robot.

![Figure](images/record/image100.png)

**Step 2: Navigate to the Lyra Workspace**

**Command**

```bash
cd ~/lyra_ws
```

**Explanation**

This command changes the current directory to the Lyra ROS workspace, which contains all the packages required for operating the BeetleBot.

![Figure](images/record/image85.png)

**Step 3: Source the ROS 2 Humble Environment**

**Command**

```bash
source /opt/ros/humble/setup.bash
```

**Explanation**

This command loads the ROS 2 Humble environment and makes all ROS commands available in the current terminal session.

**Step 4: Source the Lyra Workspace**

**Command**

```bash
source ~/lyra_ws/install/setup.bash
```

**Explanation**

This command loads the compiled Lyra workspace so that all BeetleBot-specific ROS packages become available.

**Step 5: Set the ROS Domain ID**

**Command**

```bash
export ROS_DOMAIN_ID=122
```

**Explanation**

The ROS Domain ID allows the laptop and the BeetleBot to communicate within the same ROS network. Both devices must use the same Domain ID for successful communication.

![Figure](images/record/image99.png)

**Step 6: Launch the BeetleBot Bringup Package**

**Command**

```bash
ros2 launch lyra_bringup robot.launch.py
```

**Explanation**

This command starts the primary BeetleBot bringup file. It initializes the LiDAR, IMU, motor controllers, TF tree, odometry, and all other hardware interfaces required for robot operation.

**Note:** **Do not close this terminal.** Keep it running throughout the experiment because it continuously publishes sensor data and controls the hardware.

![Figure](images/emulator/exp2/e2_01_terminal1_launch.png)

<p style="text-align:center"><em>Starting the BeetleBot emulator (lyra_sim, ROS_DOMAIN_ID=122). Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Image**

**Step 7: Open RViz2 (New Terminal)**

Open a **new terminal** on the laptop.

**Commands**

```bash
source /opt/ros/humble/setup.bash
source ~/lyra_ws/install/setup.bash
export ROS_DOMAIN_ID=122
rviz2
```

**Explanation**

These commands prepare the new terminal by loading the ROS environment and Lyra workspace. The rviz2 command launches the ROS visualization tool, which displays the robot model and live sensor information.

![Figure](images/record/image102.png)

**Step 8: Configure RViz2**

After RViz2 opens:

1. Click Add in the Displays panel.
2. Select RobotModel and click OK.
3. Click Add again and select TF.
4. Click Add again and select Odometry.
5. Click Add again and select Map.
6. Set the Fixed Frame to map.
7. Verify that the robot model, coordinate frames, odometry information, and occupancy map are displayed correctly.

**Explanation**

Adding these displays allows visualization of the robot's position, orientation, coordinate frames, and generated map in real time. This helps verify that localization and sensor data are functioning correctly.

![Figure](images/record/image103.png)

*Adding the Robot Model*

![Figure](images/record/image80.png)

![Figure](images/record/image104.png)

*Selecting robot description under Description Topic*

![Figure](images/record/image105.png)

*Adding the TF*

*Adding the Odometery*

![Figure](images/record/image22.png)

![Figure](images/record/image106.png)

![Figure](images/record/image76.png)

*Adding the Map*

**Step 9: Arm the Robot (New Terminal)**

Open another terminal and reconnect to the BeetleBot.

**Commands**

```bash
ssh veerobot@192.168.0.122
source /opt/ros/humble/setup.bash
source home/lyra_ws/install/setup.bash
export ROS_DOMAIN_ID=122
ros2 service call /lyra/arm std_srvs/srv/Trigger
```

**Explanation**

The BeetleBot starts in a protected state where the wheel motors are disabled. Calling the /lyra/arm service enables the motor controllers so that velocity commands can be accepted.

![Figure](images/emulator/exp2/e2_04_arm.png)

<p style="text-align:center"><em>Arming the robot: /lyra/arm succeeds and /lyra/armed reads true. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 10: Move the Robot Forward**

**Command**

```bash
ros2 topic pub -r 10 -t 50 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && ros2 topic pub -r 10 -t 15 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
```

**Explanation**

This command publishes a forward velocity of **0.3 m/s** for approximately **5 seconds**. After the movement is completed, a zero-velocity command is automatically published to stop the robot safely.

![Figure](images/emulator/exp2/e2_05_forward.png)

<p style="text-align:center"><em>Publishing 0.3 m/s forward on /cmd_vel_nav. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 11: Move the Robot Backward**

**Command**

```bash
ros2 topic pub -r 10 -t 50 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: -0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && ros2 topic pub -r 10 -t 15 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
```

**Explanation**

This command commands the BeetleBot to move backward at 0.3 m/s for approximately 5 seconds. A stop command is automatically issued afterward to halt the robot.

![Figure](images/emulator/exp2/e2_07_backward.png)

<p style="text-align:center"><em>Publishing -0.3 m/s (reverse) on /cmd_vel_nav. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

![Figure](images/record/image14.png)

**Step 12: Stop the Robot (Emergency Stop)**

**Command**

```bash
ros2 topic pub -r 20 -t 40 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
```

**Explanation**

This command repeatedly publishes a zero-velocity message to ensure that the BeetleBot comes to a complete stop. It serves as a software emergency stop and is used whenever the robot must be halted immediately.

![Figure](images/record/image81.png)

![Figure](images/record/image82.png)

**Step 11: Display the Active ROS Topics**

**Command**

```bash
ros2 topic list
```

**Explanation**

This command lists all the active ROS 2 topics currently being published and subscribed to by the BeetleBot. It is used to verify that the robot's sensors, camera, odometry, transform frames, and motion control topics are active and communicating correctly.

**Step 12: Display the Camera**

**Command**

```bash
rqt
```

**Explanation**

The rqt command launches the RQT graphical interface, a plugin-based visualization and debugging tool provided with ROS 2. It offers a collection of utilities for monitoring and interacting with ROS nodes, topics, services, and parameters through a user-friendly interface. In this experiment, RQT is used to view the live camera feed published by the BeetleBot by selecting the appropriate Image View plugin and subscribing to the camera topic. This allows users to verify that the onboard camera is functioning correctly and streaming images in real time.

.

## RESULT

A secure SSH connection was successfully established with the BeetleBot, and the Lyra workspace was initialized using ROS 2 Humble. The robot hardware was activated through the bringup package, and RViz2 was configured to display the Robot Model, TF frames, Odometry, Map, and live camera feed. The robot was successfully controlled using ROS 2 velocity commands, and the active ROS topics were verified, demonstrating successful communication, visualization, sensor monitoring, and robot motion using ROS 2.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the robot (through SSH, terminals 1 and 2) and the PC (RViz2, terminal 3). PC and robot must be on the **same Wi-Fi** and use the **same `ROS_DOMAIN_ID`** in every terminal. The robot number `<n>` (the last part of its IP, and its domain ID) comes from the instructor.

**Files for this experiment:** [`02-beetlebot-motion/`](./)

```bash
# Terminal 1 - ROBOT: bring up the hardware, leave it running
ssh veerobot@192.168.0.<n>
source /opt/ros/jazzy/setup.bash && source ~/lyra_ws/install/setup.bash
export ROS_DOMAIN_ID=<n>
ros2 launch lyra_bringup robot.launch.py

# Terminal 2 - ROBOT: arm, move, stop, disarm
ssh veerobot@192.168.0.<n>
source /opt/ros/jazzy/setup.bash && source ~/lyra_ws/install/setup.bash
export ROS_DOMAIN_ID=<n>
ros2 service call /lyra/arm std_srvs/srv/Trigger
ros2 topic pub -r 10 -t 20 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: 0.2}}"    # forward 2 s
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist "{}"                    # stop
ros2 topic pub -r 10 -t 20 /cmd_vel_nav geometry_msgs/msg/Twist "{linear: {x: -0.2}}"   # backward 2 s
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist "{}"                    # stop
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=cmd_vel_nav  # optional: keyboard
ros2 service call /lyra/disarm std_srvs/srv/Trigger

# Terminal 3 - PC: watch it
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=<n>
ros2 topic list          # must show /scan, /odom, /cmd_vel_nav ...
rviz2                    # Fixed Frame: odom; add RobotModel, TF, LaserScan (/scan), Odometry (/odom)
```

**Expected:** the arm call returns `success=True`; the robot moves about 0.4 m forward and back; RViz2 shows the odometry arrow move with it.

**Ways to stop, fastest first:** `Ctrl+C` the publisher → publish zeros (`"{}"`) → `/lyra/disarm` → the power switch.

### If it does not work

| Symptom | Fix |
|---|---|
| `ping` times out | Wrong Wi-Fi, robot still booting (wait 60 s), wrong robot number |
| PC `ros2 topic list` shows only `/rosout` | `ROS_DOMAIN_ID` differs between terminals or machines; `unset ROS_LOCALHOST_ONLY` |
| Robot does not move | Not armed; wrong topic (the lab uses `/cmd_vel_nav`); terminal 1 not running |
| Moves once, then stops | The bridge times out without a stream: publish with `-r 10`, not `--once` |

### VIVA QUESTIONS

1. Why is the controller disarmed at boot? What does arming change?
2. Explain `-r 10 -t 20`. How long does the robot move?
3. Why `/cmd_vel_nav` and not `/cmd_vel`?
4. What do `ROS_DOMAIN_ID` and the subnet do for discovery?
5. List four independent ways to stop the robot.
6. Why can the PC run Linux while the real-time motor loop runs on the STM32?

<div class="pagebreak"></div>
