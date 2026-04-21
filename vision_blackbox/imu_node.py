import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import math
import random

class IMUNode(Node):
    def __init__(self):
        super().__init__('imu_node')
        self.publisher_ = self.create_publisher(Imu, 'imu/data_raw', 10)
        self.timer = self.create_timer(0.01, self.timer_callback) # 100Hz
        
        self.declare_parameter('use_simulation', True)
        self.sim = self.get_parameter('use_simulation').get_parameter_value().bool_value
        
        if not self.sim:
            try:
                import smbus
                self.bus = smbus.SMBus(1)
                self.address = 0x68
                self.bus.write_byte_data(self.address, 0x6B, 0) # Wake up
                self.get_logger().info('MPU6050 initialized successfully')
            except Exception as e:
                self.get_logger().error(f'Failed to initialize MPU6050: {e}. Falling back to simulation.')
                self.sim = True
        
        if self.sim:
            self.get_logger().info('Running IMU in simulation mode')

    def read_raw_data(self, addr):
        high = self.bus.read_byte_data(self.address, addr)
        low = self.bus.read_byte_data(self.address, addr+1)
        val = ((high << 8) | low)
        if val > 32768: val = val - 65536
        return val

    def timer_callback(self):
        msg = Imu()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "imu_link"

        if self.sim:
            # Add some noise and gravity
            msg.linear_acceleration.x = (random.random() - 0.5) * 0.1
            msg.linear_acceleration.y = (random.random() - 0.5) * 0.1
            msg.linear_acceleration.z = 9.81 + (random.random() - 0.5) * 0.1
        else:
            acc_x = self.read_raw_data(0x3B) / 16384.0 * 9.81
            acc_y = self.read_raw_data(0x3D) / 16384.0 * 9.81
            acc_z = self.read_raw_data(0x3F) / 16384.0 * 9.81
            msg.linear_acceleration.x = acc_x
            msg.linear_acceleration.y = acc_y
            msg.linear_acceleration.z = acc_z

        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = IMUNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
