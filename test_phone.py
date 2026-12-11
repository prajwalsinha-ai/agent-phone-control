"""Tests for agent-phone-control. A fake adb runner stands in for a phone."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from adb import Adb, escape_text
from phone import Phone, main
from screen import find_text, parse_dump, visible_text

REPO = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(REPO, "examples", "window_dump.xml"),
          encoding="utf-8") as f:
    DUMP = f.read()


class FakeRunner:
    def __init__(self, devices=b"List of devices attached\n"
                                 b"emulator-5554\tdevice\n"):
        self.calls = []
        self.devices = devices

    def __call__(self, args):
        self.calls.append(args)
        if args[1:] == ["devices"]:
            return self.devices
        if "cat" in args:
            return DUMP.encode()
        if "screencap" in args:
            return b"\x89PNG\r\n\x1a\nfake"
        return b""


def make_phone(runner=None):
    return Phone(Adb(runner=runner or FakeRunner()))


def test_parse_dump_and_find_text():
    elements = parse_dump(DUMP)
    weather = find_text(elements, "weather")
    assert weather is not None
    assert weather.centre == (400, 468)
    assert find_text(elements, "Camera").clickable
    assert find_text(elements, "Nonexistent") is None
    labels = [e.label for e in visible_text(elements)]
    assert "Search apps" in labels and "" not in labels


def test_tap_text_taps_centre():
    runner = FakeRunner()
    phone = make_phone(runner)
    element = phone.tap_text("Settings")
    assert element.centre == (400, 668)
    assert ["adb", "shell", "input", "tap", "400", "668"] in runner.calls


def test_tap_text_missing_raises():
    phone = make_phone()
    try:
        phone.tap_text("Banking app")
        assert False, "expected LookupError"
    except LookupError:
        pass


def test_escape_text():
    assert escape_text("hello world") == "hello%sworld"
    assert escape_text("a&b") == "a\\&b"
    assert escape_text("it's") == "it\\'s"


def test_doctor_ready_and_not_ready(capsys):
    assert main(["doctor"], phone=make_phone()) == 0
    assert "OK" in capsys.readouterr().out
    empty = FakeRunner(devices=b"List of devices attached\n\n")
    assert main(["doctor"], phone=make_phone(empty)) == 1
    assert "USB debugging" in capsys.readouterr().out


def test_screenshot_writes_png(tmp_path):
    phone = make_phone()
    path = tmp_path / "shot.png"
    phone.screenshot(str(path))
    assert path.read_bytes().startswith(b"\x89PNG")


def test_screen_lists_labels(capsys):
    assert main(["screen"], phone=make_phone()) == 0
    out = capsys.readouterr().out
    assert "Weather at (400, 468)" in out
