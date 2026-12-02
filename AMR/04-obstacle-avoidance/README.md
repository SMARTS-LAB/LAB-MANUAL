# EXP 4: Autonomous LiDAR-Based Obstacle Avoidance of BeetleBot Using ROS 2

## AIM

To write a custom ROS 2 Python node that subscribes to the BeetleBot's LiDAR scan (/scan), detects obstacles within a safe distance directly ahead, and autonomously publishes velocity commands to /cmd_vel_nav so that the robot turns away from the obstacle instead of colliding with it, and to register, build, and run this node as an installable package entry point.

## PRINCIPLE

Reactive obstacle avoidance is one of the simplest forms of autonomous navigation. A ROS 2 node closes a sense–act control loop by subscribing to a sensor topic and publishing to a velocity topic at the same time. In this experiment, the node subscribes to the /scan topic (sensor_msgs/msg/LaserScan) published by the BeetleBot's LiDAR and publishes geometry_msgs/msg/Twist commands to the /cmd_vel_nav topic that drives the robot.

A LiDAR scan provides 360° of range readings. To detect obstacles directly in the robot's path, only a "front window" of readings centred on the forward direction is considered, and readings outside the sensor's valid range (range_min to range_max) are discarded. The minimum valid distance in this window is compared with a safe distance threshold of 0.5 m. If an obstacle is closer than this threshold, the robot stops moving forward and rotates in place (angular velocity 0.4 rad/s); otherwise, it drives straight ahead at 0.2 m/s.

For the node to be launched with the ros2 run command, it is registered as a console_scripts entry point in the package's setup.py file. For safety, the node intercepts the SIGINT signal (Ctrl+C) and publishes zero-velocity commands before exiting, so that the robot is brought to a complete stop instead of continuing with the last velocity command.

## MATERIALS REQUIRED

- BeetleBot (Lyra) Mobile Robot with LiDAR sensor
- Laptop/Desktop with Ubuntu 22.04 LTS
- Wi-Fi connection to the BeetleBot
- Keyboard and Mouse

## SOFTWARE USED

- ROS 2 Jazzy (on the BeetleBot)
- Python 3 (rclpy)
- Colcon Build System
- nano Text Editor
- SSH
- Terminal

## PROCEDURE

**Step 1: Verify the Robot Bringup and Active Topics**

**Command**

```bash
source ~/lyra_ws/install/setup.bash
export ROS_DOMAIN_ID=124
ros2 topic list
```

**Explanation**

With the robot's hardware bringup (ros2 launch lyra_bringup robot.launch.py) already running in Terminal 1, the PC terminal is set to the same ROS Domain ID as the robot (124), so that it communicates only with this BeetleBot. The source command reports "No such file or directory" on the PC because the lyra_ws workspace exists only on the robot; this is expected and harmless. The ros2 topic list command confirms that /scan (LiDAR), /cmd_vel_nav (drive command), /imu/data and the camera topics are live before the control node is written.

![Figure](images/emulator/exp4/e4_03_topic_list.png)

<p style="text-align:center"><em>Active topics (ROS_DOMAIN_ID=124). Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 2: Write the Obstacle Avoidance Node**

**Command**

```bash
cd ~/lyra_ws/src/lyra_control/lyra_control/
nano obstacle_avoidance.py
```

**Explanation**

In Terminal 2 (connected to the robot through SSH), the existing script is opened in nano, cleared using Ctrl+K, and the complete obstacle avoidance node is written in its place.

The node's \_\_init\_\_ method subscribes to /scan and creates a publisher on /cmd_vel_nav. It sets safe_distance = 0.5 m, move_speed = 0.2 m/s and turn_speed = 0.4 rad/s as the tunable thresholds.

On every incoming scan, scan_callback takes a front window of readings centred on the robot's forward direction (num_readings / 6 samples from each end of the array, wrapped around 0°) and filters out readings outside [range_min, range_max]. If no valid front readings exist, a zero-velocity Twist is published as a safe default. Otherwise, the closest valid obstacle distance (min_front_distance) is found: if it is less than 0.5 m, the node logs a warning and publishes angular.z = turn_speed with linear.x = 0 to turn away; if not, it publishes linear.x = move_speed with angular.z = 0 to drive straight ahead.

The signal_handler, registered against SIGINT (Ctrl+C), publishes 20 zero-velocity Twist messages over 0.4 s before destroying the node and exiting, ensuring the wheels come to a full stop.

![Figure](images/record/image75.png)

![Figure](images/record/image17.png)

![Figure](images/record/image18.png)

**Step 3: Save the Script and Make It Executable**

**Command**

```bash
Ctrl+O, Enter
Ctrl+X
chmod +x obstacle_avoidance.py
```

**Explanation**

Ctrl+O followed by Enter saves the file under its existing name (obstacle_avoidance.py), and Ctrl+X exits nano. The chmod +x command sets the executable permission on the script, which is required for a ROS 2 Python node referenced by a console_scripts entry point.

![Figure](images/record/image19.png)

**Step 4: Register the Entry Point in setup.py**

**Command**

```bash
cd ~/lyra_ws/src/lyra_control/
nano setup.py
'obstacle_avoid = lyra_control.obstacle_avoidance:main',
```

**Explanation**

The package root contains setup.py. Inside entry_points → console_scripts, the line obstacle_avoid = lyra_control.obstacle_avoidance:main is added. This registers obstacle_avoid as a command name that points to the main() function of the obstacle_avoidance module, which allows the node to be launched using ros2 run lyra_control obstacle_avoid. The existing cmd_vel_mux and joy_teleop_wrapper entries are left unchanged.

