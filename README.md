# Mi Mouse gestures for Karabiner-Elements

English | [简体中文](README.zh-CN.md)

Turn the middle button of a Xiaomi ("Mi") mouse into a three-way gesture button, and keep two extra
buttons useful. Everything is plain `karabiner.json` complex modifications — no helper app, no daemon.

![Button map](docs/mouse-buttons.en.svg)

| Gesture on **button3** (middle click) | Output | When it fires |
| --- | --- | --- |
| Single click (released within 250 ms) | middle click | at 250 ms after the press |
| Quick double click (2nd press within 250 ms of the 1st press) | `return_or_enter` | the moment the 2nd press goes down |
| Hold ≥ 500 ms | `right_command` (start voice input) | at 500 ms, while still held |
| Press 250–500 ms and release | middle click | on release |

Other buttons:

| Button | Output |
| --- | --- |
| button4 | `left_shift` + `left_command` + `5` (macOS screenshot toolbar) |
| button5 | `mission_control` |

Where the buttons sit on the actual device:

![Annotated photo of the mouse](docs/img/mouse-buttons-photo.en.png)

## Install

**1. One-click import**:

```
karabiner://karabiner/assets/complex_modifications/import?url=https://raw.githubusercontent.com/wangtao911/karabiner-mi-mouse/main/complex_modifications/mi-mouse.json
```

**2. Manual import** — copy `complex_modifications/mi-mouse.json` into
`~/.config/karabiner/assets/complex_modifications/`, then in Karabiner-Elements go to
*Complex Modifications → Add rule* and enable "Mi mouse (0x2717:0x5091)".

**3. Copy the rule** — paste `rules[0]` from `complex_modifications/mi-mouse.json` into the `rules`
array of your own `karabiner.json` and restart Karabiner-Elements.

The rules match `vendor_id 0x2717 / product_id 0x5091` on two identifiers: `20625` (USB receiver) and
`20626` (Bluetooth DMMS2). **Both devices must be enabled on the Devices tab** (`ignore = false`),
otherwise nothing fires.

## Tuning

All three numbers live in the `button3` manipulator's `parameters`:

| Parameter | Value | Meaning |
| --- | --- | --- |
| `basic.to_delayed_action_delay_milliseconds` | 250 | double-click window; also the single-click latency |
| `basic.to_if_alone_timeout_milliseconds` | 500 | `to_if_alone` only fires when the press was shorter than this |
| `basic.to_if_held_down_threshold_milliseconds` | 500 | how long "hold" is |

Keep the two 500s **equal**. If `to_if_alone_timeout` is smaller than the held-down threshold, a release
between the two values produces nothing at all (the dead zone). Raise the 250 if your double clicks are
slow; that also makes single clicks laggier.

## Using it with another mouse

The rule is hardware-agnostic; only three things are tied to this machine: the device match, the button
numbers, and the thresholds.

- **Simplest path: delete the `device_if` condition.** The rule is scoped to a device by the `device_if`
  entry in `conditions`; drop the whole `conditions` array and the manipulator applies to every pointing
  device, following whatever mouse you plug in. The catch is that a second mouse would get remapped the
  same way.
- **To target one device**: replace `vendor_id` / `product_id` in the `identifiers` of `device_if`. The
  Devices tab of Karabiner-EventViewer lists them; the same mouse over a USB receiver and over Bluetooth
  usually reports different ids, which is why there are two entries here (`20625` and `20626`) — add one
  per connection type you use.
- **Moving the gesture button**: change every `pointing_button button3` to the number you want. Pressing a
  button in EventViewer tells you whether it is `button4`, `button5` or higher; a tilting wheel is usually
  `button6` / `button7`. Change all three places together — `from`, the middle click emitted by
  `to_delayed_action`, and the one emitted by `to_if_alone` — or the rule will press the new button and
  emit the old one.
- **A mouse without a middle button** (Magic Mouse, a trackpad): switch `from` to a `key_code`, e.g. a
  modifier or `fn`. The state machine is unchanged; click / double click / hold simply apply to a key.
- **Re-tune the thresholds** to the new feel: a high-DPI mouse may want 180–200 ms instead of 250; a slower
  hand wants 300. Raise the 500 ms hold if it triggers by accident. Keep **both 500s equal**, otherwise the
  gap between them swallows clicks, and the single-click latency always equals the double-click window.
- **Rename while you are there**: `description` and `description_notes` mention this Mi mouse. Update them
  for the new device or you will not recognise the rule in Complex Modifications in six months.
- If the new mouse's side buttons ship as Back / Forward, pressing them will no longer navigate once they
  are remapped — expected, not a bug.

## How it works

Karabiner-Elements has no "on release after N ms" hook and no way to know, on the first press, whether a
second one is coming. The rule therefore combines three mechanisms with four behaviours and three
variables (`mi_b3_window`, `mi_b3_up`, `mi_b3_dbl`):

- `to` (on press) always opens the window and resets the flags. When `mi_b3_window` is already 1 — i.e.
  this is the second press inside the window — it additionally emits `return_or_enter`. Its conditions
  are resolved against the environment *before* the press, so one list can both read and write a flag.
- `to_delayed_action` (250 ms) emits the middle click only if the first click was already released
  (`mi_b3_up == 1`) and the window is still open, then closes the window.
- `to_if_alone` (on release) records that the first click is gone; it emits the middle click itself only
  when the window has already closed — that is the 250–500 ms "slow click" case.
- `to_if_held_down` (500 ms) emits `right_command` unless the press was consumed as the second half of a
  double click.

Why the single click has to wait 250 ms: the click is emitted by the delayed action, because emitting it
at release would fire a middle click *and then* an `enter` on every double click. The double click and
the hold are both immediate.

## Known limitations

- **A click while other keys/buttons are down may be lost.** `to_if_alone` requires Karabiner's
  "is alone" state; if you press another key during the click window, the middle click does not fire.
- **Single clicks are 250 ms late** by construction. Nothing fires before the double-click window closes.
- **No 8-way gestures.** Karabiner 17 does ship `mouse_motion_and_wheel_to_key`, but its conditions must
  arm and disarm while the button is held, and Karabiner's only release hook (`to_if_alone`) is
  duration-gated — a stuck flag there would swallow all pointer movement. Not worth the risk here.
- **Thresholds near the boundaries** (250 ms, 500 ms) can land in a neighbouring tier; that is inherent to
  time-based looks, tune the numbers to taste.

## Verifying

```bash
# replay gestures against the shipped JSON (no Karabiner needed)
python3 tests/simulate_gestures.py
python3 tests/simulate_gestures.py --timeline 0:down,80:up,200:down,260:up   # -> ['enter']

# official schema check
"/Applications/Karabiner-Elements.app/Contents/Helpers/karabiner_cli" --lint-complex-modifications complex_modifications/mi-mouse.json

# live variable state
"/Applications/Karabiner-Elements.app/Contents/Helpers/karabiner_cli" --list-system-variables
```

For output-level checking use Karabiner-EventViewer (it shows the emitted `return_or_enter`, `right_command`
and `pointing_button button3` events).

The figures are generated: `tools/make_diagram.py` (schematics) and `tools/make_photo_figure.py`
(annotated photo, needs Pillow).

## Tested on

- Karabiner-Elements 17.0.0, macOS 26.4
- Xiaomi Mi mouse over both the USB receiver and Bluetooth

## License

MIT — see [LICENSE](LICENSE).
