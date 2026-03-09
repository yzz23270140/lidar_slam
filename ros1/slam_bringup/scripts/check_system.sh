#!/bin/bash
# ============================================================
# 系统检查脚本 - 在启动SLAM之前运行确认一切就绪
# 用法: rosrun slam_bringup check_system.sh
# ============================================================

echo "=========================================="
echo "  SLAM系统启动前检查"
echo "  $(date)"
echo "=========================================="

PASS=0
FAIL=0

check() {
    if [ $2 -eq 0 ]; then
        echo "  ✅ $1"
        ((PASS++))
    else
        echo "  ❌ $1"
        ((FAIL++))
    fi
}

# 1. ROS环境
echo ""
echo "===== 1. ROS环境 ====="
[ "$ROS_DISTRO" = "noetic" ]
check "ROS Noetic" $?

# 2. 必要的包
echo ""
echo "===== 2. 必要的ROS包 ====="

rospack find rf2o_laser_odometry &>/dev/null
check "rf2o_laser_odometry" $?

rospack find gmapping &>/dev/null
check "gmapping" $?

rospack find slam_toolbox &>/dev/null
check "slam_toolbox" $?

rospack find map_server &>/dev/null
check "map_server" $?

rospack find slam_bringup &>/dev/null
check "slam_bringup (你的配置包)" $?

# 3. roscore
echo ""
echo "===== 3. roscore ====="
rostopic list &>/dev/null
check "roscore运行中" $?

# 4. 雷达数据
echo ""
echo "===== 4. 雷达数据 ====="
SCAN_EXISTS=$(timeout 3 rostopic list 2>/dev/null | grep "^/scan$" | wc -l)
[ "$SCAN_EXISTS" -gt 0 ]
check "/scan话题存在" $?

if [ "$SCAN_EXISTS" -gt 0 ]; then
    SCAN_HZ=$(timeout 5 rostopic hz /scan 2>&1 | grep "average rate" | head -1 | grep -oP '[\d.]+' | head -1)
    if [ -n "$SCAN_HZ" ]; then
        check "/scan有数据 (${SCAN_HZ} Hz)" 0
        
        # 检查frame_id
        FRAME_ID=$(timeout 3 rostopic echo /scan/header/frame_id -n 1 2>/dev/null)
        echo "  📌 scan frame_id = $FRAME_ID"
        echo "     (launch文件中的laser_frame必须与此一致!)"
    else
        check "/scan有数据" 1
    fi
fi

# 5. 总结
echo ""
echo "=========================================="
echo "  检查结果: ✅ $PASS 通过, ❌ $FAIL 失败"
echo "=========================================="

if [ $FAIL -gt 0 ]; then
    echo ""
    echo "  请解决失败项后再启动SLAM"
    echo ""
    echo "  常见解决方案:"
    echo "    - roscore未运行 → 先执行 roscore"
    echo "    - /scan无数据 → 先启动雷达驱动"
    echo "    - 包找不到 → catkin_make && source devel/setup.bash"
fi
