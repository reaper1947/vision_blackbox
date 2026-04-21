from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='vision_blackbox',
            executable='camera_node',
            name='front_camera',
            parameters=[{'video_device': 0}]
        ),
        Node(
            package='vision_blackbox',
            executable='imu_node',
            name='imu_node',
            parameters=[{'use_simulation': True}]
        ),
        Node(
            package='vision_blackbox',
            executable='recorder_node',
            name='recorder_node',
            parameters=[{'impact_threshold': 2.0}]
        ),
        Node(
            package='vision_blackbox',
            executable='button_node',
            name='button_node',
            parameters=[{'gpio_pin': 17}]
        )
    ])
