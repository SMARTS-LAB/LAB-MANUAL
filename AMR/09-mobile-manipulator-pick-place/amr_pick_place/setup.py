from setuptools import find_packages, setup

package_name = 'amr_pick_place'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/models', ['models/pick_box.sdf']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='KL Mithunvel',
    maintainer_email='klm@smtw.in',
    description='TurtleBot3 + OpenMANIPULATOR pick-and-place in Gazebo (AMR lab, experiment 9)',
    license='MIT',
    entry_points={
        'console_scripts': [
            'pick_and_place = amr_pick_place.pick_and_place:main',
        ],
    },
)
