#!/usr/bin/env python3
"""Keeps Nav2 alive: if a lifecycle manager leaves its nodes inactive, wake it."""
import rclpy
from lifecycle_msgs.msg import State
from lifecycle_msgs.srv import GetState
from nav2_msgs.srv import ManageLifecycleNodes
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

# (lifecycle manager, one node that it manages)
PAIRS = [('lifecycle_manager_localization', 'amcl'),
         ('lifecycle_manager_navigation', 'bt_navigator')]
INACTIVE_GRACE = 12.0       # seconds a node may sit inactive before we resume it
UNCONFIGURED_GRACE = 45.0   # seconds before we restart a node that never configured
STARTUP, RESUME = 0, 2      # ManageLifecycleNodes commands


class Nav2KeepAlive(Node):
    def __init__(self):
        super().__init__('nav2_keepalive')
        self.watch = {}
        for manager, node in PAIRS:
            self.watch[manager] = {
                'node': node,
                'state_client': self.create_client(GetState, f'/{node}/get_state'),
                'manage_client': self.create_client(
                    ManageLifecycleNodes, f'/{manager}/manage_nodes'),
                'state': None, 'since': self.now(), 'busy': False, 'seen_active': False,
            }
        self.create_timer(2.0, self.tick)
        self.get_logger().info('Nav2 keepalive watching amcl and bt_navigator')

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def tick(self):
        for manager, w in self.watch.items():
            if w['busy'] or not w['state_client'].service_is_ready():
                continue
            w['busy'] = True
            future = w['state_client'].call_async(GetState.Request())
            future.add_done_callback(lambda f, m=manager: self.on_state(m, f))

    def on_state(self, manager, future):
        w = self.watch[manager]
        w['busy'] = False
        if future.cancelled() or future.exception() is not None:
            return
        state_id = future.result().current_state.id
        if state_id != w['state']:
            w['state'] = state_id
            w['since'] = self.now()
        waited = self.now() - w['since']

        if state_id == State.PRIMARY_STATE_ACTIVE:
            if not w['seen_active']:
                w['seen_active'] = True
                self.get_logger().info(f"{w['node']} is active")
        elif state_id == State.PRIMARY_STATE_INACTIVE and waited > INACTIVE_GRACE:
            self.send(manager, RESUME, f"{w['node']} stuck inactive")
        elif state_id == State.PRIMARY_STATE_UNCONFIGURED and waited > UNCONFIGURED_GRACE:
            self.send(manager, STARTUP, f"{w['node']} never configured")

    def send(self, manager, command, reason):
        w = self.watch[manager]
        client = w['manage_client']
        if not client.service_is_ready():
            return
        w['since'] = self.now()  # space out retries
        w['seen_active'] = False
        self.get_logger().warning(f'{reason}: asking {manager} to recover')
        request = ManageLifecycleNodes.Request()
        request.command = command
        client.call_async(request)


def main(args=None):
    rclpy.init(args=args)
    node = Nav2KeepAlive()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