![Figure](images/emulator/exp4/e4_05_chmod_setup.png)

<p style="text-align:center"><em>Making obstacle_avoidance.py executable and the obstacle_avoid entry point in setup.py. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 5: Build the Package and Launch the Node**

**Command**

```bash
ssh veerobot@192.168.0.124
cd ~/lyra_ws
colcon build --packages-select lyra_control
source install/setup.bash
ros2 run lyra_control obstacle_avoid
```

**Explanation**

The ssh command reconnects to the robot for the build-and-run session. The colcon build --packages-select lyra_control command compiles only the lyra_control package instead of the whole workspace, which is faster during development; the log confirms "Finished <<< lyra_control". The workspace is then re-sourced so that the newly built obstacle_avoid entry point is available.

The ros2 run command launches the node, which prints "Obstacle Avoidance Node started.

Monitoring /scan..." followed by "Obstacle detected at 0.40m! Turning away..." as soon as the LiDAR detects an object within the 0.5 m safe distance.

![Figure](images/emulator/exp4/e4_06_build.png)

<p style="text-align:center"><em>Building lyra_control and listing its executables (obstacle_avoid present). Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

![Figure](images/record/image87.png)

![Figure](images/emulator/exp4/e4_08_run_log.png)

<p style="text-align:center"><em>obstacle_avoid running: scan readings and turn-away decisions. Simulated: captured from the lyra_sim emulator (no robot hardware).</em></p>

**Step 6: Stop the Robot Safely**

**Command**

```bash
Ctrl+C
ros2 service call /lyra/disarm std_srvs/srv/Trigger
```

**Explanation**

Pressing Ctrl+C in the node's terminal triggers the SIGINT signal handler, which publishes 20 zero-velocity Twist messages (about 0.4 s at 50 Hz) before the node exits, so the wheels are explicitly halted. The disarm service call can be used as a global software stop if needed. Since the node also publishes a zero-velocity command whenever no valid front readings are available, a momentary LiDAR dropout causes the robot to stop rather than drive blind.

## RESULT

The obstacle_avoidance.py node was written, made executable, and registered as the obstacle_avoid console-script entry point in the lyra_control package. The package was built using colcon build and launched with ros2 run lyra_control obstacle_avoid. The node continuously processed the LiDAR /scan data, correctly detected obstacles within the 0.5 m safe distance (at approximately 0.40–0.46 m), and published turn-away velocity commands to /cmd_vel_nav. The experiment demonstrated a working reactive obstacle avoidance control loop on the physical BeetleBot using ROS 2.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the robot (SSH). The node goes into the robot's own `lyra_control` package, as the handout says. Terminal 1 runs the bring-up as in Experiment 2.

**Files for this experiment:** [`04-obstacle-avoidance/`](./)

| File | What it is |
|---|---|
| `obstacle_avoidance.py` | The node used in this record, from the instructor's handout (front window, turn away when closer than 0.5 m) |
| `obstacle_avoidance_v2.py` | The instructor's updated version: left/front/right windows, reverse-then-turn state machine |
| `setup_entry_point.txt` | The line to add to `lyra_control/setup.py` |

```bash
# PC: copy the node to the robot (keep a backup of the robot's original first)
ssh veerobot@192.168.0.<n> "cp ~/lyra_ws/src/lyra_control/lyra_control/obstacle_avoidance.py{,.bak} 2>/dev/null; true"
scp 04-obstacle-avoidance/obstacle_avoidance.py veerobot@192.168.0.<n>:~/lyra_ws/src/lyra_control/lyra_control/

# Robot (terminal 2)
cd ~/lyra_ws/src/lyra_control
nano setup.py        # under console_scripts add: 'obstacle_avoid = lyra_control.obstacle_avoidance:main',
cd ~/lyra_ws
colcon build --packages-select lyra_control
source install/setup.bash
export ROS_DOMAIN_ID=<n>
ros2 service call /lyra/arm std_srvs/srv/Trigger
ros2 run lyra_control obstacle_avoid       # Ctrl+C stops the wheels (20 zero commands)
```

**Expected log:** `Obstacle Avoidance Node started. Monitoring /scan...`, then `Obstacle detected at 0.40m! Turning away...` when something is closer than 0.5 m in front.

**Safety:** first run with the wheels lifted, then on the floor with 1 m clear around it. One person keeps a hand near the power switch.

### If it does not work

| Symptom | Fix |
|---|---|
| `No executable found` | The `setup.py` line is missing, or you didn't rebuild and `source install/setup.bash` |
| Node runs, robot does not move | Not armed, or bring-up (terminal 1) not running |
| Turns forever | Something inside 0.5 m (a wall, or the payload in the LiDAR plane); move it, or lower `safe_distance` |
| No `/scan` data | Bring-up without the LiDAR; check `ros2 topic hz /scan` |

### VIVA QUESTIONS

1. Why is the `setup.py` `entry_points` edit required before `ros2 run` works?
2. Why `--packages-select`, and why re-`source` after building?
3. Explain v2's reverse-then-turn state machine.
4. Why compare left and right distances instead of always turning one way?
5. What are the limits of reactive avoidance compared with Nav2 (local minima, no map)?
6. What does the node do if `/scan` stops arriving?

<div class="pagebreak"></div>
