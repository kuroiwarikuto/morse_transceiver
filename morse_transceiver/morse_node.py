# SPDX-FileCopyrightText: 2026 Rikuto Kuroiwa
# SPDX-License-Identifier: BSD-3-Clause

from collections import deque
import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String

MORSE_TABLE = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
    'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
    'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
    'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
    'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--',
    'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    '.': '.-.-.-', ',': '--..--', '?': '..--..', '!': '-.-.--',
    '-': '-....-', '/': '-..-.', '@': '.--.-.',
}

REVERSE_MORSE_TABLE = {code: ch for ch, code in MORSE_TABLE.items()}


def encode_morse(text: str) -> str:
    words = text.strip().upper().split()
    encoded_words = []
    for word in words:
        symbols = [MORSE_TABLE[ch] for ch in word if ch in MORSE_TABLE]
        if symbols:
            encoded_words.append(' '.join(symbols))
    return ' / '.join(encoded_words)


def decode_morse(code: str) -> str:
    words = code.strip().split('/')
    decoded_words = []
    for word in words:
        symbols = word.strip().split()
        chars = [REVERSE_MORSE_TABLE.get(sym, '?') for sym in symbols]
        if chars:
            decoded_words.append(''.join(chars))
    return ' '.join(decoded_words)


def morse_to_pulses(morse_code: str) -> list[bool]:
    pulses: list[bool] = []
    words = [w.strip() for w in morse_code.strip().split('/') if w.strip()]
    for w_idx, word in enumerate(words):
        letters = word.split()
        for l_idx, letter in enumerate(letters):
            elements = [ch for ch in letter if ch in ('.', '-')]
            for e_idx, elem in enumerate(elements):
                pulses.extend([True] if elem == '.' else [True, True, True])
                if e_idx < len(elements) - 1:
                    pulses.append(False)
            if l_idx < len(letters) - 1:
                pulses.extend([False] * 3)
        if w_idx < len(words) - 1:
            pulses.extend([False] * 7)
    if pulses:
        pulses.append(False)
    return pulses


class MorseTransceiverNode(Node):

    def __init__(self):
        super().__init__('morse_node')
        self.declare_parameter('unit_sec', 0.1)
        try:
            unit_sec = float(self.get_parameter('unit_sec').value)
        except (TypeError, ValueError):
            unit_sec = 0.1

        if not math.isfinite(unit_sec) or unit_sec <= 0.0:
            self.get_logger().warning(
                f'Invalid unit_sec ({unit_sec}); falling back to 0.1'
            )
            unit_sec = 0.1

        self.code_pub = self.create_publisher(String, 'morse_code_out', 10)
        self.text_pub = self.create_publisher(String, 'morse_text_out', 10)
        self.signal_pub = self.create_publisher(Bool, 'morse_signal', 10)

        self.text_sub = self.create_subscription(
            String, 'morse_text_in', self.text_callback, 10
        )
        self.code_sub = self.create_subscription(
            String, 'morse_code_in', self.code_callback, 10
        )

        self.signal_queue: deque[bool] = deque(maxlen=10000)
        self.timer = self.create_timer(unit_sec, self.timer_callback)

    def text_callback(self, msg: String):
        encoded = encode_morse(msg.data)
        out = String()
        out.data = encoded
        self.code_pub.publish(out)
        if encoded:
            self.signal_queue.extend(morse_to_pulses(encoded))
        self.get_logger().info(f'Encoded: "{msg.data}" -> "{encoded}"')

    def code_callback(self, msg: String):
        decoded = decode_morse(msg.data)
        out = String()
        out.data = decoded
        self.text_pub.publish(out)
        self.get_logger().info(f'Decoded: "{msg.data}" -> "{decoded}"')

    def timer_callback(self):
        if self.signal_queue:
            out = Bool()
            out.data = self.signal_queue.popleft()
            self.signal_pub.publish(out)


def main(args=None):
    rclpy.init(args=args)
    node = MorseTransceiverNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
