# agent-phone-control

Let your agent control your Android phone. It reads the screen from the accessibility tree, taps elements by their label, types, scrolls, opens apps and takes screenshots, all over adb to your own device.

```
agent: wants to open Weather
  find_text("Weather") -> (400, 468)
  tap(400, 468) -> reads the screen -> forecast is up
done
```

Inspired by phone-harness. This is the Android half, built to run anywhere adb runs: macOS, Linux or Windows, no jailbreak, nothing installed on the phone.

## Setup

1. Install Android platform-tools so `adb` is on your PATH.
2. On the phone, enable Developer options and USB debugging.
3. Connect by USB and accept the RSA prompt on the phone.
4. Check: `python phone.py doctor`

Connecting and unlocking the phone are always your job. This tool never bypasses a lock screen, PIN or biometric prompt.

## Usage

```bash
python phone.py doctor                  # check adb and the connected phone
python phone.py screen                  # readable elements and tap coordinates
python phone.py tap-text Weather        # tap by label, not pixels
python phone.py screenshot shot.png     # save a screenshot
```

Or script it, helpers pre-imported:

```bash
python phone.py run <<'PY'
open_app("com.android.settings")
tap_text("Battery")
print([e.label for e in screen()])
PY
```

Helpers: `screen`, `find_text`, `tap`, `tap_text`, `type_text`, `swipe`, `scroll_down`, `open_app`, `press_back`, `press_home`, `press_enter`, `screenshot`. A `SKILL.md` is included so an agent can learn the working loop and the safety rules.

## How it works

- **Reading:** `uiautomator dump` returns the accessibility tree as XML; every element carries its text, content description and bounds. `find_text` matches a label and `tap_text` taps the centre of its bounds.
- **Acting:** `adb shell input` for taps, swipes, typing and keys; `monkey` to launch apps by package; `screencap` for screenshots.
- **Testing:** every adb call goes through one runner, so the test suite fakes a phone with a recorded screen dump. No device needed to run tests.

## Safety

- Your phone, your accounts, your logins. Nothing leaves the machine; every action is a local adb command.
- Confirm before anything irreversible or outward-facing: sending, paying, deleting, posting.
- Stop and hand back at lock screens, OTPs and biometric prompts.

## Limits

- Android only. iPhone control needs macOS iPhone Mirroring, which this does not attempt.
- The accessibility tree sees text and labels, not icons. Unlabelled controls need a screenshot and a vision-capable model.
- A locked phone needs you. DRM video screenshots render black.

## Tests

```bash
python -m pytest test_phone.py -v
```
