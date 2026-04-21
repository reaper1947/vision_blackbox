from setuptools import find_packages, setup

package_name = 'vision_blackbox'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/blackbox.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ter',
    maintainer_email='taweeporn1947@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'camera_node = vision_blackbox.camera_node:main',
            'imu_node = vision_blackbox.imu_node:main',
            'recorder_node = vision_blackbox.recorder_node:main',
            'button_node = vision_blackbox.button_node:main',
        ],
    },
)
