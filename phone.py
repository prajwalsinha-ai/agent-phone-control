"""Let your agent control your Android phone over adb.

Usage:
  python phone.py doctor                 # check adb and the connected phone
  python phone.py screen                 # print readable elements on screen
  python phone.py tap-text Weather       # tap the element labelled Weather
  python phone.py screenshot shot.png    # save a screenshot
  python phone.py run <<'PY'             # script with helpers pre-imported
  open_app("com.android.settings")
  tap_text("Battery")
  print([e.label for e in screen()])
  PY

The user connects the phone and enables USB debugging. Nothing here
unlocks the phone, reads other apps' data, or sends anything anywhere;
every action is an adb command to your own device.
"""

import argparse
import sys

from adb import Adb, AdbError
from screen import find_text, parse_dump, visible_text

KEY_BACK = 4
KEY_HOME = 3
KEY_ENTER = 66


class Phone:
    def __init__(self, adb=None):
        self.adb = adb or Adb()

    def screen(self):
        """Readable elements currently on screen."""
        return visible_text(parse_dump(self.adb.ui_dump()))

    def find_text(self, query):
        return find_text(self.screen(), query)

    def tap(self, x, y):
        self.adb.tap(x, y)

    def tap_text(self, query):
        element = self.find_text(query)
        if element is None:
            raise LookupError("no element labelled %r on screen" % query)
        self.adb.tap(*element.centre)
        return element

    def type_text(self, value):
        self.adb.text(value)

    def swipe(self, x1, y1, x2, y2, duration_ms=300):
        self.adb.swipe(x1, y1, x2, y2, duration_ms)

    def scroll_down(self):
        elements = parse_dump(self.adb.ui_dump())
        width = max((e.bounds[2] for e in elements), default=1080)
        height = max((e.bounds[3] for e in elements), default=2400)
        self.adb.swipe(width // 2, height * 3 // 4,
                       width // 2, height // 4)

    def open_app(self, package):
        self.adb.launch(package)

    def press_back(self):
        self.adb.keyevent(KEY_BACK)

    def press_home(self):
        self.adb.keyevent(KEY_HOME)

    def press_enter(self):
        self.adb.keyevent(KEY_ENTER)

    def screenshot(self, path):
        with open(path, "wb") as f:
            f.write(self.adb.screenshot_png())
        return path


def cmd_doctor(phone):
    try:
        devices = phone.adb.devices()
    except AdbError as e:
        print("doctor: %s" % e)
        return 1
    ready = [d for d in devices if d["state"] == "device"]
    for d in devices:
        print("%s: %s" % (d["serial"], d["state"]))
    if ready:
        print("doctor: OK, %d phone(s) ready" % len(ready))
        return 0
    print("doctor: no ready phone. Connect the phone by USB, enable USB "
          "debugging in Developer options, and accept the RSA prompt on "
          "the phone. A locked phone must be unlocked by you first.")
    return 1


def cmd_screen(phone):
    for element in phone.screen():
        print("%s at %s%s" % (element.label, element.centre,
                              " (clickable)" if element.clickable else ""))
    return 0


def cmd_run(phone):
    script = sys.stdin.read()
    helpers = {
        "phone": phone,
        "screen": phone.screen,
        "find_text": phone.find_text,
        "tap": phone.tap,
        "tap_text": phone.tap_text,
        "type_text": phone.type_text,
        "swipe": phone.swipe,
        "scroll_down": phone.scroll_down,
        "open_app": phone.open_app,
        "press_back": phone.press_back,
        "press_home": phone.press_home,
        "press_enter": phone.press_enter,
        "screenshot": phone.screenshot,
    }
    exec(compile(script, "<phone-script>", "exec"), helpers)
    return 0


def main(argv=None, phone=None):
    parser = argparse.ArgumentParser(
        description="agent-phone-control: drive your Android phone")
    parser.add_argument("--serial", help="adb serial when several phones "
                                         "are connected")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("screen")
    tap = sub.add_parser("tap-text")
    tap.add_argument("text")
    shot = sub.add_parser("screenshot")
    shot.add_argument("path")
    sub.add_parser("run")
    args = parser.parse_args(argv)
    phone = phone or Phone(Adb(serial=args.serial))
    try:
        if args.command == "doctor":
            return cmd_doctor(phone)
        if args.command == "screen":
            return cmd_screen(phone)
        if args.command == "tap-text":
            element = phone.tap_text(args.text)
            print("tapped %r at %s" % (element.label, element.centre))
            return 0
        if args.command == "screenshot":
            print("saved %s" % phone.screenshot(args.path))
            return 0
        if args.command == "run":
            return cmd_run(phone)
    except (AdbError, LookupError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
