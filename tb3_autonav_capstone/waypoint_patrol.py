#!/usr/bin/env python3
"""Endless Nav2 waypoint patrol. All coordinates are in the MAP frame."""
import math
import sys
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.signals import SignalHandlerOptions

# (x, y, yaw_degrees): replace with the values you measure in Step 7
INITIAL_POSE = (0.0, 0.0, 0.0)
WAYPOINTS = [
    (2.55, -0.05, 90.0),
    (2.55, 1.05, 180.0),
    (1.45, 1.05, -90.0),
    (1.45, -0.05, 0.0),
]


def make_pose(nav, x, y, yaw_deg):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = nav.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    yaw = math.radians(yaw_deg)
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def main():
    # Handle Ctrl+C ourselves so we can cancel the active goal
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    nav = BasicNavigator()
    lap = 0
    try:
        if '--no-initial-pose' not in sys.argv:
            nav.setInitialPose(make_pose(nav, *INITIAL_POSE))
        nav.waitUntilNav2Active()

        while rclpy.ok():
            lap += 1
            goals = [make_pose(nav, *w) for w in WAYPOINTS]  # fresh timestamps
            print(f'--- Lap {lap} ---')
            nav.followWaypoints(goals)

            last = None
            while not nav.isTaskComplete():
                fb = nav.getFeedback()
                if fb and fb.current_waypoint != last:
                    last = fb.current_waypoint
                    print(f'Heading to waypoint {last + 1}/{len(goals)}')

            result = nav.getResult()
            if result == TaskResult.SUCCEEDED:
                print('Lap complete')
            elif result == TaskResult.CANCELED:
                break
            else:
                print('Lap failed, clearing costmaps and retrying')
                nav.clearAllCostmaps()
                time.sleep(3.0)
    except KeyboardInterrupt:
        print('Stopping patrol...')
        nav.cancelTask()
    finally:
        nav.destroyNode()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
