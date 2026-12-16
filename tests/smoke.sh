#!/bin/bash
set -eo pipefail
source install/setup.bash
export GZ_PARTITION=express_check_$$
p=$(ros2 pkg prefix santa_express)
export GZ_SIM_RESOURCE_PATH="$p/share/santa_express/models"
export GZ_SIM_SYSTEM_PLUGIN_PATH="$p/lib"
export SANTA_GIFT="$GZ_SIM_RESOURCE_PATH/gifts/gift"
setsid gz sim -r -s "$p/share/santa_express/worlds/winter.sdf" > ~/express-verify.log 2>&1 &
pid=$!
export ROS_DOMAIN_ID=87 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
setsid ros2 run ros_gz_bridge parameter_bridge '/santa/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist' &
bridge=$!
trap 'kill -TERM -- "-$pid" "-$bridge" || true' EXIT
sleep 3
ros2 topic pub /santa/cmd_vel geometry_msgs/msg/Twist '{linear: {z: 8.0}, angular: {z: 0.4}}' -r 15 -t 80 > ~/express-cmd.log
sleep 2
gz model -m Santa -p | tee /tmp/santa-pose-$$
grep -Eq "(29[.]9|30[.]0)" /tmp/santa-pose-$$
for i in {1..6}; do
 gz topic -t /santa/gift -m gz.msgs.Boolean -p 'data:true'
 sleep 2.6
 names=$(gz model --list | grep Present)
 echo "$names"
 test "$(echo "$names" | wc -l)" -eq "$i"
done
tail -4 ~/express-verify.log