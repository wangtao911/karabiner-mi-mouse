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

## 换成别的鼠标

规则本身和硬件无关，跟这台机器绑定的只有三处：设备匹配、按键编号、阈值。

- **最省事的办法：删掉 `device_if` 条件。** 这条规则靠 `conditions` 里的 `device_if` 限定设备——把整个
  `conditions` 数组删掉，规则就对所有指向设备生效，跟着任何一只鼠标走。代价是你若同时接了第二只鼠标，
  它也会被一起改掉。
- **只想对某一只生效**：把 `device_if` 里 `identifiers` 的 `vendor_id` / `product_id` 换成目标鼠标的。Karabiner-EventViewer
  的 Devices 页能看到每台设备的 vendor id 和 product id；同一只鼠标走 USB 接收器和蓝牙时编号常常不同，
  所以这里放了一条 `20625`、一条 `20626`——你的鼠标有两种连接方式，就照着再加一条。
- **换手势键**：把所有 `pointing_button button3` 换成你要用的编号。按下按键时 EventViewer 会直接告诉你它是
  `button4`、`button5` 还是更靠后的编号；滚轮的左右倾一般是 `button6` / `button7`。注意 `from`、
  `to_delayed_action`（发出的中键）和 `to_if_alone`（慢单击时发出的中键）这三处要一起换，漏一处就变成
  「按新键、吐出旧键」。
- **没有中键的鼠标**（Magic Mouse、触控板之类）：把 `from` 换成 `key_code`，比如某个修饰键或 `fn`。整套状态机
  不变，只是「单击 / 双击 / 长按」作用在键盘事件上。
- **阈值按手感重调**：DPI 高的鼠标 250 毫秒可能偏长，可以降到 180–200；手慢就加到 300。长按 500 觉得容易误触
  就 600。**两个 500 必须相等**，否则两者之间会出现什么都不发的死区；而单击延迟永远等于双击窗口那个数。
- **改完顺手改 `description`**：现在写的是这台小米鼠标，换了设备后 `description` 和 `description_notes`
  一起改，否则过几个月自己在 Complex Modifications 列表里会认不出来。
- 如果新鼠标的侧键出厂就是「后退 / 前进」，改成别的功能后浏览器里不再后退——这是预期行为，不是故障。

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
