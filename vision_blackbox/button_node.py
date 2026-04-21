import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
import time

class ButtonNode(Node):
    def __init__(self):
        super().__init__('button_node')
        self.publisher_ = self.create_publisher(Bool, 'blackbox/stop_button', 10)
        
        self.declare_parameter('gpio_pin', 17)
        self.pin = self.get_parameter('gpio_pin').get_parameter_value().integer_value
        
        self.use_gpio = False
        try:
            import RPi.GPIO as GPIO
            self.GPIO = GPIO
            self.GPIO.setmode(self.GPIO.BCM)
            self.GPIO.setup(self.pin, self.GPIO.IN, pull_up_down=self.GPIO.PUD_UP)
            self.use_gpio = True
            self.get_logger().info(f'Physical button initialized on GPIO {self.pin} (Pull-up)')
            # Timer to poll the button
            self.create_timer(0.1, self.button_poll_callback)
        except (ImportError, RuntimeError):
            self.get_logger().warn('RPi.GPIO not found or not running on a Pi. Physical button disabled.')
            self.get_logger().info('Keyboard Simulation: Press "s" then Enter in this terminal to trigger STOP.')
            self.create_timer(0.1, self.keyboard_poll_callback)

    def button_poll_callback(self):
        # Button is pressed when pin is LOW (0) because of Pull-up
        if self.GPIO.input(self.pin) == self.GPIO.LOW:
            self.get_logger().info('Physical Button Pressed!')
            self.trigger_stop()
            # Debounce: wait for release
            while self.GPIO.input(self.pin) == self.GPIO.LOW:
                time.sleep(0.1)

    def keyboard_poll_callback(self):
        # This is a very basic non-blocking check for testing on PC
        import sys
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            line = sys.stdin.readline()
            if 's' in line.lower():
                self.get_logger().info('Keyboard "S" Triggered!')
                self.trigger_stop()

    def trigger_stop(self):
        msg = Bool()
        msg.data = True
        self.publisher_.publish(msg)
        self.get_logger().info('Stop signal published to /blackbox/stop_button')

    def __del__(self):
        if self.use_gpio:
            self.GPIO.cleanup()

def main(args=None):
    rclpy.init(args=args)
    node = ButtonNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
