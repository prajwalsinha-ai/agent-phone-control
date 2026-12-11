---
name: agent-phone-control
description: Control the user's Android phone over adb: read the screen, tap elements by their label, type, scroll, open apps and take screenshots. Use when the user asks an agent to do something in a phone app that has no API, or to test their own app on a real device.
---

# Agent Phone Control

Drive a real Android phone through adb. The screen is read from the
accessibility tree, so you tap elements by label instead of guessing
pixels.

## Setup (user's job, once)

1. Install Android platform-tools so `adb` is on PATH.
2. On the phone: enable Developer options and USB debugging, connect by
   USB, accept the RSA prompt.
3. Check with `python phone.py doctor`. Do not proceed until it reports
   a ready phone.

## Working loop

1. Read before acting: `python phone.py screen` lists readable elements
   with their tap coordinates.
2. Act one step at a time: `tap-text <label>`, or a script with helpers
   pre-imported:
   ```
   python phone.py run <<'PY'
   open_app("com.android.settings")
   tap_text("Battery")
   print([e.label for e in screen()])
   PY
   ```
3. Read the screen again after every action. Apps animate, dialogs
   appear, and the element you expect may not be there yet.
4. Screenshot when text is not enough: `python phone.py screenshot
   shot.png`, then look at the image. Icons without labels need this.

## Rules

- The phone, its accounts and its logins belong to the user. Connecting
  and unlocking are always the user's job; never try to bypass a lock
  screen, PIN, OTP or biometric prompt. If one appears, stop and hand
  back.
- Confirm with the user before anything irreversible or outward-facing:
  sending a message, paying, deleting, posting, changing settings that
  affect other people.
- Prefer labels over coordinates. Coordinates break across devices and
  rotations; `tap-text` follows the element.
- If the same tap fails twice, stop and re-read the screen instead of
  tapping harder. Report what is actually on screen.
- Nothing leaves the machine. Every action is a local adb command to
  the user's own device; do not upload screenshots or screen text
  anywhere the user did not ask for.
