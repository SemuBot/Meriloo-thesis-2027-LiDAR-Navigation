import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    nav = get_package_share_directory('semubot_navigation')
    sllidar = get_package_share_directory('sllidar_ros2')
    slam = get_package_share_directory('slam_toolbox')

    return LaunchDescription([
        # The wheelbase stack runs from semubot-wheelbase.service

        # odom -> base_link transform from /odom
        Node(package='odom_to_tf_ros2', executable='odom_to_tf',
             parameters=[{'odom_topic': '/odom'}], output='screen'),

        # Temporary base_link -> laser: update x, z and yaw to the measured mounting
        Node(package='tf2_ros', executable='static_transform_publisher',
             arguments=['--x', '-0.2', '--y', '0', '--z', '0.3',
                        '--frame-id', 'base_link', '--child-frame-id', 'laser']),

        # Lidar
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(sllidar, 'launch', 'sllidar_a3_launch.py')),
            launch_arguments={'serial_baudrate': '256000',
                              'frame_id': 'laser'}.items()),

        # Laser scan filter chain
        Node(package='laser_filters', executable='scan_to_scan_filter_chain',
             parameters=[os.path.join(nav, 'config', 'scan_filter.yaml')],
                output='screen'),

        # SLAM
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(slam, 'launch', 'online_async_launch.py')),
            launch_arguments={'slam_params_file':
                              os.path.join(nav, 'config', 'slam_params.yaml')}.items()),
    ])