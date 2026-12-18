# ROS 2 Autonomous Navigation (TurtleBot3 + Nav2)

A self-contained ROS 2 Jazzy package demonstrating autonomous SLAM-mapped navigation, continuous waypoint patrol, and automatic Nav2 lifecycle recovery using **TurtleBot3**, **Gazebo Sim**, and **Nav2**.

## Demo
*(8x speed)*



https://github.com/user-attachments/assets/d8ecc207-0b4c-4151-ac71-2908a00c1c7b


## Features
- **One-command launch** (`autonav_demo.launch.py`) bringing up Gazebo, Nav2, RViz2, a lifecycle watchdog, and the patrol node together.
- **Self-healing watchdog** (`nav2_keepalive.py`) that monitors `amcl` and `bt_navigator` and automatically resumes them if Nav2 stalls inactive during startup.
- **Continuous waypoint patrol** (`waypoint_patrol.py`) built on `nav2_simple_commander` (`BasicNavigator`) with refreshed timestamps, costmap clearing on failure, and clean `Ctrl+C` goal cancellation.
- **Saved map** (`maps/tb3_world_map.yaml` / `.pgm`) generated via `slam_toolbox`.

## Quick Start
```bash
# 1. Clone into your ROS 2 workspace
cd ~/ros2_ws/src
git clone https://github.com/sameernaeem24/ros2-autonomous-navigation.git

# 2. Build the package
cd ~/ros2_ws
colcon build --symlink-install --packages-select tb3_autonav_capstone
source install/setup.bash

# 3. Launch everything with one command
ros2 launch tb3_autonav_capstone autonav_demo.launch.py
```
