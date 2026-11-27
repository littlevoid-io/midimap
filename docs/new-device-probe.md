# New device: probe

Probing a controller in TouchDesigner through its MCP server. Method: [new-device.md](new-device.md). Questions to the human, output and mode tests: [new-device-dialogue.md](new-device-dialogue.md). Unchecked TouchDesigner details are marked "to verify on first run".

## Order

1. [Before the probe](#before-the-probe), then the [probe COMP](#probe-comp).
2. Identity request on each USB output ([send](#send)).
3. Inputs: one [batch](new-device-dialogue.md#dialogue) per row, each [read](#listen-and-read) and summarised.
4. [Outputs](new-device-dialogue.md#outputs), then [modes](new-device-dialogue.md#modes).
5. [Cleanup](#cleanup).

## Rules

- Tool: `execute_code` of the TouchDesigner MCP server. Never `delete_operator` (opens a dialog), `save_project`.
- Every probe operator lives in one COMP, `/probe_midi`; it is destroyed with `.destroy()` at the end.
- Nothing is saved: no toe, no tox. Ask the human not to press Ctrl+S during the probe.
- No par changes or pulses on any existing operator; a midimap COMP is only read.
- No writes to `/local`, `/sys` or anything outside `/probe_midi`.
- One message per send call. The first message of each type goes alone and is confirmed.
- Allowed: the identity request; messages the vendor document gives for LEDs, displays, modes, feature controls.
- Allowed: notes and CCs to the numbers of the device's own controls.
- Allowed: read-only queries the document lists; record the answer.
- Never: firmware, bootloader, DFU, memory, preset or template writes, dumps to the device, factory reset.
- Never: SysEx the document does not describe; any message to a DIN output port.
- No Web MIDI in a browser, no synthesized keyboard or mouse input, no change to panes.
- The device ends in the mode it was found in.

## Before the probe

- Ask the human: device plugged in; DAW and vendor editor closed; the mode or template it shows now.
- List the ports: `sysinfo.MIDIInputs`, `sysinfo.MIDIOutputs` (lists of names).
- Note the device's names exactly; leave out DIN outputs (document, or ask the human).
- A midimap COMP with a device port in `Inportused` or `Outportused`: stop and ask.

## Probe COMP

One `execute_code` call; fill `IN` and `OUT` first. Row `n` of `table_ports` serves `midiin<n>` and `midiout<n>`.

```python
IN = ['<input port name>']    # sysinfo.MIDIInputs
OUT = ['<output port name>']  # sysinfo.MIDIOutputs, no DIN ports
CALLBACKS = '''def onReceiveMIDI(dat, rowIndex, message, channel, index, value, input, bytes):
    probe = dat.parent()
    data = ' '.join(f'{byte:02X}' for byte in bytes)
    probe.op('table_log').appendRow([dat.par.id.eval(), probe.fetch('gesture', '', search=False),
                                     f'{absTime.seconds:.3f}', data])
'''
probe = op('/').create(baseCOMP, 'probe_midi')
ports = probe.create(tableDAT, 'table_ports')
ports.clear()
ports.appendRow(['id', 'indevice', 'outdevice', 'definition', 'channel'])
for number in range(1, max(len(IN), len(OUT)) + 1):
    ports.appendRow([number, IN[number - 1] if number <= len(IN) else '',
                     OUT[number - 1] if number <= len(OUT) else '', '', 1])
log = probe.create(tableDAT, 'table_log')
log.clear()
log.appendRow(['port', 'gesture', 'seconds', 'bytes'])
callbacks = probe.create(textDAT, 'callbacks_probe')
callbacks.text = CALLBACKS
for number in range(1, len(IN) + 1):
    midiin = probe.create(midiinDAT, f'midiin{number}')
    midiin.par.device, midiin.par.id, midiin.par.callbacks = 'table_ports', number, 'callbacks_probe'
    midiin.par.bytes, midiin.par.skipsense, midiin.par.skiptiming = True, True, True
for number in range(1, len(OUT) + 1):
    midiout = probe.create(midioutCHOP, f'midiout{number}')
    midiout.par.device, midiout.par.id = 'table_ports', number
```

- Checked in use by midimap: the device table columns, `bytes`, the callback signature, raw SysEx in `bytes`.
- To verify on first run: `id` as a number, `skipsense`, `skiptiming`, sibling DATs by name in `device`, `callbacks`.
- Next call: per operator `cook(force=True)`, then `warnings()`; empty = port open (as midimap checks).
- Then clear the log: `op('/probe_midi/table_log').clear(keepFirstRow=True)`. Earlier rows are buffered leftovers.

## Listen and read

- Label the next gesture: `op('/probe_midi').store('gesture', '<label>')`.
- Read the log: `op('/probe_midi/table_log').text`, returned as the tool's description says.
- Write it to a scratch file; summarise: `uv run python -m tools.probelog <file>`.
- The summary lists, per gesture, each source in arrival order, with a kind guess.

## Send

- Channel message, all bytes: `op('/probe_midi/midiout<n>').send(0xB0, 0x0D, 0x7F)`.
- SysEx without `F0` and `F7`: `sendExclusive(0x7E, 0x7F, 0x06, 0x01)`; TouchDesigner adds both.
- Identity request first, on each USB output in turn; note the input that answers and the delay.
- Write every message sent, with its result, in the notes' Feedback or Modes table.

## Cleanup

1. Send the documented exit of every mode entered; restore the mode the device was found in.
2. Ask the human to confirm the device state.
3. `op('/probe_midi').destroy()`; check that `op('/probe_midi')` is `None`.
4. Copy the log to the probe log location ([locations](new-device.md#locations)); drop lines that carry a serial number.
