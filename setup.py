from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'ida_mavros_bridge_core'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'),
         glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='IEEE Ege Mavi İnci Yazılım Ekibi',
    maintainer_email='ieeegesb@gmail.com',
    description='Core MAVROS bridge: cmd_vel relay and connection failsafe (RTL).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'cmd_vel_relay = ida_mavros_bridge_core.cmd_vel_relay:main',
            'failsafe_node = ida_mavros_bridge_core.failsafe_node:main',
        ],
    },
)
