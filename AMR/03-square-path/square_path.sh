#!/usr/bin/env bash
# Experiment 3: drive BeetleBot round a square, open loop, on /cmd_vel_nav.
# Run on the robot (SSH) or on a PC with the same ROS_DOMAIN_ID, after bring-up and arming.
#   ./square_path.sh                 # 4 sides of about 0.9 m
#   TURN_MSGS=12 ./square_path.sh    # shorter corner if it over-turns on your floor
# Corner angle = TURN x TURN_MSGS / RATE  rad  (90 deg = 1.57 rad -> 16 messages at 1.0 rad/s in theory).
set -euo pipefail

TOPIC="${TOPIC:-/cmd_vel_nav}"
RATE=10                          # Hz
SPEED="${SPEED:-0.3}"            # m/s forward
SIDE_MSGS="${SIDE_MSGS:-30}"     # 30 messages at 10 Hz = 3 s = 0.9 m at 0.3 m/s
TURN="${TURN:-1.0}"              # rad/s, positive = left
TURN_MSGS="${TURN_MSGS:-16}"
PAUSE_MSGS=10                    # 1 s stop between moves

command -v ros2 >/dev/null || { echo "ros2 not found: source /opt/ros/<distro>/setup.bash first" >&2; exit 1; }

twist() {  # linear angular count
  ros2 topic pub -r "$RATE" -t "$3" "$TOPIC" geometry_msgs/msg/Twist \
    "{linear: {x: $1, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: $2}}" >/dev/null
}
stop() { twist 0.0 0.0 "$1"; }
trap 'echo "interrupted: stopping"; stop 20; exit 130' INT TERM

for side in 1 2 3 4; do
  echo "side $side: forward"
  twist "$SPEED" 0.0 "$SIDE_MSGS"
  stop "$PAUSE_MSGS"
  if [ "$side" -lt 4 ]; then
    echo "corner $side: turn"
    twist 0.0 "$TURN" "$TURN_MSGS"
    stop "$PAUSE_MSGS"
  fi
done
stop 15
echo "square done"
