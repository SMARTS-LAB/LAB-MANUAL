#!/usr/bin/env bash
# shellcheck disable=SC1090,SC2164  # reference list, copied by hand one step at a time
# Experiment 8: every command from the record, in order. NOT meant to run top to bottom:
# several steps run in their own terminal. Copy them one step at a time.
# The record's workspace was ~/23BMH1029; any name works.
exit 0

# --- Step 1: Create the ROS 2 Workspace
mkdir -p ~/23BMH1029/src

# --- Step 2: Move into the Workspace
cd ~/23BMH1029

# --- Step 3: Install Git
sudo apt update
sudo apt install git

# --- Step 4: Download the TurtleBot3 Packages
cd src
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3.git
git clone -b humble https://github.com/ROBOTIS-GIT/turtlebot3_simulations.git

# --- Step 5: Install All Dependencies
cd ..
rosdep install --from-paths src --ignore-src -r -y

# --- Step 6: Build the Workspace
colcon build

# --- Step 7: Source ROS 2 and the Workspace
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash

# --- Step 8: Choose the Robot Model
export TURTLEBOT3_MODEL=burger

# --- Step 9: Start Gazebo
ros2 launch gazebo_ros gazebo.launch.py

# --- Step 10: Verify the Spawn Service
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
ros2 service list | grep spawn

# --- Step 11: Spawn the TurtleBot3 Burger in Gazebo
ros2 run gazebo_ros spawn_entity.py -entity burger \
-file ~/23BMH1029/install/turtlebot3_gazebo/share/turtlebot3_gazebo/models/turtlebot3_burger/model.sdf \
-x 0 -y 0 -z 0.1

# --- Step 12: Control the Robot Using Keyboard Teleoperation
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# --- Step 13: Launch the TurtleBot3 World in Gazebo
source /opt/ros/humble/setup.bash
source ~/23BMH1029/install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py

# --- Step 14: Start SLAM Using Cartographer
source ~/23BMH1029/install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True

# --- Step 15: Start the Occupancy Grid Node
source ~/23BMH1029/install/setup.bash
ros2 launch turtlebot3_cartographer occupancy_grid.launch.py use_sim_time:=True

# --- Step 16: Visualize the Map in RViz2
source ~/23BMH1029/install/setup.bash
rviz2

# --- Step 17: Drive the Robot to Build the Map
source ~/23BMH1029/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# --- Step 18: Save the Map
source ~/23BMH1029/install/setup.bash
mkdir -p ~/maps
ros2 run nav2_map_server map_saver_cli -f ~/maps/my_world

# --- Step 19: Start Navigation2 with the Saved Map
source ~/23BMH1029/install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/maps/my_world.yaml

# --- Step 20: Set the Initial Pose and Send a Navigation Goal
# (done in RViz2: 2D Pose Estimate, then Nav2 Goal)
