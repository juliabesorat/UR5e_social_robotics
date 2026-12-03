"""Local face/voice demo with the gesture runner and optional Orbbec driver."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    def include(package, filename, arguments, condition=None):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution(
                [FindPackageShare(package), 'launch', filename])),
            launch_arguments=arguments.items(), condition=condition)

    cfg = LaunchConfiguration
    audio = {'HRI_SPEAKER_DEVICE': cfg('speaker_device'), 'HRI_SPEECH_VOICE': cfg('speech_voice')}
    return LaunchDescription([
        DeclareLaunchArgument('authorised_user'),
        DeclareLaunchArgument('gesture_file', description='Absolute path to gesture YAML'),
        DeclareLaunchArgument('use_fake_hardware', default_value='true'),
        DeclareLaunchArgument('execute', default_value='false'),
        DeclareLaunchArgument('activation_word', default_value='robot'),
        DeclareLaunchArgument('robot_ip', default_value='192.168.0.20'),
        DeclareLaunchArgument('start_camera', default_value='true'),
        DeclareLaunchArgument('image_topic', default_value='/camera/color/image_raw'),
        DeclareLaunchArgument('camera_index', default_value='0'),
        DeclareLaunchArgument('microphone_index', default_value='-1'),
        DeclareLaunchArgument('speaker_device', default_value='default'),
        DeclareLaunchArgument('speech_voice', default_value='en-us+f3'),
        DeclareLaunchArgument('publish_table_tf', default_value='true'),
        include('orbbec_camera', 'gemini2.launch.py', {}, IfCondition(cfg('start_camera'))),
        include('ur_robot_driver', 'ur_control.launch.py', {
            'ur_type': 'ur5e', 'robot_ip': cfg('robot_ip'),
            'use_fake_hardware': cfg('use_fake_hardware'), 'launch_rviz': 'false'}),
        include('ur_moveit_config', 'ur_moveit.launch.py', {'ur_type': 'ur5e', 'launch_rviz': 'true'}),
        Node(package='tf2_ros', executable='static_transform_publisher', name='gesture_table_tf',
             condition=IfCondition(cfg('publish_table_tf')),
             arguments=['0', '0', '0', '0', '0', '1', '0', 'base_link', 'table']),
        Node(package='social_robot_hri', executable='voice_node', output='screen', additional_env=audio,
             parameters=[{'microphone_index': ParameterValue(cfg('microphone_index'), value_type=int), 'speech_feedback': True}]),
        Node(package='social_robot_hri', executable='voice_interpreter_node', output='screen',
             parameters=[{'activation_word': ParameterValue(cfg('activation_word'), value_type=str),
                          'output_topic': '/social_behavior/request', 'speech_feedback': True}]),
        Node(package='social_robot_hri', executable='face_verification_node', output='screen', additional_env=audio,
             parameters=[{'authorised_user': ParameterValue(cfg('authorised_user'), value_type=str),
                          'camera_index': ParameterValue(cfg('camera_index'), value_type=int),
                          'image_topic': ParameterValue(cfg('image_topic'), value_type=str)}]),
        Node(package='social_robot_behaviors', executable='gesture_manager_node', output='screen',
             parameters=[{'gesture_file': ParameterValue(cfg('gesture_file'), value_type=str),
                          'execute': ParameterValue(cfg('execute'), value_type=bool)}]),
    ])
