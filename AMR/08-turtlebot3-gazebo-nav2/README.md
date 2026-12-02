# EXP 8: Spawning and Autonomous Navigation of TurtleBot3 in Gazebo Using ROS 2 Humble

## AIM

To create a ROS 2 workspace, download and build the TurtleBot3 packages from GitHub, spawn the TurtleBot3 Burger robot in Gazebo and control it using keyboard teleoperation, generate a 2D map of the TurtleBot3 world using Cartographer SLAM, save the map, and use it for autonomous navigation with Navigation2 (Nav2).

## PRINCIPLE

A ROS 2 workspace is a directory used to organise project files, isolate different code bases, and build custom packages together using the colcon build tool. Source code is placed in the src folder, and colcon build compiles every package inside it, creating the build, install, and log folders. Before ROS 2 commands can be used, the ROS installation and the workspace are sourced so that their packages and environment variables are loaded into the terminal.

Gazebo is a 3D robot simulator with a physics engine. The gazebo_ros package provides the interface between ROS 2 and Gazebo, including the /spawn_entity service, which inserts a robot model (described in an SDF file) into the simulation at a given position. The TURTLEBOT3_MODEL environment variable (burger, waffle, or waffle_pi) tells the launch files which robot model to load. The teleop_twist_keyboard node publishes geometry_msgs/msg/Twist messages on /cmd_vel whenever a key is pressed, and the TurtleBot3 subscribes to this topic and moves accordingly.

SLAM (Simultaneous Localization and Mapping) allows a robot to build a map of an unknown environment while estimating its own position within it. Cartographer reads the LiDAR (/scan), odometry (/odom), and TF data, estimates the robot's pose, and continuously builds a map. The occupancy grid node converts Cartographer's internal map into a nav_msgs/msg/OccupancyGrid message and publishes it on /map, where each cell is marked as free, occupied, or unknown. The use_sim_time:=True argument makes all nodes use the Gazebo simulation clock so that they remain synchronised.

The map is saved using the Nav2 map server as a .pgm (portable grey map) image of the occupied and free areas, and a .yaml file containing the map resolution, origin, and thresholds. Navigation2 then uses this map to localize the robot (AMCL), plan a global path to a goal, and follow it using a local controller while avoiding obstacles, enabling autonomous navigation.

## MATERIALS REQUIRED

- Laptop/Desktop with Ubuntu 22.04 LTS
- Internet connection
- Keyboard and Mouse

## SOFTWARE USED

- ROS 2 Humble
- Gazebo Classic 11 (gazebo_ros)
- TurtleBot3 and TurtleBot3 Simulations packages (GitHub)
- Cartographer SLAM
- Navigation2 (Nav2) and Nav2 Map Server
- RViz2
- Git, rosdep and Colcon Build System
- Terminal

## PROCEDURE

**Step 1: Create the ROS 2 Workspace**

**Command**

```bash
mkdir -p ~/23BMH1029/src
```

**Explanation**

mkdir creates a new directory. The -p (parent) option creates any intermediate folders that do not exist, without an error. ~ refers to the home directory, 23BMH1029 is the name of the workspace, and src is the folder that will contain the ROS packages.

![Figure](images/record/image42.jpg)

**Step 2: Move into the Workspace**

**Command**

```bash
cd ~/23BMH1029
```

**Explanation**

cd (change directory) moves the terminal into the workspace folder, from which all subsequent build commands are executed.

![Figure](images/emulator/exp8/e8_cd_workspace.png)

<p style="text-align:center"><em>Changing into the workspace; src holds the cloned turtlebot3 and turtlebot3_simulations repositories. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 3: Install Git**

**Command**

```bash
sudo apt update
sudo apt install git
```

**Explanation**

sudo (super user do) runs the commands with administrator privileges, and apt (Advanced Package Tool) is the Ubuntu software installer. apt update fetches the most recent package list, and apt install git installs Git, which is used to download projects from GitHub. This step can be skipped if Git is already installed.

![Figure](images/record/image44.jpg)

**Step 4: Download the TurtleBot3 Packages**

**Command**

