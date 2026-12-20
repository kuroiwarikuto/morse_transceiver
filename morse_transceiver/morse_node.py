# SPDX-FileCopyrightText: 2026 Rikuto Kuroiwa
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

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


class MorseTransceiverNode(Node):

    def __init__(self):
        super().__init__('morse_node')
        self.code_pub = self.create_publisher(String, 'morse_code_out', 10)
        self.text_pub = self.create_publisher(String, 'morse_text_out', 10)
        self.text_sub = self.create_subscription(
            String, 'morse_text_in', self.text_callback, 10
        )
        self.code_sub = self.create_subscription(
            String, 'morse_code_in', self.code_callback, 10
        )

    def text_callback(self, msg: String):
        encoded = encode_morse(msg.data)
        out = String()
        out.data = encoded
        self.code_pub.publish(out)
        self.get_logger().info(f'Encoded: "{msg.data}" -> "{encoded}"')

    def code_callback(self, msg: String):
        decoded = decode_morse(msg.data)
        out = String()
        out.data = decoded
        self.text_pub.publish(out)
        self.get_logger().info(f'Decoded: "{msg.data}" -> "{decoded}"')


def main(args=None):
    rclpy.init(args=args)
    node = MorseTransceiverNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
