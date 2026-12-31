# Desktop setup

[Install SafeHands](../README.md#quickstart) first. Use a separate test account. Keep a second terminal ready for `safehands stop`.

## Linux / GNOME Wayland

Desktop input needs write access to `/dev/uinput`. Use a narrowly scoped administrator-provided device ACL. Do not run the agent as root. Typing assumes a US layout and rejects unsupported characters.

### Reuse Firefox on Linux

Use a maximized Firefox window on the configured display. This uses the full desktop feed described below, plus `busctl`, `xrandr`, Python Tk and Pillow. Verify the display and close sensitive content. The provider receives **the full display**, including tabs and overlays. Check that switching focus visibly changes your window controls. The visual check cannot prove which application has keyboard focus.

```sh
export SAFEHANDS_BROWSER=firefox
export SAFEHANDS_FRAME=/tmp/screen-frames/screen0.jpg
export SAFEHANDS_LAYOUT=4480,1440,0,210
safehands bind-firefox
```

During the five-second countdown bring Firefox to the foreground. Binding saves a local toolbar reference in `~/.safehands/firefox.json`. Repeat after changing the theme, scaling, or layout. A small flashing square in the lower right verifies that the frame producer is delivering new pixels.

Start your task with “Open the browser”. In Firefox mode this attaches to the current tab. It never launches a replacement. Keep Firefox in front throughout the run and restore focus after any terminal approval. If the browser or toolbar cannot be verified, the run stops. The automatic choice prefers a bound running Firefox, then a focused SafeHands Chrome window on the configured display, then a dedicated Chrome launch. Set `SAFEHANDS_BROWSER=chrome` to request a separate Chrome window.

### Dedicated Chrome tasks

Install Chrome or Chromium with XWayland support, `xprop`, `xwininfo`, `xrandr`, and GStreamer with `ximagesrc` and `jpegenc`. Check the tools and set the layout to your desktop width, desktop height, target monitor left and top offsets.

```sh
xrandr --current
gst-inspect-1.0 ximagesrc >/dev/null
gst-inspect-1.0 jpegenc >/dev/null
export SAFEHANDS_LAYOUT=4480,1440,0,210
```

Set `SAFEHANDS_BROWSER=chrome` and start the task with “Open the browser” to get a new window using a dedicated profile in `~/.safehands/browser`. SafeHands verifies a new focused window on the configured display and captures its pixels directly for each observation. Keep the window in front, at its original position and size. The profile persists between sessions and may retain site data. Leave sensitive accounts signed out.

### Full desktop capture

For `safehands look` and general desktop tasks, use a trusted portal/PipeWire producer writing JPEGs owned by your user. This repository does not start that producer. After input the agent waits for a newer frame and stops if the feed has stalled.

```sh
test -w /dev/uinput
xrandr | grep ' connected'
export SAFEHANDS_FRAME=/tmp/screen-frames/screen0.jpg
export SAFEHANDS_LAYOUT=4480,1440,0,210
safehands look /tmp/acer-check.jpg
```

Inspect the image before granting input. The layout numbers are total desktop width, height, target left and top in desktop coordinates. The verified Acer is 1920×1080 at (0,210), with the LG to its right at (1920,0). The absolute pointer uses inclusive maxima 4479 and 1439. Both streams may report the same resolution. Stream indices can change after reconnection. Select the file showing the Acer, with unscaled pixels, and pass the same settings to the MCP host. Capture can lag behind a newly raised window. Confirm that the target is visible before clicking. A frame over 15 seconds old is refused. Refresh a static feed or restart its producer. For a single 1920×1080 display use `1920,1080,0,0`. Keyboard events follow focus across both displays.

## macOS

Open Apple menu → System Settings → Privacy & Security. Under [Screen & System Audio Recording](https://support.apple.com/guide/mac-help/control-access-screen-system-audio-recording-mchld6aa7d23/mac), enable Terminal or the application that launches SafeHands. Under [Accessibility](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac), add and enable the same trusted host using +. Approve the specific executable if macOS prompts for it. Quit and reopen the host. Repeat for each MCP host you use.

```sh
unset SAFEHANDS_FRAME
safehands look /tmp/mac-check.jpg
open /tmp/mac-check.jpg
```

Check that app contents are visible. The helper uses screencapture on the main display and maps JPEG pixels to CoreGraphics points using the actual display bounds. Input uses CGEvent via ctypes. No Swift build or cliclick required. Safari is the browser target. Use cmd+l on Mac and ctrl+l on Linux. Native macOS behavior still needs hardware verification.

## Upgrading

Re-run `./install.sh` and restart your MCP clients. The installer replaces both executables individually under `~/.local/bin`. Earlier builds used an empty STOP file for “off”. If you find a legacy empty file and are ready to allow new requests, run `safehands resume`.

Next, [connect a model](models.md) or [configure an MCP client](mcp.md).