```bash
cd src
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3.git
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_simulations.git
```

**Explanation**

git clone downloads (clones) an online repository to the computer, and -b humble selects the branch for ROS 2 Humble. The turtlebot3 repository contains the robot description, bringup, Cartographer, and Navigation2 packages, while turtlebot3_simulations contains the Gazebo models, worlds, and launch files. After cloning, the src folder contains the two folders turtlebot3 and turtlebot3_simulations.

![Figure](images/record/image45.jpg)

**Step 5: Install All Dependencies**

**Command**

```bash
cd ..
rosdep install --from-paths src --ignore-src -r -y
```

**Explanation**

cd .. goes back one folder to the workspace root (23BMH1029). rosdep is the ROS dependency manager, which checks all packages and installs missing libraries automatically. --from-paths src looks inside src for ROS packages, --ignore-src does not install packages that are already present in the workspace, -r continues even if a dependency fails, and -y answers yes to all installation prompts.

![Figure](images/record/image46.jpg)

**Step 6: Build the Workspace**

**Command**

```bash
colcon build
```

**Explanation**

colcon is the ROS 2 build system, which compiles every package inside src. After building, the build/, install/, and log/ folders are created in the workspace.

![Figure](images/emulator/exp8/e8_colcon_build.png)

<p style="text-align:center"><em>colcon build --continue-on-error on the lab laptop (ROS 2 Humble). Seven packages built; turtlebot3_node and turtlebot3_fake_node failed because the apt-only dependencies dynamixel_sdk and turtlebot3_msgs are not installed on this laptop.</em></p>

**Step 7: Source ROS 2 and the Workspace**

**Command**

```bash
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
```

**Explanation**

source loads a shell script into the current terminal. The first command loads the ROS 2 Humble environment and all ROS variables, and the second makes the packages built in the workspace available. These commands must be given in every new terminal window.

![Figure](images/emulator/exp8/e8_source.png)

<p style="text-align:center"><em>Sourcing ROS 2 and the 23BMH1029 workspace; the packages built above are now visible to ROS. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 8: Choose the Robot Model**

**Command**

```bash
export TURTLEBOT3_MODEL=burger
```

**Explanation**

export creates an environment variable. TURTLEBOT3_MODEL is read by the TurtleBot3 launch files to select the robot model; its possible values are burger, waffle, and waffle_pi.

![Figure](images/emulator/exp8/e8_model.png)

<p style="text-align:center"><em>TURTLEBOT3_MODEL set to burger. Recreated terminal screenshot (simulated), not captured in the lab.</em></p>

**Step 9: Start Gazebo**

**Command**

```bash
ros2 launch gazebo_ros gazebo.launch.py
```

**Explanation**

ros2 starts the ROS 2 command-line interface, and launch runs a launch file (written in Python, XML, or YAML) that starts multiple nodes together. gazebo_ros is the ROS package that provides the interface between ROS and Gazebo, and gazebo.launch.py starts the Gazebo server, the Gazebo client, and the ROS plugins, opening an empty world.

![Figure](images/record/image28.jpg)

**Step 10: Verify the Spawn Service**

**Command**

```bash
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
ros2 service list | grep spawn
```

**Explanation**

In a new terminal, ros2 service list lists all ROS services. The | (pipe) operator sends the output of the first command into the second, and grep looks for lines matching the keyword spawn. The /spawn_entity service in the output confirms that Gazebo is ready to accept a robot model.

![Figure](images/record/image29.jpg)

**Step 11: Spawn the TurtleBot3 Burger in Gazebo**

**Command**

```bash
ros2 run gazebo_ros spawn_entity.py -entity burger \
-file ~/23BMH1029/install/turtlebot3_gazebo/share/turtlebot3_gazebo/models/turtlebot3_burger/model.sdf \
-x 0 -y 0 -z 0.1
```

**Explanation**

run executes a specific program from a ROS package. spawn_entity.py is the Python script in gazebo_ros that inserts a robot into Gazebo. -entity burger sets the name of the robot inside Gazebo, and -file gives the location of the robot model. model.sdf is the Simulation Description Format file that Gazebo reads to construct the robot. -x and -y set the spawn coordinates, and -z sets the height above the ground. The TurtleBot3 Burger appears in the Gazebo world.

