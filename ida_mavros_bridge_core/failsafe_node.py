#!/usr/bin/env python3
# =============================================================================
# failsafe_node.py — MAVROS Bağlantı İzleme ve RTL Tetikleyici
# =============================================================================
# /mavros/state topic'ini izler. 3 saniyelik sessizlikte veya
# connected=False durumunda RTL (Return To Launch) komutu gönderir.
# /failsafe/triggered (Bool) yayınlayarak mission_node'u bilgilendirir.
# =============================================================================

import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

from std_msgs.msg import Bool
from mavros_msgs.msg import State as MavState
from mavros_msgs.srv import CommandLong, SetMode

# MAVLink komut kodu: MAV_CMD_NAV_RETURN_TO_LAUNCH = 20
_MAV_CMD_RTL = 20
_TIMEOUT_SEC = 3.0


class FailsafeNode(Node):
    def __init__(self):
        super().__init__('failsafe_node')

        self.declare_parameter('timeout_sec', _TIMEOUT_SEC)
        self._timeout = self.get_parameter('timeout_sec').value

        self._last_state_time = time.time()
        self._connected       = False
        self._triggered       = False

        sensor_qos = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=5,
        )

        self.create_subscription(
            MavState, '/mavros/state',
            self._state_callback, sensor_qos)

        self._triggered_pub = self.create_publisher(Bool, '/failsafe/triggered', 10)

        self._cmd_client  = self.create_client(CommandLong, '/mavros/cmd/command')
        self._mode_client = self.create_client(SetMode, '/mavros/set_mode')

        # 1 Hz izleme
        self.create_timer(1.0, self._check)

        self.get_logger().info('Failsafe düğümü başlatıldı.')

    # ─────────────────────────────────────────────────────────────────────────

    def _state_callback(self, msg: MavState):
        self._last_state_time = time.time()
        self._connected       = msg.connected

    def _check(self):
        if self._triggered:
            return

        elapsed = time.time() - self._last_state_time
        lost = elapsed > self._timeout or not self._connected

        if lost:
            self.get_logger().error(
                f'MAVROS bağlantısı kesildi! ({elapsed:.1f}s sessizlik) RTL tetikleniyor...'
            )
            self._trigger_rtl()

    def _trigger_rtl(self):
        self._triggered = True

        # mission_node'u bilgilendir
        msg = Bool()
        msg.data = True
        self._triggered_pub.publish(msg)

        # RTL modu dene
        if self._mode_client.service_is_ready():
            req = SetMode.Request()
            req.custom_mode = 'RTL'
            self._mode_client.call_async(req)
            self.get_logger().info('RTL modu isteniyor (SetMode)...')

        # MAVLink komut ile de gönder (yedek)
        if self._cmd_client.service_is_ready():
            req = CommandLong.Request()
            req.command    = _MAV_CMD_RTL
            req.confirmation = 0
            self._cmd_client.call_async(req)
            self.get_logger().info('RTL komutu gönderildi (CommandLong).')


def main(args=None):
    rclpy.init(args=args)
    node = FailsafeNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
