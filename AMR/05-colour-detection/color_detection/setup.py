from setuptools import find_packages, setup

package_name = 'color_detection'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='KL Mithunvel',
    maintainer_email='klm@smtw.in',
    description='BeetleBot colour control: green forward, red stop, blue backward (AMR lab, experiment 5)',
    license='MIT',
    entry_points={
        'console_scripts': [
            'color_control = color_detection.color_control:main',
        ],
    },
)
