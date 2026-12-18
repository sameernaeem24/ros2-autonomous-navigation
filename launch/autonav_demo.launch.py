import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                            SetEnvironmentVariable, TimerAction)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('tb3_autonav_capstone')
    gazebo_dir = get_package_share_directory('turtlebot3_gazebo')
    nav2_dir = get_package_share_directory('turtlebot3_navigation2')

    gazebo = IncludeLaunchDescription(PythonLaunchDescriptionSource(
        os.path.join(gazebo_dir, 'launch', 'turtlebot3_world.launch.py')))

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_dir, 'launch', 'navigation2.launch.py')),
        launch_arguments={
            'use_sim_time': 'True',
            'map': os.path.join(pkg, 'maps', 'tb3_world_map.yaml'),
        }.items())

    keepalive = Node(package='tb3_autonav_capstone', executable='nav2_keepalive',
                     output='screen')
    patrol = Node(package='tb3_autonav_capstone', executable='waypoint_patrol',
                  output='screen', condition=IfCondition(LaunchConfiguration('patrol')))

    return LaunchDescription([
        DeclareLaunchArgument('patrol', default_value='true',
                              description='Start the waypoint patrol automatically'),
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        SetEnvironmentVariable('PYTHONUNBUFFERED', '1'),  # show prints immediately
        gazebo,
        TimerAction(period=8.0, actions=[nav2, keepalive]),  # let Gazebo come up first
        TimerAction(period=12.0, actions=[patrol]),
    ])
