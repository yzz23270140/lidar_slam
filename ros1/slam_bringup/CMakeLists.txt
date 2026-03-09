cmake_minimum_required(VERSION 3.0.2)
project(slam_bringup)
find_package(catkin REQUIRED)
catkin_package()
install(DIRECTORY config launch rviz scripts
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION})