![Figure](images/record/image30.jpg)

![Figure](images/record/image31.jpg)

**Step 12: Control the Robot Using Keyboard Teleoperation**

**Command**

```bash
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Explanation**

In a new terminal, the teleoperation node is started. Each time a key is pressed, it publishes a Twist message on /cmd_vel, and the TurtleBot3 subscribes to it and moves accordingly. The keys are: i – move forward, , – move backward, j – spin left on the spot, l – spin right on the spot, u and o – move forward while turning left and right, m and . – move backward while turning, and k – stop.

![Figure](images/record/image32.jpg)

**Step 13: Launch the TurtleBot3 World in Gazebo**

**Command**

```bash
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

**Explanation**

The previous terminals are closed and a new terminal is opened for mapping. turtlebot3_gazebo is the package containing the Gazebo worlds, robot models, and launch files. turtlebot3_world.launch.py opens Gazebo, loads the TurtleBot3 world, starts the physics engine, spawns the robot, and starts the robot state publisher and the Gazebo plugins, so that the robot is ready with its LiDAR and odometry. Unlike ros2 run, which starts only one node, ros2 launch can start multiple nodes together.

![Figure](images/record/image33.jpg)

**Step 14: Start SLAM Using Cartographer**

**Command**

```bash
source ~/23BMH1029/install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
```

**Explanation**

In a new terminal, this command starts the Cartographer SLAM node. It listens to /scan, /odom, and /tf, estimates the robot's position, and continuously builds a map. turtlebot3_cartographer is the ROS package containing the Cartographer configuration files, cartographer.launch.py starts the Cartographer node with the TF connections and SLAM configuration, and use_sim_time:=True makes it use the Gazebo simulated clock instead of the laptop clock.

**Step 15: Start the Occupancy Grid Node**

**Command**

```bash
source ~/23BMH1029/install/setup.bash
ros2 launch turtlebot3_cartographer occupancy_grid.launch.py use_sim_time:=True
```

**Explanation**

In a new terminal, the occupancy grid node is started. It converts the Cartographer internal map into a nav_msgs/msg/OccupancyGrid message and publishes it on /map, so that the occupied, free, and unknown areas can be used by the rest of the system.

**Step 16: Visualize the Map in RViz2**

**Command**

```bash
source ~/23BMH1029/install/setup.bash
rviz2
```

**Explanation**

RViz2 is a visualization tool that displays the data published by ROS. Using the Add button, the following displays are added: Map (/map), RobotModel, LaserScan (/scan), TF, Odometry, and PointCloud2. The growing map and the LiDAR scan can now be seen in real time.

**Step 17: Drive the Robot to Build the Map**

**Command**

