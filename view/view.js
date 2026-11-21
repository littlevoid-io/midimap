// Screen map of the surface: draws the `state` snapshots of the socket and reports clicks, drags and group actions.
// `hover` marks the control under a point of the panel (a drag over it in TouchDesigner); `locate` asks for it (a
// drop). While something is dragged, `preview` asks what the drop would change. Messages: `spec/protocol.json`.
import { mark, markChanges, watchDrags, zoneAt } from "./drag.js";
import { render, tabGroup } from "./render.js";

const RETRY_MS = 2000;
const SETTLE_MS = 600;
const CLOSED = "not connected: the map is off, or the address lacks ?key= with the key of this session";
let socket = null;
let selected = "";
// The edit previewed last, as JSON, and the id of its request.
let previewed = "null";
let asked = 0;
// The targets of the controls in the last state, as JSON; after a drop, those at the drop and the timer of `settle`.
let targets = "";
let dropped = null;
let settling = 0;

function send(message) {
  if (socket?.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message));
}

function select(control) {
  send({ type: "select", control });
}

// The zone at a point of the panel in TouchDesigner (u, v from its bottom left).
function panelZone(message) {
  return zoneAt(message.u * innerWidth, (1 - message.v) * innerHeight);
}

// Marks `changes` (none: no marks) and ends the wait of `settle`.
function show(changes) {
  clearTimeout(settling);
  dropped = null;
  markChanges(changes);
}

// Asks the host what `edit` would change (null: nothing is dragged); the answer marks those controls. The marks of
// the preview before stay until it comes.
function preview(edit) {
  const key = JSON.stringify(edit);
  if (key === previewed) return;
  previewed = key;
  asked += 1;
  if (edit) send({ type: "preview", id: asked, edit });
  else show([]);
}

// A drop: the marks stay until a state has other bindings (the edit arrived), at most SETTLE_MS. Without this the
// map would show the bindings from before the edit for a moment.
function settle() {
  previewed = "null";
  asked += 1;
  dropped = targets;
  settling = setTimeout(() => show([]), SETTLE_MS);
}

// A drag of TouchDesigner over the panel: `hover` (at a point), `leave`, or `locate` (dropped at a point).
function hovered(message) {
  const zone = message.type === "leave" ? null : panelZone(message);
  const dragged = message.type === "hover";
  mark(dragged ? zone : null, message.insert);
  if (message.type === "locate") settle();
  else preview(dragged ? { type: "drop", ...zone } : null);
  if (message.type === "locate") send({ type: "hit", id: message.id, ...zone });
}

function receive(event) {
  const message = JSON.parse(event.data);
  if (["hover", "leave", "locate"].includes(message.type)) hovered(message);
  if (message.type === "changes" && message.id === asked) show(message.changes);
  if (message.type !== "state") return;
  targets = JSON.stringify(message.controls.map((control) => control.target));
  if (dropped !== null && targets !== dropped) show([]);
  selected = message.selected;
  render(message, select);
}

// No socket: the host is gone, or it closed a socket without the key of its session. The page tries again.
function closed() {
  document.getElementById("status").textContent = CLOSED;
  setTimeout(connect, RETRY_MS);
}

function connect() {
  socket = new WebSocket(`ws://${location.host}/${location.search}`);
  socket.addEventListener("message", receive);
  socket.addEventListener("close", closed);
}

// An action of the tab on its group, as an edit.
function group(action, control = "") {
  return { type: "group", ...tabGroup(), action, control };
}

// The edit of a drag from `origin` (a bound cell or the tab) to `zone`; null when it lands nowhere.
function dragEdit(origin, zone) {
  if (!zone.control || zone.control === origin.source) return null;
  return origin.source ? { type: "move", source: origin.source, ...zone } : group("move", zone.control);
}

// A drag inside the page moved to `zone` or, with `drop`, ended there. No origin: it ended.
function dragged(origin, zone, drop) {
  const edit = origin && dragEdit(origin, zone);
  if (!drop || !edit) return preview(drop ? null : edit);
  settle();
  send(edit);
  select(zone.control);
}

document.getElementById("previous").addEventListener("click", () => send({ type: "page", step: -1 }));
document.getElementById("next").addEventListener("click", () => send({ type: "page", step: 1 }));
document.getElementById("clear").addEventListener("click", () => send({ type: "clear", control: selected }));
document.getElementById("keep").addEventListener("click", () => send(group("keep")));
document.getElementById("unmap").addEventListener("click", () => send(group("remove")));
watchDrags(dragged);
connect();
