#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rikuto Kuroiwa
# SPDX-License-Identifier: BSD-3-Clause

set -e

dir=~
[ "$1" != "" ] && dir="$1"

source /opt/ros/jazzy/setup.bash
cd "$dir/ros2_ws"
colcon build --packages-select morse_transceiver
source "$dir/ros2_ws/install/setup.bash"

NODE_PID=""
cleanup() {
    if [ -n "$NODE_PID" ] && kill -0 "$NODE_PID" 2>/dev/null; then
        kill -INT "$NODE_PID" 2>/dev/null || true
        sleep 1
        kill -9 "$NODE_PID" 2>/dev/null || true
        wait "$NODE_PID" 2>/dev/null || true
    fi
}
trap cleanup EXIT

echo "=== Test 1: Launch node and verify encode/decode/signal ==="
ros2 launch morse_transceiver morse.launch.py unit_sec:=0.02 &
NODE_PID=$!

python3 - << 'PYEOF'
import sys
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String

rclpy.init()
node = Node('morse_tester')

codes = []
texts = []
signals = []

text_pub = node.create_publisher(String, 'morse_text_in', 10)
code_pub = node.create_publisher(String, 'morse_code_in', 10)
node.create_subscription(String, 'morse_code_out', lambda m: codes.append(m.data), 10)
node.create_subscription(String, 'morse_text_out', lambda m: texts.append(m.data), 10)
node.create_subscription(Bool, 'morse_signal', lambda m: signals.append(m.data), 10)


def wait_ready(timeout=10.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
        if (
            node.count_subscribers('morse_text_in') > 0
            and node.count_subscribers('morse_code_in') > 0
            and node.count_publishers('morse_code_out') > 0
            and node.count_publishers('morse_text_out') > 0
            and node.count_publishers('morse_signal') > 0
        ):
            time.sleep(0.5)
            return True
    return False


def wait_len(buf, expected_len, timeout=5.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.05)
        if len(buf) >= expected_len:
            return True
    return False


try:
    assert wait_ready(), 'Timed out waiting for morse_node'

    encode_cases = [
        ('SOS', '... --- ...'),
        ('hello 2026', '.... . .-.. .-.. --- / ..--- ----- ..--- -....'),
        ('テスト SOS', '... --- ...'),
        ('', ''),
    ]
    for idx, (inp, exp) in enumerate(encode_cases, start=1):
        msg = String()
        msg.data = inp
        text_pub.publish(msg)
        assert wait_len(codes, idx), f'No encode output for "{inp}"'
        assert codes[-1] == exp, f'Encode mismatch for "{inp}": got "{codes[-1]}", expected "{exp}"'

    decode_cases = [
        ('... --- ... / .... ..', 'SOS HI'),
        ('....... .', '?E'),
    ]
    for idx, (inp, exp) in enumerate(decode_cases, start=1):
        msg = String()
        msg.data = inp
        code_pub.publish(msg)
        assert wait_len(texts, idx), f'No decode output for "{inp}"'
        assert texts[-1] == exp, f'Decode mismatch for "{inp}": got "{texts[-1]}", expected "{exp}"'

    deadline = time.time() + 5.0
    while time.time() < deadline and not (True in signals and False in signals):
        rclpy.spin_once(node, timeout_sec=0.05)
    assert True in signals and False in signals, f'Unexpected signal output: {signals}'

    print('All launch communication tests passed!')
finally:
    node.destroy_node()
    rclpy.shutdown()
PYEOF

cleanup
NODE_PID=""

echo "=== Test 2: Run node with invalid unit_sec parameter ==="
ros2 run morse_transceiver morse_node --ros-args -p unit_sec:=-1.0 &
NODE_PID=$!

python3 - << 'PYEOF'
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

rclpy.init()
node = Node('morse_param_tester')
codes = []
text_pub = node.create_publisher(String, 'morse_text_in', 10)
node.create_subscription(String, 'morse_code_out', lambda m: codes.append(m.data), 10)

try:
    deadline = time.time() + 10.0
    while time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
        if node.count_subscribers('morse_text_in') > 0 and node.count_publishers('morse_code_out') > 0:
            time.sleep(0.5)
            break
    else:
        raise AssertionError('Timed out waiting for morse_node with invalid unit_sec')

    msg = String()
    msg.data = 'A'
    text_pub.publish(msg)

    deadline = time.time() + 5.0
    while time.time() < deadline and not codes:
        rclpy.spin_once(node, timeout_sec=0.05)
    assert codes == ['.-'], f'Unexpected output: {codes}'
    print('Invalid parameter fallback test passed!')
finally:
    node.destroy_node()
    rclpy.shutdown()
PYEOF

echo "OK"
