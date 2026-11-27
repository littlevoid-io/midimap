# New device: dialogue and tests

Requests to the human at the device, and the tests of outputs and modes; with hardware only. Probe COMP, log, rules: [new-device-probe.md](new-device-probe.md).

## Relay

The human may answer through a lead who relays the messages. Every request:

- is self-contained: no reference to an earlier message the human may not have seen;
- ends the agent's turn: no waiting, no polling;
- has a separate part "State for the lead": label, messages sent, device mode, next request.

```text
Request 2 of about 6: the faders and the main encoder.
1. Move fader 1 to both ends.
2. Do the same with faders 2, 3 and 4, in that order.
3. Turn the main encoder right a few clicks, then left a few clicks.
4. Press the main encoder once.
Reply "done", or the number of a step that went wrong.
Questions, one word each:
1. Did the screen show the fader's value while it moved? yes/no

State for the lead: label i02; nothing sent; device in its factory program; next: pads and strips.
```

## Requests

- One request: 2 to 3 groups whose messages differ (by the documents, or by kind), about 6 numbered steps.
- Inputs of a device with about 40 controls: about 4 requests. One label per request.
- Ask early about what the device shows by itself (values, pad numbers, pressure): it helps the human confirm.
- Steps name controls by printed legend and position, as the manual figure shows them.
- No assumed start position, no exact count: "to both ends", "right a few clicks".
- Slow and fast turns go in different requests: each label then holds one speed.
- Extra or missing moves: read the summary first; ask again only when the profile depends on it.

## Questions

- One per line, numbered, answerable with one word: yes/no, or a number from a short list.
- Never "what changed?" or "where?": name the expected result and ask whether it happened.
- Example: "Did pad 1 turn red? yes/no". Log each reply with `answer` ([log](new-device-probe.md#log)).
- A property no document shows (detents, end stops): one yes/no question, before any gesture needs it.

## Gestures

Word each step for the control as the manual describes it; add the reason when it is not obvious.

| Control as documented | Step | Shows |
|---|---|---|
| Knob or slider with end stops | "Turn knob 1 to both ends, slowly" | Full range |
| Endless knob without detents | "Turn knob 1 slowly right a little, then slowly left a little" | Value or tick per step |
| Endless encoder with detents | "Turn it right a few clicks, then left a few clicks" | Ticks per click, each way |
| Same, fast (next request) | "Spin it quickly right, then quickly left" | Acceleration |
| Fader | "Move fader 1 to both ends" | Full range |
| Button, push encoder | "Press and release <legend> twice" | Momentary or device toggle |
| Pad | "Tap pad 1 softly, then hard; then hold it and press harder" | Velocity, pressure |
| Strip, wheel | "Slide along the whole strip, then let go" | Range, spring back |
| Shift, Fn | "Hold Shift, move <one control of each group>, release" | What Shift changes |
| Bank, program | "Switch to bank B, tap pad 1, switch back to bank A" | Changed messages, reports |
| Documented as sending nothing (octave, hold) | "Press <legend> once" | Confirms nothing reaches the host |

## Outputs

- Per message type: the first one alone, one yes/no question; then up to 3 different ones, one question each.
- LEDs: the first and the last of each group; the rest stay `doc` or `script`.
- Colours: off, one full colour per message (red, green, blue); a palette: a few documented entries.
- Ring or LED by value: the control's own message (type, channel, number) with 0, 64, 127.
- Encoder position: send a value, then "Turn knob 1 one step right": did its value continue from there?
- Display: the exact form of the source, ASCII, one short text; host connect first where the source does.

## Modes

- Host connect: send it; log the answer; then the features that need it (display text, LEDs).
- Host disconnect: always, before the next mode test and before cleanup.
- Connect twice in a row only when the source does; else mark the second answer "Not tested".
- Device programs and banks: what the switch sends (a report, a CC); whether control messages change.
- Write the start and stop messages midimap would send in the Modes table of the notes.
