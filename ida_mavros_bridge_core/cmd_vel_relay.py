#!/usr/bin/env python3
# =============================================================================
# cmd_vel_relay.py — Nav2 /cmd_vel → MAVROS Köprüsü
# =============================================================================
# Nav2'nin yayınladığı geometry_msgs/Twist mesajlarını MAVROS'un
# /mavros/setpoint_velocity/cmd_vel_unstamped topic'ine iletir.
# Bağlantı kurulduğunda aracı ARM eder ve GUIDED moduna geçirir.
# =============================================================================

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

from geometry_msgs.msg import Twist, TwistStamped
from mavros_msgs.msg import State as MavState
from mavros_msgs.srv import CommandBool, SetMode
from ida_msgs.msg import MissionState


_ARM_RETRY_INTERVAL   = 2.0   # saniye
_MODE_RETRY_INTERVAL  = 2.0   # saniye

# Yalnızca bu görev durumlarında otonom sürüşü DEVRALIRIZ (GUIDED+ARM dayat +
# setpoint ilet). Diğer durumlarda (INIT/IDLE/HOLD/RETURNING/SAFE_MODE...) modu
# operatöre/mission_node'a bırakırız → MissionPlanner/YKİ komutları ezilmez.
_TAKEOVER_STATES = ('P1_TRANSIT', 'P2_NAVIGATE', 'P3_SCAN', 'P3_KAMIKAZE')


class CmdVelRelay(Node):
    def __init__(self):
        super().__init__('cmd_vel_relay')

        self.declare_parameter('guided_mode', 'GUIDED')
        # Akış: Nav2 controller_server VEYA mission_node → /cmd_vel_nav →
        # guidance_governor (fiziksel şekillendirme: ölü bant, doygunluk, dönüş
        # yarıçapı, slew) → /cmd_vel → BURASI → MAVROS GUIDED setpoint.
        # guidance_governor devre dışıysa doğrudan /cmd_vel_nav'e alınabilir.
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self._guided_mode = self.get_parameter('guided_mode').value
        self._cmd_vel_topic = self.get_parameter('cmd_vel_topic').value

        self._armed  = False
        self._mode   = ''
        self._last_arm_attempt  = 0.0
        self._last_mode_attempt = 0.0
        self._mission_active = False       # /mission/state devralma kapısı

        sensor_qos = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=5,
        )

        # Mavros durum aboneliği
        self.create_subscription(
            MavState, '/mavros/state',
            self._state_callback, sensor_qos)

        # Görev durumu — yalnızca aktif görevde otonom sürüşü devralırız.
        self.create_subscription(
            MissionState, '/mission/state',
            self._mission_state_callback, 10)

        # Nav2 hız komutu aboneliği (default /cmd_vel_nav — controller_server'in
        # navigation_launch.py içinde remap edilmiş çıkışı)
        self.create_subscription(
            Twist, self._cmd_vel_topic,
            self._cmd_vel_callback, 10)
        self.get_logger().info(f'Subscribing to: {self._cmd_vel_topic}')

        # MAVROS hız yayıncısı — TwistStamped + frame_id=base_link.
        # unstamped versiyonu MAVROS tarafından world frame (NED) sayılır;
        # Nav2 cmd_vel body frame (linear.x=forward, angular.z=yaw_rate)
        # yayınladığı için sap olur. Stamped + base_link ile MAVROS body
        # frame velocity olarak yorumlar ve ArduRover doğru yönde sürer.
        self._mav_pub = self.create_publisher(
            TwistStamped, '/mavros/setpoint_velocity/cmd_vel', 10)

        # MAVROS servis istemcileri
        self._arm_client  = self.create_client(CommandBool, '/mavros/cmd/arming')
        self._mode_client = self.create_client(SetMode, '/mavros/set_mode')

        # Periyodik ARM + mod kontrol
        self.create_timer(1.0, self._ensure_armed_and_guided)

        self.get_logger().info('cmd_vel_relay başlatıldı.')

    # ─────────────────────────────────────────────────────────────────────────

    def _state_callback(self, msg: MavState):
        self._armed = msg.armed
        self._mode  = msg.mode

    def _mission_state_callback(self, msg: MissionState):
        active = msg.state in _TAKEOVER_STATES
        if active != self._mission_active:
            self.get_logger().info(
                f'Görev durumu={msg.state} → devralma {"AÇIK" if active else "KAPALI"}.')
        self._mission_active = active

    def _cmd_vel_callback(self, msg: Twist):
        """Nav2 hız komutunu TwistStamped olarak base_link frame'inde ilet."""
        # Sadece aktif görevde ve GUIDED+armed iken setpoint gönder.
        if self._mission_active and self._armed and self._mode == self._guided_mode:
            stamped = TwistStamped()
            stamped.header.stamp = self.get_clock().now().to_msg()
            stamped.header.frame_id = 'base_link'  # body frame
            stamped.twist = msg
            self._mav_pub.publish(stamped)

    def _ensure_armed_and_guided(self):
        import time
        now = time.time()

        # Görev aktif DEĞİLKEN modu/arm'ı ZORLAMA — operatör (MissionPlanner/YKİ)
        # AUTO/RTL/HOLD/MANUAL komutlarını verebilsin, mission_node RTL/HOLD
        # sürebilsin. Aksi halde her ~1 s'de GUIDED'e geri çekip komutları ezerdik.
        if not self._mission_active:
            return

        # Mod ayarla
        if self._mode != self._guided_mode:
            if now - self._last_mode_attempt >= _MODE_RETRY_INTERVAL:
                self._last_mode_attempt = now
                if self._mode_client.service_is_ready():
                    req = SetMode.Request()
                    req.custom_mode = self._guided_mode
                    self._mode_client.call_async(req)
                    self.get_logger().info(
                        f'{self._guided_mode} modu isteniyor...')

        # ARM et
        elif not self._armed:
            if now - self._last_arm_attempt >= _ARM_RETRY_INTERVAL:
                self._last_arm_attempt = now
                if self._arm_client.service_is_ready():
                    req = CommandBool.Request()
                    req.value = True
                    self._arm_client.call_async(req)
                    self.get_logger().info('ARM komutu gönderildi...')


def main(args=None):
    rclpy.init(args=args)
    node = CmdVelRelay()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
