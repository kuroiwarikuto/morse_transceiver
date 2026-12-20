# SPDX-FileCopyrightText: 2026 Rikuto Kuroiwa
# SPDX-License-Identifier: BSD-3-Clause

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    unit_sec_arg = DeclareLaunchArgument(
        'unit_sec',
        default_value='0.1',
        description='Duration of one Morse code time unit in seconds',
    )

    morse_node = Node(
        package='morse_transceiver',
        executable='morse_node',
        name='morse_node',
        output='screen',
        parameters=[{
            'unit_sec': ParameterValue(
                LaunchConfiguration('unit_sec'), value_type=float
            )
        }],
    )

    return LaunchDescription([
        unit_sec_arg,
        morse_node,
    ])
