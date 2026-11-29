# Troubleshooting

Symptoms in use, with cause or fix. Contributors: [development.md](development.md#troubleshooting).

The panel without a device, a map or presets:

![An empty panel](screenshots/empty.png)

## Device

- `Status` `device not connected`: no port or device found, or the MIDI operators could not open `Inport` / `Outport`.
- `Status` `no answer from the device`: no found pair answered; replug the device or pulse `Reload`.
- Both: `Autoreconnect` on (default) starts again, at most 30 s apart ([retry](device.md#retry)).
- `Status` `<status>, devices/<id>: <error>`: that device folder failed to load ([device folders](device.md#device-folders)).
- `Status` `<status>, another host uses the device`: a browser tab or a second TouchDesigner talks to it ([another host](device.md#another-host)).
- Stored `Inport` / `Outport` matches no port: Windows MIDI Services renamed it; empty both.
- Windows MIDI Services (Windows 11) can rename ports by naming mode; empty ports are found by name.
- loopMIDI ports can be missing under Windows MIDI Services ([known issues](https://devblogs.microsoft.com/windows-music-dev/windows-midi-services-rollout-known-issues-and-workarounds)).
- Empty panel with `Driver` `auto` and `Status` `device not connected`: no known device found; `generic` runs without a profile ([component](component.md#pars)).
- A known device plugged in later is found at the next retry, at most 30 s later ([retry](device.md#retry)).

## Timeline paused

- No device and a paused timeline: a `Load` (profile, driver, `Mapfile`) shows only after play.
- Cause: `Load` binds through `Host.start` one frame later while the device is not ready.
- A delayed `run` does not fire while the timeline is paused. A map edit binds at once.
- A paused timeline stops the identity requests: another host loses its note after 5 s.
- A paused timeline holds the retries of a failed start until play.

## Panel

- `Panelport` changed by itself: another program served the port ([port](panel-host.md#port)).
- The panel shows only a version mismatch: page and host differ in `protocolVersion` ([protocol](protocol.md#version)).
- A yellow warning in the header: network access is on without a key ([panel access](panel.md#other-machines)).
- TouchDesigner freezes for 10 s or more at quit: open connections to a Web Server DAT ([quit](panel-host.md#quit)).
- A drop does nothing: the control is pinned, or the mode is `perform`; the footer says which.

## Edits

- Ctrl+Z does nothing: steps from before an extension reload do nothing.
- A rename of a target owner shows no error and rebuilds no extension.
- A preset recall marks controls `missing` or `driven`: those targets were not found or are driven ([presets](presets.md#changes-and-warnings)).
