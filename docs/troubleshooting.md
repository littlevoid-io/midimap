# Troubleshooting

Check the `Status` on the COMP or panel first. This should give you an idea of the connection status.

![An empty panel](screenshots/empty.png)

## Device

- `device not connected` or `no answer from the device`: replug it or pulse `Reload`; with `Autoreconnect` on, Midimap keeps trying ([retry](device.md#reconnect-and-retry)).
- The panel is empty with `Driver` on `auto`: no known controller was found; one plugged in later is picked up.
- `devices/<id>: <error>` after the status: that device folder failed to load ([device folders](device.md#device-folders)).
- `another host uses the device`: a browser tab or second TouchDesigner talks to it too ([another host](device.md#another-host)).
- A stored `Inport` or `Outport` matches nothing: Windows MIDI Services (Windows 11) renamed the ports; empty both.
- loopMIDI ports are missing: a Windows MIDI Services issue ([known issues](https://devblogs.microsoft.com/windows-music-dev/windows-midi-services-rollout-known-issues-and-workarounds)).

## Timeline paused

A paused TouchDesigner timeline delays loads and retries until play.

- A new profile, driver or `Mapfile` shows only after play when no device is connected; map edits still bind at once.
- Retries of a failed start wait for play.

## Panel

- A drop does nothing: the control is pinned or the mode is `perform`; the footer says which.
- Only a version mismatch shows: page and host differ in protocol version ([panel page](dev/panel-page.md)).
- A yellow warning in the header: network access is on without a key ([panel](touchdesigner.md)).
- `not connected` on another machine while the panel runs: its address says `https` with `HTTPS` off, or `http` with it on; browsers remember `https` for an address, so type the scheme.
- `Panelport` changed by itself: another program already served that port.
- TouchDesigner hangs for 10 s or more at quit: open connections to a Web Server DAT ([panel server](dev/touchdesigner-host.md)).

## Edits

- Ctrl+Z does nothing: undo steps from before an extension reload are gone.
- After a recall, controls are marked `missing` or `driven`: those targets were not found or are driven by an expression or export ([presets](presets.md)).
