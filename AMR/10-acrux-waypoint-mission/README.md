# EXP 10: Demonstration – Autonomous Multi-Waypoint Navigation of the Acrux AMR Using ROS 2 Nav2

## AIM

To demonstrate autonomous navigation of the Acrux mobile robot through up to four pre-surveyed waypoints on a map, stopping and waiting at each waypoint until the operator confirms, avoiding unexpected obstacles on the way, and finally returning to the home position.

## PRINCIPLE

Autonomous navigation in ROS 2 is carried out by the Nav2 navigation stack. Localisation maintains the map → odom → base_link transform chain, the global planner computes a route on the global costmap, the local controller (DWB) follows this path while avoiding obstacles on the local costmap, and a behaviour tree handles retries and recovery actions. Goals are sent to Nav2 from a Python program using the nav2_simple_commander API.

Obstacles detected by the LiDAR (/scan) and the Intel RealSense depth camera (/camera/points) are marked on a costmap grid and inflated by the robot's radius plus a safety margin (0.55 m on the Acrux). For this reason, each waypoint must be placed with a standoff from the target, and travel lanes must be at least about 1.5 m wide.

Before navigation, a map of the environment is built using SLAM, and the home pose and waypoint poses are surveyed in the map frame. The mission logic is a ROS-free finite state machine (mission.py): IDLE → NAVIGATING → AT_WAYPOINT → NAVIGATING … → RETURNING_HOME → DONE. If navigation fails, the robot retries automatically and then enters the BLOCKED state, where the operator can retry (r), skip (s), or send the robot home (h); the mission can also be paused (p) or quit (q). Since this logic does not depend on ROS, every path through it can be tested with pytest (60 tests).

Safety is layered: costmap re-planning, a speed cap of 0.3 m/s, a collision monitor with a stop box and a slow-down box (running on the robot so that loss of Wi-Fi cannot disable it), operator commands, and finally the physical emergency stop.

## MATERIALS REQUIRED

- VEEROBOT Acrux mobile robot (approx. 0.76 × 0.80 m) with LiDAR, Intel RealSense depth camera and micro-ROS base
- Laptop with ROS 2 and nav2_simple_commander, on the same Wi-Fi network and ROS_DOMAIN_ID as the robot
- Cardboard boxes as test obstacles
- Tape for floor markers

## SOFTWARE USED

- ROS 2 Humble
- Nav2 Navigation Stack and nav2_simple_commander
- SLAM Toolbox and map_saver_cli
- micro-ROS Agent
- RViz2 and Gazebo
- Python 3 and pytest
- waypoint_mission project (mission code, configuration and tools)
- Terminal

## PROCEDURE

**Step 1: Run the Mission Unit Tests**

**Command**

```bash
cd waypoint_mission
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
pytest
```

**Explanation**

A Python virtual environment is created on the PC, the required packages are installed, and the unit tests of the mission state machine are run. All 60 tests are expected to pass before the robot is used.

**Step 2: Connect to the Robot and Check Its Status**

**Command**

```bash
./acrux status
./acrux ros 'printenv ROS_DISTRO'
```

**Explanation**

From the waypoint_mission/tools/ folder, the acrux helper script checks the connection to the robot and prints the ROS 2 distribution running on it.

**Step 3: Switch the Robot to Development Mode**

**Command**

```bash
./dev-mode.sh on
./acrux ros 'ros2 node list'
```

**Explanation**

Development mode stops the robot's default demo software so that the user's nodes can be run. The node list is checked to confirm that it is empty.

**Step 4: Start the micro-ROS Agent and Test the Drive**

**Command**

```bash
./acrux drive 0.1 0 1.5
```

**Explanation**

The micro-ROS agent connects the PC-side ROS 2 graph to the robot's motor base. With the wheels lifted off the ground, the robot is commanded to move forward at 0.1 m/s for 1.5 s to verify that the drive works.

**Step 5: Check the LiDAR and Depth Camera**

**Command**

```bash
./acrux ros 'ros2 topic hz /scan'
ros2 topic hz /camera/points
```

**Explanation**

The publishing rates of the LiDAR scan and the RealSense point cloud are checked. The stability of the camera stream, the CPU load, and whether the camera detects obstacles that the LiDAR misses (such as a table edge) are noted.

**Step 6: Build and Save the Map Using SLAM**

**Command**

```bash
./acrux teleop
ros2 run nav2_map_server map_saver_cli -f <map_name>
```

**Explanation**

The robot is driven slowly around the environment using teleoperation while SLAM builds the map. Loops are closed by revisiting earlier areas, and the finished map is saved using map_saver_cli. The map, LiDAR view and camera feed are displayed on the operator dashboard.