```bash
source ~/23BMH1029/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Explanation**

In a new terminal, the teleoperation node is started, and the robot is driven slowly around the entire TurtleBot3 world using the keyboard. As the robot moves, Cartographer adds the newly scanned areas to the map until the complete environment has been mapped.

**Step 18: Save the Map**

**Command**

```bash
source ~/23BMH1029/install/setup.bash
mkdir -p ~/maps
ros2 run nav2_map_server map_saver_cli -f ~/maps/my_world
```

**Explanation**

In a new terminal, mkdir -p ~/maps creates a maps folder in the home directory. nav2_map_server is the Navigation2 package responsible for loading, saving, and publishing maps, and map_saver_cli is the program that saves the map from the terminal. -f specifies the output file name prefix. Two files are created automatically: my_world.pgm, a greyscale image of the occupied and free areas, and my_world.yaml, which stores the map information (image name, resolution, origin, and occupied/free thresholds).

![Figure](images/record/image34.jpg)

![Figure](images/record/image35.jpg)

**Step 19: Start Navigation2 with the Saved Map**

**Command**

```bash
source ~/23BMH1029/install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/maps/my_world.yaml
```

**Explanation**

The Cartographer, occupancy grid, and teleoperation terminals are closed, while Gazebo is kept running. This command starts the Nav2 stack (map server, AMCL localization, planner, controller, and behaviour servers) with the saved map, and opens RViz2 with the navigation configuration.

![Figure](images/record/image25.jpg)

**Step 20: Set the Initial Pose and Send a Navigation Goal**

**Explanation**

In RViz2, the 2D Pose Estimate tool is used to click and drag at the robot's actual position and heading in the map, so that AMCL can localize the robot; the LiDAR scan then aligns with the map walls. The Nav2 Goal tool is then used to click and drag at the desired goal position and orientation. Nav2 plans a global path, and the TurtleBot3 autonomously follows it to the goal while avoiding obstacles.

## RESULT

A ROS 2 workspace was created, and the TurtleBot3 packages were cloned from GitHub, their dependencies installed using rosdep, and the workspace built using colcon build. The TurtleBot3 Burger was spawned in Gazebo using the spawn_entity service and controlled using keyboard teleoperation. A 2D occupancy grid map of the TurtleBot3 world was generated using Cartographer SLAM, visualized in RViz2, and saved using the Nav2 map saver. Using the saved map, Navigation2 localized the robot and autonomously navigated it to the goals set in RViz2, demonstrating spawning, mapping, and autonomous navigation of a mobile robot in simulation using ROS 2 Humble.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the PC only (Ubuntu 22.04 + ROS 2 Humble + Gazebo Classic). No robot.

**Files for this experiment:** [`08-turtlebot3-gazebo-nav2/`](./) (`commands.sh` lists every command in order).

```bash
# one time: tools and the TurtleBot3 source
sudo apt install -y git python3-colcon-common-extensions python3-rosdep \
  ros-humble-gazebo-ros-pkgs ros-humble-cartographer-ros ros-humble-navigation2 \
  ros-humble-nav2-bringup ros-humble-teleop-twist-keyboard
mkdir -p ~/amr_ws/src && cd ~/amr_ws/src
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3.git
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_simulations.git
cd ~/amr_ws && rosdep install --from-paths src --ignore-src -r -y && colcon build --symlink-install

# every terminal
source /opt/ros/humble/setup.bash && source ~/amr_ws/install/setup.bash
export TURTLEBOT3_MODEL=burger
```

| Step | Terminal | Command |
|---|---|---|
| World + robot | 1 | `ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py` |
| SLAM | 2 | `ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True` |
| Drive to map | 3 | `ros2 run teleop_twist_keyboard teleop_twist_keyboard` |
| Save map | 3 | `mkdir -p ~/maps && ros2 run nav2_map_server map_saver_cli -f ~/maps/my_world` |
| Navigate | 2 (after `Ctrl+C` on SLAM) | `ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/maps/my_world.yaml` |
| In RViz2 | – | **2D Pose Estimate** where the robot is, then **Nav2 Goal** |

`rviz2` opens with Cartographer and with Nav2. The record also spawned the robot by hand into an empty world (`spawn_entity.py`); `commands.sh` keeps that variant.

**Expected:** a grey/black map builds while you drive; it is saved as `my_world.pgm` + `my_world.yaml`; after the pose estimate, Nav2 plans a green path and drives the robot to the goal around obstacles.

### If it does not work

| Symptom | Fix |
|---|---|
| Gazebo hangs on first start | It is downloading models; wait, or check the internet |
| `Address already in use` / old Gazebo | `killall -9 gzserver gzclient` |
| Robot not in Gazebo | `TURTLEBOT3_MODEL` not exported in that terminal |
| AMCL "Please set the initial pose" | Click **2D Pose Estimate** in RViz2 |
| Map empty / robot jumps | Missing `use_sim_time:=True` on one of the launches |

### VIVA QUESTIONS

1. What does SLAM output, and how is it different from localization with AMCL?
2. Why must every node use `use_sim_time:=True` in Gazebo?
3. What do the `.pgm` and `.yaml` map files each hold?
4. Name the global and local planners Nav2 uses by default.
5. What is a costmap inflation layer for?

<div class="pagebreak"></div>
