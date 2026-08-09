import os

from ament_index_python.packages import get_package_share_directory, PackageNotFoundError

from launch import LaunchDescription
from launch_ros.actions import Node

import xacro

package_description = "titr2_description"

def _find_description_share():
    """Return a usable <pkg>/share path.

    Prefer the package root next to this launch file. This works for both source and installed layouts.
    If that does not contain the expected files, fall back to the installed share path from ament index.
    """
    required_xacro_files = [
        os.path.join("xacro", "robot.xacro"),
        os.path.join("xacro", "const.xacro"),
        os.path.join("xacro", "materials.xacro"),
        os.path.join("xacro", "leg.xacro"),
    ]

    # 1) try the package root adjacent to this launch file
    package_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    local_ok = True
    for rf in required_xacro_files:
        if not os.path.exists(os.path.join(package_root, rf)):
            local_ok = False
            break
    if local_ok:
        return package_root

    # 2) try installed share (but ensure required files exist there)
    try:
        installed = get_package_share_directory(package_description)
        installed_ok = True
        for rf in required_xacro_files:
            if not os.path.exists(os.path.join(installed, rf)):
                installed_ok = False
                break
        if installed_ok:
            return installed
    except PackageNotFoundError:
        pass

    raise FileNotFoundError(
        f"Cannot locate description package '{package_description}'. "
        f"Checked local path: {package_root} and installed share from ament index."
    )


def process_xacro():
    pkg_path = _find_description_share()
    xacro_file = os.path.join(pkg_path, 'xacro', 'robot.xacro')
    xacro_dir = os.path.dirname(os.path.abspath(xacro_file))
    robot_description_config = xacro.process_file(
        xacro_file,
        mappings={
            'XACRO_DIR': xacro_dir,
        },
    )
    return robot_description_config.toxml()
def generate_launch_description():

    pkg_path = _find_description_share()
    rviz_config_file = os.path.join(pkg_path, "config", "visualize_urdf.rviz")
    robot_description = process_xacro()

    return LaunchDescription([
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz_titr2',
            output='screen',
            arguments=["-d", rviz_config_file]
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[
                {
                    'publish_frequency': 100.0,
                    'use_tf_static': True,
                    'robot_description': robot_description
                }
            ],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher',
            output='screen',
        )
    ])
