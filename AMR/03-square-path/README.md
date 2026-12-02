# EXP 3: Square Path Navigation of BeetleBot Using ROS 2 Humble

## AIM

To establish communication with the BeetleBot using SSH, initialize the robot hardware through the Lyra workspace, visualize the robot in RViz2, and control the robot to traverse a square path using ROS 2 velocity commands.

## PRINCIPLE

ROS 2 enables communication between a computer and a mobile robot through a distributed network of nodes. After establishing a secure SSH connection with the BeetleBot, the robot hardware is initialized by launching the Lyra bringup package, which activates essential components such as the LiDAR sensor, motor controllers, odometry, and transform (TF) frames.

The BeetleBot receives motion commands through the **/cmd_vel_nav** topic using the **geometry_msgs/msg/Twist** message type. The linear velocity component controls forward and backward motion, while the angular velocity component controls the robot's rotation. By combining these velocity commands in a specific sequence, the robot can be made to follow different trajectories.

RViz2 is used to visualize the robot model, coordinate frames, odometry information, and occupancy map in real time. This allows the user to monitor the robot's movement while verifying that localization and sensor data are functioning correctly. In this experiment, a sequence of forward and rotational velocity commands is executed to move the BeetleBot along a square path.

## MATERIALS REQUIRED

- BeetleBot (Lyra) Mobile Robot
- Laptop/Desktop with Ubuntu 22.04 LTS
- Wi-Fi connection to the BeetleBot
- Keyboard and Mouse

## SOFTWARE USED

- Ubuntu 22.04 LTS
- ROS 2 Humble
- RViz2
- SSH
- Terminal

## PROCEDURE

**Step 1: Verify Network Connectivity**

**Command**

```bash
ping 192.168.0.128
```

**Explanation**

This command checks whether the laptop and the BeetleBot are connected to the same local network. Continuous replies indicate successful communication between the two devices.

**Step 2: Connect to the BeetleBot Using SSH**

**Command**

```bash
ssh veerobot@192.168.0.128
```

**Explanation**

This command establishes a secure remote terminal session with the BeetleBot. After entering the password, commands executed in this terminal will run directly on the robot.

![Figure](images/record/image83.png)

**Step 3: Navigate to the Lyra Workspace**

**Command**

```bash
cd ~/lyra_ws
```

**Explanation**

This command changes the current directory to the Lyra ROS workspace, which contains all packages required for operating the BeetleBot.

![Figure](images/record/image85.png)

**Step 4: Set the ROS Domain ID**

**Command**

```bash
export ROS_DOMAIN_ID=122
```

**Explanation**

The ROS Domain ID ensures that the laptop communicates only with the intended BeetleBot. Both the robot and the host computer must use the same Domain ID for successful communication.

**Step 5: Launch the Robot Bringup Package**

**Command**

```bash
ros2 launch lyra_bringup robot.launch.py
```

**Explanation**

This command initializes all the major hardware interfaces of the BeetleBot, including the LiDAR sensor, motor controllers, odometry, TF tree, and communication nodes.

**Note:** Keep this terminal open throughout the experiment because it continuously manages the robot hardware.

![Figure](images/emulator/exp3/e3_A_as_recorded_00_launch.png)

<p style="text-align:center"><em>Emulator started at (-0.5, -0.5), ROS_DOMAIN_ID=122. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 6: Arm the Robot**

Open another terminal and execute:

```bash
ssh veerobot@192.168.0.128
source ~/lyra_ws/install/setup.bash
export ROS_DOMAIN_ID=122
ros2 service call /lyra/arm std_srvs/srv/Trigger
```

**Explanation**

For safety, the BeetleBot starts in a disarmed state. This service call enables the motor controllers, allowing the robot to accept movement commands.

![Figure](images/emulator/exp3/e3_A_as_recorded_01_arm.png)

<p style="text-align:center"><em>Arming the robot. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 7: Execute the Square Path Motion**

**Command**

