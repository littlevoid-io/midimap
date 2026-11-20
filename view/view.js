// Screen map of the surface. Draws the `state` snapshots of the socket and reports clicks; `hit` asks for the control
// under a point of the page (a drop on the panel in TouchDesigner).
const HINT = "Drop a parameter on a control";
const RETRY_MS = 2000;
const grid = document.getElementById("grid");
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

function updateCell(cell, control, selected) {
  cell.className = `cell ${control.kind}`;
  cell.classList.toggle("bound", control.target !== "");
  cell.classList.toggle("auto", control.auto);
  cell.classList.toggle("selected", selected);
  cell.style.gridRow = control.row;
  cell.style.gridColumn = control.column;
  cell.style.setProperty("--color", control.color ? `#${control.color}` : "transparent");
  cell.style.setProperty("--position", control.position ?? 0);
  cell.querySelector("small").textContent = control.control;
  cell.querySelector("b").textContent = control.label;
  cell.querySelector("span").textContent = control.text;
}

function renderCells(next) {
  const names = new Set(next.controls.map((control) => control.control));
  for (const [name, cell] of cells) {
    if (names.has(name)) continue;
    cell.remove();
    cells.delete(name);
  }
  for (const control of next.controls) {
    const cell = cells.get(control.control) ?? createCell(control.control);
    const selected = control.control === next.selected;
    const key = JSON.stringify([control, selected]);
    if (cell.dataset.key !== key) updateCell(cell, control, selected);
    cell.dataset.key = key;
  }
  grid.style.setProperty("--columns", Math.max(1, ...next.controls.map((control) => control.column)));
  grid.style.setProperty("--rows", Math.max(1, ...next.controls.map((control) => control.row)));
}

function renderInfo(next) {
  const selected = next.controls.find((control) => control.control === next.selected);
  document.getElementById("status").textContent = next.status;
  document.getElementById("page").textContent = `Page ${next.page} / ${next.pages}`;
  document.getElementById("control").textContent = selected?.control ?? "";
  document.getElementById("target").textContent = selected ? selected.target || `not mapped. ${HINT}` : HINT;
  document.getElementById("value").textContent = selected?.target ? `${selected.label}: ${selected.text}` : "";
  document.getElementById("clear").disabled = !selected?.target;
}

function controlAt(u, v) {
  const element = document.elementFromPoint(u * innerWidth, (1 - v) * innerHeight);
  return element?.closest(".cell")?.dataset.control ?? "";
}

function receive(event) {
  const message = JSON.parse(event.data);
  if (message.type === "hit") send({ type: "hit", id: message.id, control: controlAt(message.u, message.v) });
  if (message.type !== "state") return;
  state = message;
  renderCells(message);
  renderInfo(message);
}

function connect() {
  socket = new WebSocket(`ws://${location.host}/${location.search}`);
  socket.addEventListener("message", receive);
  socket.addEventListener("close", () => setTimeout(connect, RETRY_MS));
}

document.getElementById("previous").addEventListener("click", () => send({ type: "page", step: -1 }));
document.getElementById("next").addEventListener("click", () => send({ type: "page", step: 1 }));
document.getElementById("clear").addEventListener("click", () => send({ type: "clear", control: state.selected }));
connect();
