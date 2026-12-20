# morse_transceiver

![test](https://github.com/kuroiwarikuto/morse_transceiver/actions/workflows/test.yml/badge.svg)

英数字テキストとモールス符号を双方向で変換し、変換した符号に対応するON/OFF信号をリアルタイムに配信するROS 2パッケージです。

## 機能

- 英数字と一部記号（`.`、`,`、`?`、`!`、`-`、`/`、`@`）のテキストを国際モールス符号へ変換して配信します。
- 国際モールス符号を受け取り、対応する英数字テキストへ復号して配信します。
- テキストを変換した際、符号の長短（短点1単位、長点3単位、文字間3単位、語間7単位）に従って `Bool` 型のON/OFF信号を一定間隔で配信します。
- 1単位の送信時間（`unit_sec`）はROS 2パラメータで変更できます。0以下の値など不正なパラメータが指定された場合は自動的に `0.1` 秒へフォールバックします。
- 未対応文字や存在しないモールス符号が入力された場合もノードが停止せず安全に処理します（復号時の未知符号は `?` に変換）。

## ノードとトピック

### ノード

- `morse_node`: テキストとモールス符号の双方向変換およびリアルタイムON/OFF信号の配信を行うノード

### トピック

| 区分 | トピック名 | メッセージ型 | 内容 |
| :--- | :--- | :--- | :--- |
| Subscribe | `/morse_text_in` | `std_msgs/msg/String` | 符号化する入力テキスト |
| Publish | `/morse_code_out` | `std_msgs/msg/String` | 変換後のモールス符号（語区切りは `/`） |
| Subscribe | `/morse_code_in` | `std_msgs/msg/String` | 復号する入力モールス符号（語区切りは `/`） |
| Publish | `/morse_text_out` | `std_msgs/msg/String` | 復号後の英数字テキスト |
| Publish | `/morse_signal` | `std_msgs/msg/Bool` | モールス符号に対応したリアルタイムON/OFF信号 |

### パラメータ

| パラメータ名 | 型 | デフォルト値 | 内容 |
| :--- | :--- | :--- | :--- |
| `unit_sec` | `double` | `0.1` | 信号の1単位時間（秒） |

## 使い方

### 1. ノードの起動

launchファイルで起動する場合は、端末1で以下を実行します。

```
$ ros2 launch morse_transceiver morse.launch.py
```

送信速度を変更して起動する場合は、以下のように `unit_sec` を指定します。

```
$ ros2 launch morse_transceiver morse.launch.py unit_sec:=0.2
```

`ros2 run` で直接起動する場合は、以下を実行します。

```
$ ros2 run morse_transceiver morse_node
```

### 2. テキストからモールス符号へ変換する

別の端末（端末2）で出力トピックを監視します。

```
$ ros2 topic echo /morse_code_out
```

さらに別の端末（端末3）からテキストを送信します。

```
$ ros2 topic pub --once /morse_text_in std_msgs/msg/String "{data: 'SOS'}"
```

端末2に以下のように変換結果が表示されます。

```
data: '... --- ...'
---
```

同時に `/morse_signal` を監視しておくと、符号に応じた `true` と `false` が順次配信されます。

```
$ ros2 topic echo /morse_signal
data: true
---
data: false
---
```

### 3. モールス符号からテキストへ復号する

端末2で復号結果の出力トピックを監視します。

```
$ ros2 topic echo /morse_text_out
```

端末3からモールス符号を送信します。

```
$ ros2 topic pub --once /morse_code_in std_msgs/msg/String "{data: '... --- ... / .... ..'}"
```

端末2に以下のように復号結果が表示されます。

```
data: 'SOS HI'
---
```

## 必要なソフトウェアと動作確認環境

- OS: Ubuntu 24.04
- ROS 2: Jazzy
- 追加の外部Pythonライブラリは不要です（Python標準ライブラリおよびROS 2標準パッケージ `rclpy`、`std_msgs` のみを使用）

## テスト

以下のコマンドで自動テストを実行できます。

```
$ ./test/test.bash
```

## 著作権・ライセンス

- このソフトウェアパッケージは、BSD-3-Clause（3条項BSDライセンス）の下、再頒布および使用が許可されます。
- Copyright (c) 2026 Rikuto Kuroiwa
