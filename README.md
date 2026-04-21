# 🚀 Robotic Vision Blackbox (ROS2)

A smart, "Deep Tech" dashcam and accident reconstruction system built for the **Raspberry Pi 4** using **ROS2 Humble**. 

Unlike standard dashcams, this system uses robotics principles to synchronize multi-sensor data, provide real-time telemetry overlays, and intelligently manage storage to prevent SD card wear.

---

## 🛠 Features
- **Auto-Trip Recording:** Starts recording as soon as the RPi powers up with your car.
- **Smart Memory Management:** Automatically deletes "normal" trip files upon arrival to save space, unless an accident is detected.
- **Impact Detection:** Real-time G-force monitoring via **MPU6050 IMU**.
- **Robotic Telemetry Overlay:** Burns timestamp and live G-force data directly into the video frames using OpenCV.
- **Physical Interface:** Dedicated "Stop & Cleanup" button via **GPIO 17**.
- **Simulation Mode:** Fully functional synthetic camera and IMU for testing on a PC without hardware.

---

## 📂 Project Architecture
The system consists of four main ROS2 nodes:
1. **`camera_node`**: Handles CSI/USB camera capture with a synthetic fallback.
2. **`imu_node`**: Interfaces with the MPU6050 via I2C (100Hz).
3. **`recorder_node`**: The brain. Manages the video stream, telemetry overlay, and file persistence logic.
4. **`button_node`**: Monitors the physical GPIO pin for the "Trip End" signal.

---

## 🔧 Hardware Requirements
- **Raspberry Pi 4 Model B**
- **Camera:** Raspberry Pi Camera Module (CSI) or any USB Webcam.
- **IMU:** MPU6050 (connected via I2C).
- **Button:** Momentary push-button connected to **GPIO 17** and **GND**.
- **Storage:** High-Endurance MicroSD or USB SSD (recommended).

---

## 🚀 Getting Started

### 1. Installation
```bash
# Clone into your ROS2 workspace
cd ~/ros2_ws/src
git clone https://github.com/reaper1947/vision_blackbox.git

# Install dependencies
pip3 install opencv-python RPi.GPIO

# Build
cd ~/ros2_ws
colcon build --packages-select vision_blackbox
source install/setup.bash
```

### 2. Launching the system
```bash
ros2 launch vision_blackbox blackbox.launch.py
```

### 3. Testing (Simulation Mode)
If you are on a PC, the nodes will automatically switch to simulation:
- **Trigger Impact:**
  `ros2 topic pub --once /imu/data_raw sensor_msgs/msg/Imu "{linear_acceleration: {x: 0.0, y: 0.0, z: 49.05}}"`
- **Stop & Cleanup:**
  Type `s` in the terminal or:
  `ros2 topic pub --once /blackbox/stop_button std_msgs/msg/Bool "{data: true}"`

---

## 🛣 Roadmap
- [ ] **H.264 Hardware Encoding:** Optimize CPU usage on RPi4.
- [ ] **Object Detection:** Real-time "Forward Collision Warning" using MobileNet-SSD.
- [ ] **GPS Integration:** Overlay live coordinates and speed.
- [ ] **Auto-Sync:** Automatic upload of accident clips to a home server via Wi-Fi.

---

## 👨‍💻 Author
**Peter (Taweeporn Maneesin)**
*Robotics Software & Mechatronics Engineer*
[GitHub: @reaper1947](https://github.com/reaper1947)
