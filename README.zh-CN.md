# 小米鼠标手势（Karabiner-Elements）

[English](README.md) | [简体中文](README.zh-CN.md)

把小米鼠标的中键变成一个三档手势键，并让另外两个按键继续有用。全部是纯 `karabiner.json`
复杂改键——不需要辅助 App，也没有常驻进程。

![按键映射](docs/mouse-buttons.zh.svg)

| **中键（button3）** 上的手势 | 输出 | 触发时机 |
| --- | --- | --- |
| 单击（250 毫秒内松开） | 鼠标中键 | 按下后 250 毫秒 |
| 快速双击（第二次按下距第一次按下 < 250 毫秒） | `return_or_enter` | 第二次按下的一瞬间 |
| 长按 ≥ 500 毫秒 | `right_command`（唤起语音输入） | 500 毫秒时，仍按着 |
| 按下 250–500 毫秒后松开 | 鼠标中键 | 松开时 |

其他按键：

| 按键 | 输出 |
| --- | --- |
| button4 | `left_shift` + `left_command` + `5`（macOS 截图工具条） |
| button5 | `mission_control` |

按键在实物上的位置：

![实物标注](docs/img/mouse-buttons-photo.zh.png)

## 安装

**1. 一键导入**：

```
karabiner://karabiner/assets/complex_modifications/import?url=https://raw.githubusercontent.com/wangtao911/karabiner-mi-mouse/main/complex_modifications/mi-mouse.json
```

**2. 手动导入** —— 把 `complex_modifications/mi-mouse.json` 复制到
`~/.config/karabiner/assets/complex_modifications/`，然后在 Karabiner-Elements 里打开
*Complex Modifications → Add rule*，启用 “Mi mouse (0x2717:0x5091)”。

**3. 直接复制规则** —— 把 `complex_modifications/mi-mouse.json` 里的 `rules[0]` 粘到你自己的
`karabiner.json` 的 `rules` 数组里，然后重启 Karabiner-Elements。

规则匹配 `vendor_id 0x2717 / product_id 0x5091` 下的两个 identifier：`20625`（USB 接收器）和
`20626`（蓝牙 DMMS2）。**两个设备都要在 Devices 页启用**（`ignore = false`），否则什么都不会触发。

## 调参

三个数字都在 `button3` 那条 manipulator 的 `parameters` 里：

| 参数 | 值 | 含义 |
| --- | --- | --- |
| `basic.to_delayed_action_delay_milliseconds` | 250 | 双击窗口，同时也是单击的延迟 |
| `basic.to_if_alone_timeout_milliseconds` | 500 | 只有短于这个时长才走 `to_if_alone` |
| `basic.to_if_held_down_threshold_milliseconds` | 500 | “长按”从多久开始算 |

两个 500 **要相等**。如果 `to_if_alone_timeout` 比长按阈值小，松开时间落在这两个值之间就什么都不发（死区）。
双击打不快就把 250 调大，代价是单击也更慢。

## 原理

Karabiner-Elements 既没有“按住 N 毫秒后松开”的钩子，也无法在第一次按下时知道后面还有没有第二下。
所以这条规则用三个机制加三个变量（`mi_b3_window`、`mi_b3_up`、`mi_b3_dbl`）拼出四种行为：

- `to`（按下时）总是开窗口、清标记。若按下的瞬间 `mi_b3_window` 已经是 1——也就是这是窗口里的第二次按下——
  就额外发出 `return_or_enter`。它的条件是拿**按下之前**的状态解析的，所以同一个列表可以先读后写。
- `to_delayed_action`（250 毫秒）只在第一次单击已松手（`mi_b3_up == 1`）且窗口仍开着时发鼠标中键，然后关窗口。
- `to_if_alone`（松开时）记录第一次单击已经结束；只有当窗口已经关掉时它才自己发中键——也就是 250–500 毫秒的“慢单击”。
- `to_if_held_down`（500 毫秒）发 `right_command`，除非这次按下已经被当作双击的后半段消耗掉。

为什么单击必须等 250 毫秒：中键是由延迟动作发出的。如果在松开时就发，双击会变成“先中键、再回车”。
双击和长按这两个动作都是即时的。

## 已知限制

- **按住其他键或鼠标键时单击可能丢失。** `to_if_alone` 依赖 Karabiner 的 “is alone” 状态；单击窗口内按了别的键，
  中键就不会发。
- **单击天生慢 250 毫秒**，这是结构决定的，双击窗口关闭前不会有任何输出。
- **没有八向手势。** Karabiner 17 确实带了 `mouse_motion_and_wheel_to_key`，但它的条件必须在按住期间布防、
  松开时撤防，而 Karabiner 唯一的松开钩子（`to_if_alone`）带时长门槛——那个标记一旦卡住，所有指针位移都会被吞掉。
  性价比太低，这里不做。
- **贴着边界的时间**（250 毫秒、500 毫秒）可能落进相邻档位；按时间判定的通病，数字自己调。

## 验证

```bash
# 用仓库里的 JSON 回放手势（不需要 Karabiner 在跑）
python3 tests/simulate_gestures.py
python3 tests/simulate_gestures.py --timeline 0:down,80:up,200:down,260:up   # -> ['enter']

# 官方 schema 校验
"/Applications/Karabiner-Elements.app/Contents/Helpers/karabiner_cli" --lint-complex-modifications complex_modifications/mi-mouse.json

# 查看变量实时状态
"/Applications/Karabiner-Elements.app/Contents/Helpers/karabiner_cli" --list-system-variables
```

要检查实际输出，用 Karabiner-EventViewer，它能看到 `return_or_enter`、`right_command` 和
`pointing_button button3` 这些事件。

图示由 `tools/make_diagram.py`（矢量示意）和 `tools/make_photo_figure.py`（实物标注，需要 Pillow）生成，改了文案重跑即可。

## 测试环境

- Karabiner-Elements 17.0.0，macOS 26.4
- 小米鼠标，USB 接收器与蓝牙两种连接都测过

## 许可

MIT —— 见 [LICENSE](LICENSE)。
