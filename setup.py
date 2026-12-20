# SPDX-FileCopyrightText: 2026 Rikuto Kuroiwa
# SPDX-License-Identifier: BSD-3-Clause

from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'morse_transceiver'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Rikuto Kuroiwa',
    maintainer_email='kuro.rikuto@gmail.com',
    description='Bidirectional Morse code translator and real-time signal publisher for ROS 2',
    license='BSD-3-Clause',
    entry_points={
        'console_scripts': [
            'morse_node = morse_transceiver.morse_node:main',
        ],
    },
)
