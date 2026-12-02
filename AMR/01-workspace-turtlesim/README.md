# EXP: 1 Workspace Setup and Turtlesim Simulation Using ROS 2 Humble

## AIM

To create and configure a ROS 2 Humble workspace, build the workspace, permanently source the ROS environment, and verify the installation by controlling the Turtlesim robot using keyboard teleoperation.

## PRINCIPLE

Robot Operating System 2 (ROS 2) is an open-source software framework used for developing robotic applications. It provides tools and libraries that enable communication between different parts of a robot, such as sensors, controllers, and actuators. Before developing any ROS-based application, a workspace must be created where packages and projects are stored.

A ROS workspace acts as the development environment for writing, compiling, and executing robotic programs. After the workspace is created, it is built using the colcon build system. To avoid manually configuring the environment every time a new terminal is opened, the workspace is added to the bashrc file, allowing it to be sourced automatically.

Turtlesim is a lightweight simulator included with ROS 2 that provides a simple graphical turtle. It is commonly used to verify that ROS has been installed correctly and to understand the basic concepts of ROS nodes, topics, and message passing. The turtle can be controlled using keyboard teleoperation, making it an ideal introductory simulation before working with physical robots.

## MATERIALS REQUIRED

- Laptop/Desktop running Ubuntu 22.04 LTS
- Keyboard
- Internet connection

## SOFTWARE USED

- Ubuntu 22.04 LTS
- ROS 2 Humble
- Turtlesim
- Terminal
- Colcon Build System

## PROCEDURE

**Step 1: Source the ROS 2 Humble Environment**

**Command**

```bash
source /opt/ros/humble/setup.bash
```

**Explanation**

This command loads the ROS 2 Humble environment into the current terminal session. It configures the necessary environment variables required to use ROS 2 commands. This command must be executed before working with any ROS 2 packages.

![Figure](images/emulator/exp1/e1_01_source_ros.png)

<p style="text-align:center"><em>Sourcing the ROS 2 Humble environment (ROS_DISTRO = humble). Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 2: Create the Workspace**

**Command**

```bash
mkdir -p ~/23BMH1029/src
```

**Explanation**

This command creates a new ROS 2 workspace named 23BMH1029, where 23BMH1029 is the registration number. The -p option automatically creates all required parent directories, while the src folder stores the source code of ROS packages.

![Figure](images/emulator/exp1/e1_02_mkdir.png)

<p style="text-align:center"><em>Creating the workspace 23BMH1029/src. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 3: Navigate to the Workspace**

**Command**

```bash
cd ~/23BMH1029
```

**Explanation**

This command changes the current working directory to the newly created ROS workspace. All subsequent build commands will be executed from this directory.

![Figure](images/emulator/exp1/e1_03_cd.png)

<p style="text-align:center"><em>Changing into the workspace. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 4: Build the Workspace**

**Command**

```bash
colcon build
```

**Explanation**

The colcon build command compiles all packages available in the workspace. Even though the workspace is currently empty, building it generates the necessary folders (build, install, and log) required for future ROS development.

![Figure](images/emulator/exp1/e1_04_colcon_build.png)

<p style="text-align:center"><em>colcon build on the empty workspace. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 5: Source the Workspace**

**Command**

```bash
source 23BMH1029/install/setup.bash
```

**Explanation**

This command in a new terminal window loads the environment of the workspace that was just built. It enables ROS 2 to recognize packages that will be created inside this workspace.

**Step 6: Configure the Workspace to Load Automatically**

**Command**

```bash
gedit ~/.bashrc
```

**Explanation**

This command opens the .bashrc file in the Gedit text editor. The .bashrc file is a shell configuration file that is executed automatically every time a new terminal is opened. By adding the workspace sourcing command to this file, the ROS 2 workspace will be loaded automatically, eliminating the need to source it manually each time. Scroll to the end of the .bashrc file and add the following line:

```bash
source ~/23BMH1029/install/setup.bash
```

Save the file and close the editor.

![Figure](images/record/image92.png)

**Step 7: Reload the Bash Configuration**

**Command**

```bash
source ~/.bashrc
```

