# ida_mavros_bridge_core — MAVROS köprüsü (çekirdek) / core MAVROS bridge

**🇹🇷 [Türkçe](#türkçe) · 🇬🇧 [English](#english)**

---

## Türkçe

### Genel Bakış
Simülasyon ve gerçek araç tarafından paylaşılan çekirdek MAVROS köprü düğümleri.
- **`cmd_vel_relay`** — Nav2/governor `/cmd_vel` çıkışını MAVROS hız setpoint'ine
  iletir; GUIDED mod ve ARM yönetimi yapar.
- **`failsafe_node`** — MAVROS sessizliğinde (bağlantı kaybı) RTL tetikler.

> Araca özgü guidance governor, MAVLink komut köprüsü ve GPIO e-stop ayrı
> repolardadır: `ida_guidance_governor`, `ida_mavlink_bridge`, `ida_estop_gpio`.
> Simülasyon itki köprüsü: `ida_sim_thrust_bridge`.

### Kurulum
> Önkoşullar: ROS 2 Humble + MAVROS, `colcon`, `rosdep`, Python.

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone <REPO_URL> ida_mavros_bridge_core
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select ida_mavros_bridge_core
source install/setup.bash
```

### Kullanım
```bash
ros2 run ida_mavros_bridge_core cmd_vel_relay --ros-args --params-file \
  src/ida_mavros_bridge_core/config/bridge_core_params.yaml
ros2 run ida_mavros_bridge_core failsafe_node
```

### Bağımlılıklar
ROS 2: `rclpy`, `geometry_msgs`, `mavros_msgs`. Pip bağımlılığı yoktur (MAVROS
apt ile gelir).

### Lisans
**MIT.** `mavros_msgs` ile yalnızca ROS 2 topic/servis üzerinden konuşulur
(bağlanma/linking yoktur) → bulaşıcı lisans söz konusu değildir.

**Kullanım koşulları:** Özgürce kullanın/değiştirin/dağıtın; lisans bildirimini
koruyun. Geliştirme yaparsanız bize **PR açmanız bizi mutlu eder** (zorunlu değil).

### Özel veri
Yoktur.

---

## English

### Overview
Core MAVROS bridge nodes shared by simulation and the real vehicle.
- **`cmd_vel_relay`** — relays Nav2/governor `/cmd_vel` to a MAVROS velocity
  setpoint; manages GUIDED mode and ARM.
- **`failsafe_node`** — triggers RTL on MAVROS silence (connection loss).

> Vehicle-specific guidance governor, MAVLink command bridge and GPIO e-stop live
> in separate repos: `ida_guidance_governor`, `ida_mavlink_bridge`,
> `ida_estop_gpio`. Simulation thrust bridge: `ida_sim_thrust_bridge`.

### Installation
> Prerequisites: ROS 2 Humble + MAVROS, `colcon`, `rosdep`, Python.

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone <REPO_URL> ida_mavros_bridge_core
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select ida_mavros_bridge_core
source install/setup.bash
```

### Usage
```bash
ros2 run ida_mavros_bridge_core cmd_vel_relay --ros-args --params-file \
  src/ida_mavros_bridge_core/config/bridge_core_params.yaml
ros2 run ida_mavros_bridge_core failsafe_node
```

### Dependencies
ROS 2: `rclpy`, `geometry_msgs`, `mavros_msgs`. No pip dependencies (MAVROS via
apt).

### License
**MIT.** `mavros_msgs` is used only over ROS 2 topics/services (no linking) →
no contagious license applies.

**Terms:** free to use/modify/distribute; preserve the license notice. If you
improve it, **a PR back to us would make us happy** (not required).

### Private data
None.

---

<div align="center">

💙 **Bu Repo IEEE Ege Mavi İnci İnsansız Deniz Aracı Takımı Yazılım Ekibi Tarafından Oluşturulmuştur, Yazılım Ekibimize Sevgilerle**

[@NightKnight-nx2](https://github.com/NightKnight-nx2) · [@yalinoner](https://github.com/yalinoner) · [@nilayyldz](https://github.com/nilayyldz)

</div>
