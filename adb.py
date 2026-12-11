"""Thin wrapper over adb, the Android debug bridge.

Every command goes through one runner so tests can fake a phone and the
real thing stays a single subprocess call. The user connects the phone
and enables USB debugging; this code never pairs, unlocks or bypasses
anything on the device.
"""

import subprocess


class AdbError(RuntimeError):
    pass


def _run(args):
    try:
        result = subprocess.run(args, capture_output=True)
    except FileNotFoundError:
        raise AdbError("adb not found. Install Android platform-tools "
                       "and make sure adb is on your PATH.")
    if result.returncode != 0:
        raise AdbError(result.stderr.decode("utf-8", "replace").strip()
                       or "adb failed: %s" % " ".join(args))
    return result.stdout


class Adb:
    def __init__(self, serial=None, runner=None):
        self.serial = serial
        self.runner = runner or _run

    def _args(self, *args):
        base = ["adb"]
        if self.serial:
            base += ["-s", self.serial]
        return base + list(args)

    def devices(self):
        out = self.runner(self._args("devices")).decode("utf-8", "replace")
        devices = []
        for line in out.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2:
                devices.append({"serial": parts[0], "state": parts[1]})
        return devices

    def shell(self, *args):
        return self.runner(
            self._args("shell", *args)).decode("utf-8", "replace")

    def screenshot_png(self):
        return self.runner(self._args("exec-out", "screencap", "-p"))

    def ui_dump(self):
        self.shell("uiautomator", "dump", "/sdcard/window_dump.xml")
        return self.shell("cat", "/sdcard/window_dump.xml")

    def tap(self, x, y):
        self.shell("input", "tap", str(int(x)), str(int(y)))

    def swipe(self, x1, y1, x2, y2, duration_ms=300):
        self.shell("input", "swipe", str(int(x1)), str(int(y1)),
                   str(int(x2)), str(int(y2)), str(int(duration_ms)))

    def text(self, value):
        self.shell("input", "text", escape_text(value))

    def keyevent(self, code):
        self.shell("input", "keyevent", str(code))

    def launch(self, package):
        self.shell("monkey", "-p", package, "-c",
                   "android.intent.category.LAUNCHER", "1")

    def packages(self):
        out = self.shell("pm", "list", "packages")
        return sorted(line.split(":", 1)[1].strip()
                      for line in out.splitlines()
                      if line.startswith("package:"))


_SHELL_SPECIALS = '\\&|;<>()$`"\'*?~#'


def escape_text(value):
    """Escape text for `adb shell input text`: spaces become %s."""
    out = []
    for ch in value:
        if ch == " ":
            out.append("%s")
        elif ch in _SHELL_SPECIALS:
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)
