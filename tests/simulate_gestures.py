#!/usr/bin/env python3
"""Replay button gestures against the rule in complex_modifications/mi-mouse.json.

Karabiner-Elements ships no test runner for complex modifications, so this
script re-implements the only engine semantics the rule depends on and asserts
that each gesture produces the output documented in the README.

Modelled semantics (Karabiner-Elements 17):

* ``to`` is resolved once, on key_down, against the environment captured
  *before* the event -- a manipulator can therefore read a variable and write
  it in the same list.
* ``to_delayed_action`` is armed on key_down, cancelled by the next key_down of
  the same button, and fires ``to_if_invoked`` at the configured delay.
* ``to_if_alone`` fires at key_up when the press was shorter than
  ``basic.to_if_alone_timeout_milliseconds``.
* ``to_if_held_down`` fires at ``basic.to_if_held_down_threshold_milliseconds``
  while the button is still held.

Usage:
    python3 tests/simulate_gestures.py
    python3 tests/simulate_gestures.py --timeline 0:down,80:up,200:down,260:up
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
RULE_FILE = HERE.parent / "complex_modifications" / "mi-mouse.json"
BUTTON = "button3"

# expected output labels, in emission order
LABELS = {
    ("pointing_button", "button3"): "middle_click",
    ("key_code", "return_or_enter"): "enter",
    ("key_code", "right_command"): "right_command",
}


def load_manipulator(path: pathlib.Path = RULE_FILE) -> dict:
    data = json.loads(path.read_text())
    for rule in data["rules"]:
        for man in rule["manipulators"]:
            if man["from"].get("pointing_button") == BUTTON:
                return man
    raise SystemExit(f"no {BUTTON} manipulator in {path}")


def condition_ok(cond: dict, env: dict) -> bool:
    kind = cond["type"]
    value = env.get(cond["name"], 0)
    if kind == "variable_if":
        return value == cond["value"]
    if kind == "variable_unless":
        return value != cond["value"]
    raise SystemExit(f"unsupported condition type: {kind}")


def emit(events: list, env: dict, out: list) -> None:
    """Resolve a to_* list against a snapshot of env, then post the matches."""
    snapshot = dict(env)
    for event in events:
        if not all(condition_ok(c, snapshot) for c in event.get("conditions", [])):
            continue
        if "set_variable" in event:
            env[event["set_variable"]["name"]] = event["set_variable"]["value"]
        elif ("pointing_button", event.get("pointing_button")) in LABELS:
            out.append(LABELS[("pointing_button", event["pointing_button"])])
        elif ("key_code", event.get("key_code")) in LABELS:
            out.append(LABELS[("key_code", event["key_code"])])
        else:
            raise SystemExit(f"unhandled output event: {event}")


def simulate(man: dict, timeline: list) -> list:
    params = man.get("parameters", {})
    alone = params["basic.to_if_alone_timeout_milliseconds"]
    held = params["basic.to_if_held_down_threshold_milliseconds"]
    delay = params["basic.to_delayed_action_delay_milliseconds"]

    env: dict = {}
    out: list = []
    pending = None       # deadline of to_delayed_action
    held_deadline = None  # deadline of to_if_held_down
    pressed_at = None

    for stamp, kind in sorted(timeline, key=lambda e: (e[0], 0 if e[1] == "down" else 1)):
        for deadline, which in sorted((d, n) for d, n in ((held_deadline, "held"), (pending, "delay")) if d is not None):
            if deadline < stamp:
                if which == "held":
                    emit(man["to_if_held_down"], env, out)
                    held_deadline = None
                else:
                    emit(man["to_delayed_action"]["to_if_invoked"], env, out)
                    pending = None

        if kind == "down":
            pending = None        # next key_down cancels the pending delayed action
            held_deadline = None  # ... and the held-down timer
            emit(man["to"], env, out)
            pressed_at = stamp
            pending = stamp + delay
            held_deadline = stamp + held
        else:
            if held_deadline is not None and held_deadline <= stamp:
                pass  # already fired / superseded
            elif pressed_at is not None and (stamp - pressed_at) < alone:
                emit(man["to_if_alone"], env, out)
            pressed_at = None
            held_deadline = None

    for deadline, which in sorted((d, n) for d, n in ((held_deadline, "held"), (pending, "delay")) if d is not None):
        if which == "held":
            emit(man["to_if_held_down"], env, out)
        else:
            emit(man["to_delayed_action"]["to_if_invoked"], env, out)
    return out


CASES = [
    ("single click, released at 80 ms", [(0, "down"), (80, "up")], ["middle_click"]),
    ("slow click, released at 300 ms", [(0, "down"), (300, "up")], ["middle_click"]),
    ("click released at 495 ms", [(0, "down"), (495, "up")], ["middle_click"]),
    ("double click, 120 ms gap", [(0, "down"), (80, "up"), (200, "down"), (260, "up")], ["enter"]),
    ("double click, second held 700 ms", [(0, "down"), (80, "up"), (200, "down"), (900, "up")], ["enter"]),
    ("hold 700 ms", [(0, "down"), (700, "up")], ["right_command"]),
    ("two clicks 240 ms apart", [(0, "down"), (80, "up"), (320, "down"), (400, "up")], ["middle_click", "middle_click"]),
    ("triple click", [(0, "down"), (80, "up"), (200, "down"), (260, "up"), (300, "down"), (360, "up")], ["enter", "middle_click"]),
]


def parse_timeline(text: str) -> list:
    out = []
    for chunk in text.split(","):
        stamp, kind = chunk.split(":")
        out.append((int(stamp), kind.strip()))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeline", help="e.g. 0:down,80:up,200:down,260:up")
    args = parser.parse_args()

    man = load_manipulator()

    if args.timeline:
        print(f"{args.timeline:52s} -> {simulate(man, parse_timeline(args.timeline))}")
        return 0

    failures = 0
    for name, timeline, expected in CASES:
        got = simulate(man, timeline)
        ok = got == expected
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'}  {name:44s} {got}")
        if not ok:
            print(f"      expected {expected}")
    print()
    print(f"{len(CASES) - failures}/{len(CASES)} gestures behave as documented")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