```bash
ros2 topic pub -r 10 -t 30 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 20 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.0}}" && \
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 30 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 20 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.0}}" && \
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 30 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 20 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.0}}" && \
ros2 topic pub -r 10 -t 10 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 30 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" && \
ros2 topic pub -r 10 -t 15 /cmd_vel_nav geometry_msgs/msg/Twist \
"{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
```

**Explanation**

This command publishes a sequence of Twist messages to the /cmd_vel_nav topic to control the BeetleBot's movement. The robot moves forward at 0.3 m/s, stops briefly, rotates 90° using an angular velocity of 1.0 rad/s, and stops again. This Forward → Stop → Turn → Stop sequence is repeated four times, enabling the robot to traverse a square path before coming to a complete stop.

The geometry_msgs/msg/Twist message defines the robot's motion, where linear.x controls forward movement and angular.z controls rotation. The option -r 10 publishes commands at 10 Hz for smooth motion, -t specifies the number of messages to publish (thereby controlling the duration of each movement), and && ensures that each command executes only after the previous one has finished.

![Figure](images/emulator/exp3/e3_A_as_recorded_02_command.png)

<p style="text-align:center"><em>Square-path command exactly as recorded (turn: 1.0 rad/s for 20 messages). In the emulator this turns about 140 degrees per corner, so the path is a star, not a square. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

![Figure](images/emulator/exp3/e3_B_corrected_90deg_02_command.png)

<p style="text-align:center"><em>Same sequence with the turn shortened to 12 messages (about 90 degrees per corner), which draws a near-square. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

![Figure](images/record/image9.png)

## RESULT

A secure SSH connection was successfully established with the BeetleBot, and the Lyra workspace was initialized using ROS 2 Humble. The robot hardware was activated through the bringup package, and RViz2 was configured to display the Robot Model, TF frames, Odometry, and Map. After arming the robot, velocity commands were published to the /cmd_vel_nav topic, enabling the BeetleBot to move along a square path. The experiment demonstrated successful communication, visualization, and motion control of the robot using ROS 2.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the robot through SSH (or a PC on the same `ROS_DOMAIN_ID`), after bring-up and arming as in Experiment 2.

**Files for this experiment:** [`03-square-path/`](./)

| File | What it is |
|---|---|
| `square_path_as_recorded.sh` | The exact command chain from this record |
| `square_path.sh` | The same square as a loop, with the side length and turn as settings, and `Ctrl+C` that still stops the robot |

```bash
# from the PC, copy the script to the robot once
scp 03-square-path/square_path.sh veerobot@192.168.0.<n>:~/
# on the robot (terminal 2, after arming)
chmod +x ~/square_path.sh
~/square_path.sh                      # 4 sides of ~0.9 m
TURN_MSGS=12 ~/square_path.sh         # tune the corner if it over-turns
```

**Tuning the corner:** a turn lasts `TURN_MSGS / 10` seconds at `TURN` rad/s, so the angle is `TURN × TURN_MSGS / 10` rad. 90° = 1.57 rad, so about 16 messages at 1.0 rad/s in theory. The recorded command used 20 (about 115° in theory; the emulator showed about 140°), so the path looked more like a star than a square. Wheel slip on a real floor changes this: measure one corner and adjust `TURN_MSGS`.

**Expected:** four straight sides with a stop at each corner, ending near the start. Open-loop motion (no feedback), so expect drift: that is the point of the later experiments.

### If it does not work

| Symptom | Fix |
|---|---|
| Corners over- or under-turn | Change `TURN_MSGS` (or `TURN`) and re-run |
| Robot stops between sides for too long | `ros2 topic pub` needs about 1 s to start each time; this is normal |
| Nothing moves | Arm first; check `ros2 topic list` shows `/cmd_vel_nav` |

### VIVA QUESTIONS

1. Why does an open-loop square not close exactly? Name three error sources.
2. How would you close the loop using `/odom`?
3. Why does the `&&` chain stop executing if one `ros2 topic pub` fails?
4. Compute the turn duration for 90° at 0.8 rad/s.

<div class="pagebreak"></div>
