import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class CameraNode(Node):
    def __init__(self):
        super().__init__('camera_node')
        
        # Parameters
        self.declare_parameter('video_device', 0)
        self.declare_parameter('frame_rate', 30)
        self.declare_parameter('image_width', 640)
        self.declare_parameter('image_height', 480)
        
        device = self.get_parameter('video_device').get_parameter_value().integer_value
        fps = self.get_parameter('frame_rate').get_parameter_value().integer_value
        width = self.get_parameter('image_width').get_parameter_value().integer_value
        height = self.get_parameter('image_height').get_parameter_value().integer_value
        
        self.publisher_ = self.create_publisher(Image, f'camera/image_raw_{device}', 10)
        self.timer = self.create_timer(1.0 / fps, self.timer_callback)
        
        self.cap = cv2.VideoCapture(device)
        if not self.cap.isOpened():
            self.get_logger().warn(f'Could not open video device {device}. Switching to SYNTHETIC mode.')
            self.sim_mode = True
        else:
            self.sim_mode = False
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        self.bridge = CvBridge()
        self.get_logger().info(f'Camera node started for device {device} at {fps} fps')

    def timer_callback(self):
        if self.sim_mode:
            # Generate a synthetic frame (test pattern)
            import numpy as np
            import datetime
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "SIMULATED CAMERA FEED", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 2)
            cv2.putText(frame, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f"), (50, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            ret = True
        else:
            ret, frame = self.cap.read()

        if ret:
            msg = self.bridge.cv2_to_imgmsg(frame, "bgr8")
            self.publisher_.publish(msg)
        else:
            self.get_logger().warn('Failed to capture frame')

    def __del__(self):
        if hasattr(self, 'cap'):
            self.cap.release()

def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
