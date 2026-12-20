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


def encode_morse(text: str) -> str:
    words = text.strip().upper().split()
    encoded_words = []
    for word in words:
        symbols = [MORSE_TABLE[ch] for ch in word if ch in MORSE_TABLE]
        if symbols:
            encoded_words.append(' '.join(symbols))
    return ' / '.join(encoded_words)


class MorseTransceiverNode(Node):

    def __init__(self):
        super().__init__('morse_node')
        self.code_pub = self.create_publisher(String, 'morse_code_out', 10)
        self.text_sub = self.create_subscription(
            String, 'morse_text_in', self.text_callback, 10
        )

    def text_callback(self, msg: String):
        encoded = encode_morse(msg.data)
        out = String()
        out.data = encoded
        self.code_pub.publish(out)
        self.get_logger().info(f'Encoded: "{msg.data}" -> "{encoded}"')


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
