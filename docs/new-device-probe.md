# New device: probe

Probing a controller in TouchDesigner through its MCP server; with hardware only ([without](new-device.md#without-hardware)). Method: [new-device.md](new-device.md). Requests to the human, output and mode tests: [new-device-dialogue.md](new-device-dialogue.md).

## Order

1. Layout and physical properties from the documents ([method](new-device.md#layout-and-physical-properties)).
2. [Before the probe](#before-the-probe), then the [probe COMP](#probe-comp).
3. Identity request on each USB output ([send](#send)).
4. Inputs in about 4 [requests](new-device-dialogue.md#requests), each [read](#log) and summarised.
5. [Outputs](new-device-dialogue.md#outputs), then [modes](new-device-dialogue.md#modes); [cleanup](#cleanup).

## Rules

- Tool: `execute_code` of the TouchDesigner MCP server. Never `delete_operator` (opens a dialog), `save_project`.
- Every probe operator lives in one COMP, `/probe_midi`; it is destroyed with `.destroy()` at the end.
- Nothing is saved: no toe, no tox. Ask the human not to press Ctrl+S during the probe.
- No par changes or pulses on any existing operator; a midimap COMP is only read.
- No writes to `/local`, `/sys` or anything outside `/probe_midi`.
- Allowed: the identity request; LED, display, mode and feature messages of a document or vendor script.
- Allowed: notes and CCs to the numbers of the device's own controls; read-only queries a document lists.
- A message is sent only in a form the source sends: same bytes, only the fields it varies changed.
- Never: firmware, bootloader, DFU, memory, preset or template writes, dumps to the device, factory reset.
- Never: SysEx no source describes; any message to a DIN output port.
- One message per send call. The first message of each type goes alone and is confirmed.
- Once confirmed: up to 3 clearly different messages of that type, then one reply for all.
- A host connect message is always paired with its disconnect before cleanup.
- No Web MIDI in a browser, no synthesized keyboard or mouse input, no change to panes.

## Unexpected device state

A blank screen, LEDs or a mode no test asked for:

1. Send nothing more.
2. Ask the human to move one control, or wait 5 s: "Is the screen back to normal? yes/no".
3. Still not: at most one documented message that undoes the last one (disconnect, exit).
4. Still not: stop and report; the human restores the device by hand.

## Before the probe

- Ask the human: device plugged in; DAW and vendor editor closed; which program or mode it shows.
- List the ports: `sysinfo.MIDIInputs`, `sysinfo.MIDIOutputs` (lists of names).
- Record every name exactly, per OS; leave out DIN outputs (document, or ask the human).
- Names the port settings cannot match ([rule](device.md#port-detection)): record them and the reason; no workaround.
- A midimap COMP with a device port in `Inportused` or `Outportused`: stop and ask.

## Probe COMP

One `execute_code` call; fill `IN` and `OUT` first. Row `n` of `table_ports` serves `midiin<n>` and `midiout<n>`.

```python
IN = ['<input port name>']    # sysinfo.MIDIInputs
OUT = ['<output port name>']  # sysinfo.MIDIOutputs, no DIN ports
HELPERS = '''def label(gesture):
    me.parent().store('gesture', gesture)

def row(port, data):
    probe = me.parent()
    probe.op('table_log').appendRow([port, probe.fetch('gesture', '', search=False), f'{absTime.seconds:.3f}', data])

def send(number, *data):
    out = me.parent().op(f'midiout{number}')
    if data[0] == 0xF0:
        out.sendExclusive(*data[1:-1])
    else:
        out.send(*data)
    row(f'out{number}', ' '.join(f'{byte:02X}' for byte in data))

def answer(text):
    row('human', ' '.join(text.split()))
'''
CALLBACKS = '''def onReceiveMIDI(dat, rowIndex, message, channel, index, value, input, bytes):
    dat.parent().op('probe').module.row(dat.par.id.eval(), ' '.join(f'{byte:02X}' for byte in bytes))
'''
probe = op('/').create(baseCOMP, 'probe_midi')
probe.create(textDAT, 'probe').text = HELPERS
probe.create(textDAT, 'callbacks_probe').text = CALLBACKS
ports = probe.create(tableDAT, 'table_ports')
ports.clear()
ports.appendRow(['id', 'indevice', 'outdevice', 'definition', 'channel'])
for number in range(1, max(len(IN), len(OUT)) + 1):
    ports.appendRow([number, IN[number - 1] if number <= len(IN) else '',
                     OUT[number - 1] if number <= len(OUT) else '', '', 1])
log = probe.create(tableDAT, 'table_log')
log.clear()
log.appendRow(['port', 'gesture', 'seconds', 'bytes'])
for number in range(1, len(IN) + 1):
    midiin = probe.create(midiinDAT, f'midiin{number}')
    midiin.par.device, midiin.par.id, midiin.par.callbacks = 'table_ports', number, 'callbacks_probe'
    midiin.par.bytes, midiin.par.skipsense, midiin.par.skiptiming = True, True, True
for number in range(1, len(OUT) + 1):
    midiout = probe.create(midioutCHOP, f'midiout{number}')
    midiout.par.device, midiout.par.id = 'table_ports', number
```

- Checked on a probe run: the device table, `id` as a number, `bytes`, `skipsense`, `skiptiming`, DATs by name.
- New in this version, check on first run: the `probe` module (`label`, `send`, `answer`) and its call from the callback.
- Next call: per operator `cook(force=True)`, then `warnings()`; empty = port open.
- Then clear the log once: `op('/probe_midi/table_log').clear(keepFirstRow=True)`; those rows are buffered leftovers.

## Log

- Append-only for the whole run: never cleared after the start.
- Before each request: `op('/probe_midi/probe').module.label('<label>')`, a new label each (`i01`, `o01`, `m01`).
- After each reply: `module.answer('<reply as given>')`, then read `op('/probe_midi/table_log').text`.
- Overwrite the scratch log file with the whole table each time; nothing is lost if TouchDesigner stops.
- Summarise the request: `uv run python -m tools.probelog <file> <label>`.
- Rows: `<n>` received on input n, `out<n>` sent on output n, `human` an answer.
- The summary is order-free: extra moves, overshoots and other start positions do not change the guess.

## Send

- `op('/probe_midi/probe').module.send(<n>, 0xB0, 0x0D, 0x7F)`: sends on `midiout<n>` and logs it.
- SysEx is given with `F0` and `F7`; `send` hands the bytes between them to `sendExclusive`.
- Identity request first, on each USB output in turn; note the input that answers and the delay.

## Cleanup

1. Send the disconnect or exit of every mode entered; ask the human to restore the program it was found in.
2. Ask the human: "Is the device as you found it? yes/no".
3. `op('/probe_midi').destroy()`; check that `op('/probe_midi')` is `None`.
4. Copy the log to the probe log location ([locations](new-device.md#locations)); drop rows that carry a serial number.
