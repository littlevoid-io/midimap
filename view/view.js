// Screen map of the surface. Draws the `state` snapshots of the socket and reports clicks, drags and group actions.
// `hover` marks the control under a point of the panel (a drag over it in TouchDesigner); `hit` asks for it (a drop).
import { mark, watchDrags, zoneAt } from "./drag.js";

const HINT = "Drop a parameter or an operator on a control";
const RETRY_MS = 2000;
const grid = document.getElementById("grid");
const tab = document.getElementById("tab");
const cells = new Map();
let socket = null;
let state = { controls: [], selected: "" };

function send(message) {
  if (socket?.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message));
}

function createCell(name) {
  const cell = document.createElement("button");
  cell.dataset.control = name;
  cell.innerHTML = "<i></i><div><small></small><b></b></div><span></span>";
  cell.addEventListener("click", () => send({ type: "select", control: name }));
  grid.append(cell);
  cells.set(name, cell);
  return cell;
}

// Whether `control` is in the group of `lead`: the group of the map with its name, or the auto group.
function inGroup(control, lead) {
  return Boolean(lead?.group) && control.group === lead.group && control.auto === lead.auto;
}

function updateCell(cell, control, selected, grouped) {
  cell.className = `cell ${control.kind}`;
  cell.classList.toggle("bound", control.target !== "");
  cell.classList.toggle("auto", control.auto);
  cell.classList.toggle("grouped", grouped);
  cell.classList.toggle("selected", selected);
  cell.style.gridRow = control.row;
  cell.style.gridColumn = control.column;
  cell.style.setProperty("--color", control.color ? `#${control.color}` : "transparent");
  cell.style.setProperty("--position", control.position ?? 0);
  cell.querySelector("small").textContent = control.control;
  cell.querySelector("b").textContent = control.label;
  cell.querySelector("span").textContent = control.text;
}

function renderCells(next, lead) {
  const names = new Set(next.controls.map((control) => control.control));
  for (const [name, cell] of cells) {
    if (names.has(name)) continue;
    cell.remove();
    cells.delete(name);
  }
  for (const control of next.controls) {
    const cell = cells.get(control.control) ?? createCell(control.control);
    const flags = [control.control === next.selected, inGroup(control, lead)];
    const key = JSON.stringify([control, flags]);
    if (cell.dataset.key !== key) updateCell(cell, control, ...flags);
    cell.dataset.key = key;
  }
  grid.style.setProperty("--columns", Math.max(1, ...next.controls.map((control) => control.column)));
  grid.style.setProperty("--rows", Math.max(1, ...next.controls.map((control) => control.row)));
}

// The tab of the group of the selected control (`lead`), on the first cell of the group.
function renderTab(next, lead) {
  const first = cells.get(next.controls.find((control) => inGroup(control, lead))?.control);
  tab.hidden = !first;
  if (!first) return;
  tab.dataset.key = lead.group;
  tab.classList.toggle("auto", lead.auto);
  tab.querySelector("span").textContent = lead.group;
  tab.style.left = `${first.offsetLeft}px`;
  tab.style.top = `${first.offsetTop}px`;
}

function renderInfo(next, selected) {
  document.getElementById("status").textContent = next.status;
  document.getElementById("page").textContent = `Page ${next.page} / ${next.pages}`;
  document.getElementById("control").textContent = selected?.control ?? "";
  document.getElementById("target").textContent = selected ? selected.target || `not mapped. ${HINT}` : HINT;
  const value = [selected?.label, selected?.text, selected?.auto ? "(auto)" : ""].filter(Boolean).join(" ");
  document.getElementById("value").textContent = selected?.target ? value : "";
  document.getElementById("clear").disabled = !selected?.target;
}

// The zone at a point of the panel in TouchDesigner (u, v from its bottom left).
function panelZone(message) {
  return zoneAt(message.u * innerWidth, (1 - message.v) * innerHeight);
}

function receive(event) {
  const message = JSON.parse(event.data);
  if (message.type === "hover") mark(message.u === undefined ? null : panelZone(message), message.insert);
  if (message.type === "hit") {
    mark(null);
    send({ type: "hit", id: message.id, ...panelZone(message) });
  }
  if (message.type !== "state") return;
  state = message;
  const selected = message.controls.find((control) => control.control === message.selected);
  renderCells(message, selected);
  renderTab(message, selected);
  renderInfo(message, selected);
}

function connect() {
  socket = new WebSocket(`ws://${location.host}/${location.search}`);
  socket.addEventListener("message", receive);
  socket.addEventListener("close", () => setTimeout(connect, RETRY_MS));
}

// An action of the tab on its group.
function group(action, control = "") {
  send({ type: "group", key: tab.dataset.key, auto: tab.classList.contains("auto"), action, control });
}

function dropped(origin, zone) {
  if (origin.group) group("move", zone.control);
  else send({ type: "move", source: origin.source, ...zone });
  send({ type: "select", control: zone.control });
}

document.getElementById("previous").addEventListener("click", () => send({ type: "page", step: -1 }));
document.getElementById("next").addEventListener("click", () => send({ type: "page", step: 1 }));
document.getElementById("clear").addEventListener("click", () => send({ type: "clear", control: state.selected }));
document.getElementById("keep").addEventListener("click", () => group("keep"));
document.getElementById("unmap").addEventListener("click", () => group("remove"));
watchDrags(dropped);
connect();