**Explanation**

This command reloads the updated ..bashrc file without requiring the terminal to be restarted. It immediately applies the changes made in the previous step.

**Step 8: Install Turtlesim**

**Command**

```bash
sudo apt update
```

**Explanation**

This command updates the Ubuntu package list to ensure that the latest package information is available before installing new software.

![Figure](images/record/image95.png)

**Step 9: Install the Turtlesim Package**

**Command**

```bash
sudo apt install ros-humble-turtlesim
```

**Explanation**

This command installs the Turtlesim simulator included with ROS 2 Humble. It provides a simple graphical turtle that can be used to learn basic ROS concepts and verify that the ROS installation is functioning correctly.

![Figure](images/record/image94.png)

**Step 10: Launch Turtlesim**

**Command**

```bash
ros2 run turtlesim turtlesim_node
```

**Explanation**

This command starts the Turtlesim node and opens a graphical simulation window containing the turtle. The turtle waits for movement commands from another ROS node.

![Figure](images/record/image98.png)

**Step 11: Control the Turtle** (Open a new terminal, source the ROS environment if necessary, and run:)

```bash
ros2 run turtlesim turtle_teleop_key
```

**Explanation**

This command starts the keyboard teleoperation node. The node publishes velocity commands based on the arrow keys pressed, allowing the turtle to move forward, backward, left, and right within the simulation window.

![Figure](images/record/image97.png)

## RESULT

A ROS 2 Humble workspace named 23BMH1029 was successfully created and configured. The workspace was built using the Colcon build system and permanently added to the .bashrc configuration file. The Turtlesim package was installed successfully, and the turtle was controlled using keyboard teleoperation, confirming that the ROS 2 installation and workspace configuration were functioning correctly.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the PC only (Ubuntu 22.04 + ROS 2 Humble). No robot needed. Without Ubuntu, `docker run -it ros:humble` works for everything except the turtlesim window.

**Files for this experiment:** [`01-workspace-turtlesim/`](./)

| Terminal | Command | What you should see |
|---|---|---|
| 1 | `source /opt/ros/humble/setup.bash` | nothing (no error) |
| 1 | `mkdir -p ~/amr_ws/src && cd ~/amr_ws && colcon build` | `Summary: 0 packages finished` (empty workspace builds) |
| 1 | `source ~/amr_ws/install/setup.bash` | nothing |
| 1 | `echo "source ~/amr_ws/install/setup.bash" >> ~/.bashrc` | every new terminal is ready |
| 1 | `sudo apt install -y ros-humble-turtlesim` | installed |
| 1 | `ros2 run turtlesim turtlesim_node` | blue window with a turtle |
| 2 | `ros2 run turtlesim turtle_teleop_key` | arrow keys move the turtle (keep this terminal focused) |
| 3 | `ros2 node list` | `/turtlesim`, `/teleop_turtle` |
| 3 | `ros2 topic echo /turtle1/pose` | x, y, theta change as it moves |
| 3 | `ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: 1.8}}"` | turtle drives an arc |
| 3 | `rqt_graph` | teleop → `/turtle1/cmd_vel` → turtlesim |

The record names the workspace after the register number (`~/23BMH1029`). Any name works; this manual uses `~/amr_ws`.

### If it does not work

| Symptom | Fix |
|---|---|
| `Package 'turtlesim' not found` | `sudo apt install ros-humble-turtlesim`, then open a new terminal |
| `ros2: command not found` | `source /opt/ros/humble/setup.bash` (add it to `~/.bashrc`) |
| Arrow keys do nothing | Click into the teleop terminal; it must have keyboard focus |
| No window appears (WSL / SSH) | Use native Ubuntu, WSLg on Windows 11, or `ssh -X` |

### VIVA QUESTIONS

1. Which node is the publisher and which the subscriber? How do you prove it from the CLI?
2. What happens if two nodes publish to `/turtle1/cmd_vel` at once?
3. Underlay vs overlay: what happens if you forget to `source` your workspace?
4. What replaced `roscore` in ROS 2?
5. Why is the workspace built with `colcon` even when it has no packages?

<div class="pagebreak"></div>
