import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():

    # 1. 雷达节点
    lidar_node = Node(
        package='cspc_lidar',
        executable='cspc_lidar',
        name='cspc_lidar',
        output='screen'
    )
    
    # 参数顺序: x y z yaw pitch roll frame_id child_frame_id
    # 假设雷达在中心前方0.05米，高0.1米，你需要根据实际尺子量的修改
    # 注意：这里的 'laser_frame' 必须和 cspc_lidar 发布的 frame_id 一致
    lidar_tf_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_to_laser',
        arguments=['0.0', '0.0', '0.45', '0.0', '0.0', '0.0', 'base_footprint', 'laser_link']
    )
    
    
    # 3. 激光里程计
    rf2o_node = Node(
        package='rf2o_laser_odometry',
        executable='rf2o_laser_odometry_node',
        name='rf2o_laser_odometry',
        output='screen',
        parameters=[{
            'laser_scan_topic': '/scan',
            'odom_topic': '/odom_rf2o',
            'publish_tf': True,
            'base_frame_id': 'base_footprint', 
            'odom_frame_id': 'odom', 
            'init_pose_from_topic': '',
            'freq': 10.0
        }]
    )
    
    # 4. SLAM Toolbox (改为 Async 模式，增加 QoS 配置)
    slam_params = {
        "use_sim_time": False,
        "base_frame": "base_footprint",
        "odom_frame": "odom",
        "map_frame": "map",
        "scan_topic": "/scan",
        "mode": "mapping", 
        "scan_queue_size": 10,
        "subscribe_scan_qos_profile": "sensor_data", 
        "transform_timeout": 0.5,    
        "tf_buffer_duration": 30.0,
        "map_update_interval": 0.5,  # 加快更新频率到 0.5秒

        # ================== 关键新增 ==================
        # 强制 SLAM 即使在微小移动时也更新地图
        "minimum_travel_distance": 0.0, 
        "minimum_travel_heading": 0.0,
        
        # 增加搜索窗口，防止快速移动时跟丢
        "link_match_minimum_response_fine": 0.1,  
        "link_scan_maximum_distance": 1.5,
        "do_loop_closing": True,
        "loop_match_minimum_chain_size": 3,
        
        # 针对廉价雷达的优化
        "enable_interactive_mode": True, # 开启交互模式
        "resolution": 0.05,
        "max_laser_range": 10.0, # 你的雷达最大是10米
        # =============================================
    }

    # 注意：这里改成了 async_slam_toolbox_node
    slam_cmd = Node(
        package="slam_toolbox",
        executable="async_slam_toolbox_node",
        name="slam_toolbox",
        output="screen",
        parameters=[slam_params]
    )

    ld = LaunchDescription()
    ld.add_action(lidar_node)
    ld.add_action(lidar_tf_node)
    ld.add_action(rf2o_node)
    ld.add_action(slam_cmd)
    
    return ld