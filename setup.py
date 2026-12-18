import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'tb3_autonav_capstone'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Sameer Naeem',
    maintainer_email='sameernaeem24@gmail.com',
    description='Autonomous Nav2 waypoint patrol in Gazebo',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'waypoint_patrol = tb3_autonav_capstone.waypoint_patrol:main',
            'nav2_keepalive = tb3_autonav_capstone.nav2_keepalive:main',
        ],
    },
)
