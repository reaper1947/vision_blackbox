import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, Imu
from std_msgs.msg import Bool
from cv_bridge import CvBridge
import cv2
import time
import os
import math
import datetime

class RecorderNode(Node):
    def __init__(self):
        super().__init__('recorder_node')
        
        # Parameters
        self.declare_parameter('impact_threshold', 2.0)
        self.declare_parameter('fps', 30)
        self.declare_parameter('save_directory', '/home/ter/gemini_lab/blackbox_recordings')
        
        self.threshold = self.get_parameter('impact_threshold').get_parameter_value().double_value
        self.fps = self.get_parameter('fps').get_parameter_value().integer_value
        self.save_dir = self.get_parameter('save_directory').get_parameter_value().string_value
        
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
            
        self.bridge = CvBridge()
        self.is_accident_marked = False
        self.video_writer = None
        self.current_filename = ""
        self.last_magnitude = 1.0
        
        # Start recording immediately
        self.start_new_trip()
        
        # Subscriptions
        self.image_sub = self.create_subscription(Image, 'camera/image_raw_0', self.image_callback, 10)
        self.imu_sub = self.create_subscription(Imu, 'imu/data_raw', self.imu_callback, 10)
        self.control_sub = self.create_subscription(Bool, 'blackbox/stop_button', self.stop_button_callback, 10)
        
        self.get_logger().info('Blackbox Trip Recorder Started. Recording...')

    def start_new_trip(self):
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        self.current_filename = os.path.join(self.save_dir, f'trip_{timestamp}.mp4')
        # We'll initialize the writer on the first frame to get the correct dimensions
        self.video_writer = None
        self.is_accident_marked = False
        self.get_logger().info(f'New trip started: {self.current_filename}')

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        
        # Initialize VideoWriter if not already done
        if self.video_writer is None:
            height, width, _ = frame.shape
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(self.current_filename, fourcc, float(self.fps), (width, height))

        # Add Real-time Telemetry Overlay
        overlay_frame = frame.copy()
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        cv2.putText(overlay_frame, f"TIME: {ts} | G: {self.last_magnitude:.2f}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if self.is_accident_marked:
            cv2.putText(overlay_frame, "EVENT RECORDED", (10, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        self.video_writer.write(overlay_frame)

    def imu_callback(self, msg):
        ax = msg.linear_acceleration.x / 9.81
        ay = msg.linear_acceleration.y / 9.81
        az = msg.linear_acceleration.z / 9.81
        self.last_magnitude = math.sqrt(ax**2 + ay**2 + az**2)
        
        if self.last_magnitude > self.threshold and not self.is_accident_marked:
            self.get_logger().warn(f'IMPACT DETECTED! Mark for preservation: {self.last_magnitude:.2f}G')
            self.is_accident_marked = True

    def stop_button_callback(self, msg):
        if msg.data: # If true, stop and cleanup
            self.get_logger().info('Stop signal received.')
            if self.video_writer:
                self.video_writer.release()
                self.video_writer = None
            
            if not self.is_accident_marked:
                self.get_logger().info(f'No accident detected. Deleting trip file to save memory: {self.current_filename}')
                if os.path.exists(self.current_filename):
                    os.remove(self.current_filename)
            else:
                self.get_logger().info(f'Accident was marked. Preserving file: {self.current_filename}')
            
            # Start a new trip or wait? Let's wait for now.
            self.get_logger().info('System standby.')

    def __del__(self):
        if hasattr(self, 'video_writer') and self.video_writer:
            self.video_writer.release()

def main(args=None):
    rclpy.init(args=args)
    node = RecorderNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