![Figure](images/record/image55.png)

**Step 7: Survey the Home Position and Waypoints**

**Command**

```bash
ros2 topic echo /goal_pose
ros2 topic echo /amcl_pose
```

**Explanation**

The home pose and four waypoint poses are recorded in the map frame, either by using the 2D Goal Pose tool in RViz2 and echoing /goal_pose, or by driving to each point and reading /amcl_pose. The poses (robot centre, at least 0.8 m from the target) are entered in waypoints.yaml and marked surveyed: true.

![Figure](images/record/image56.png)

**Step 8: Set Up the Safety Layer**

**Command**

```bash
ros2 topic info /cmd_vel -v
ros2 topic list | grep cmd_vel
ros2 launch launch/safety.launch.py cmd_vel_in:=<nav2_output> cmd_vel_out:=cmd_vel
```

**Explanation**

The actual velocity command chain on the robot is identified first. The safety launch file then inserts the collision monitor between the Nav2 velocity output and the robot's cmd_vel input. It is tested by teleoperating the robot forward and placing a cardboard box in front of it; the robot must stop.

**Step 9: Run the Waypoint Mission**

**Command**

```bash
python3 mission_node.py --count N
```

**Explanation**

The mission is tested step by step, stopping at the first failure: first in Gazebo (--sim), then on the robot with its wheels lifted, then on the floor with cardboard obstacles, and finally as a rehearsal with 3 and then 4 waypoints. The --count argument sets the number of waypoints and has no default value, so the operator must always choose it explicitly.

Pressing y or Enter starts the mission and confirms each waypoint. The other operator commands are: s – skip, r – retry, p – pause/resume, h – return home, and q – quit.

![Figure](images/record/image57.png)

**Step 10: Test Obstacle Avoidance During the Mission**

**Explanation**

During one run, a box is placed in the robot's path. The costmap marks the new obstacle and Nav2 re-plans around it; if the obstacle enters the stop box, the collision monitor halts the robot. The robot's response is observed and noted.

![Figure](images/record/image58.png)

## RESULT

The working of the Acrux autonomous mobile robot was demonstrated. A map of the laboratory was built using SLAM, and the home position and waypoints were surveyed in the map frame. Using the Nav2 navigation stack and the waypoint mission program, the robot navigated autonomously to the waypoints, waited at each one for operator confirmation, avoided obstacles placed in its path, and returned to the home position. The demonstration showed how SLAM, localisation, path planning, a mission state machine, and a layered safety system work together for autonomous navigation of a mobile robot using ROS 2.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

**DRIVE LINK**

<https://drive.google.com/drive/folders/1iVVNKbl5wCkGAXaUdZoDqvOzTDN6pnzc?usp=drive_link>

## RUN IT YOURSELF

This experiment has its own repository with the full code, tests, setup scripts and a step-by-step guide:
**<https://github.com/SMARTS-LAB/acrux-waypoint>**. Follow its README section *Step by step: from clone to a running mission*.

**Files for this experiment:** [`10-acrux-waypoint-mission/`](./) (pointer and summary).

| Where | What runs |
|---|---|
| Laptop (Ubuntu 22.04 + Humble) | `mission_node.py` (the mission), `tools/acrux_gui.py` (control panel) |
| Acrux robot (Humble, supplier stack) | Nav2, SLAM/AMCL, LiDAR, RealSense, ESP32 bridge, the collision monitor (safety layer) |

Short version:

```bash
git clone https://github.com/SMARTS-LAB/acrux-waypoint.git && cd acrux-waypoint
scripts/install.sh            # Ubuntu 22.04 only; add --sim for Gazebo
scripts/doctor.sh             # checks OS, ROS, packages, SSH, robot; fix every FAIL
tools/setup-key.sh            # once: SSH key to the robot
tools/acrux_gui.py            # map, place home + waypoints, start the mission
```

**Status, honestly:** the mission logic is unit-tested and the full mission ran in Gazebo (4 waypoints and home). It has **not yet run end to end on the real robot**; see the repository's `docs/KNOWN_ISSUES.md`.

### VIVA QUESTIONS

1. Describe the mission state machine and what each operator key does.
2. Why wait for a human "yes" rather than a timer?
3. Name the five safety layers and which ones run on the robot.
4. Why must the stop polygon be front-only?
5. What is inflation, and how does it constrain waypoint placement?
6. What is AMCL, and why does its absence matter on a saved map?
7. Why does `mission_node.py` refuse to run when `surveyed: false`?

<div class="pagebreak"></div>
