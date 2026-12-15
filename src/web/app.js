"use strict";

const $ = (id) => document.getElementById(id);
const content = $("content");
const dialog = $("dialog");
const role = $("role");
const labels = {
  bs01: ["Monitoring zariadení", "Monitoring", "Merania a upozornenia na zhoršený technický stav zariadení."],
  bs02: ["Servisné zásahy", "Servisné zásahy", "Od návrhu a schválenia až po evidenciu opravy a návrat zariadenia do výroby."],
  bs03: ["Účinnosť údržby", "Vyhodnotenie", "Porovnajte upozornenia, servisné zistenia a prestoje za zvolené obdobie."],
  bs04: ["Výpadky merania", "Výpadky merania", "Diagnostika snímačov a evidencia období bez spoľahlivého monitorovania."],
  bs05: ["Konfigurácia monitorovania", "Konfigurácia", "Zaraďte zariadenie alebo upravte jeho nastavenie schvaľovaným postupom."],
};
const roleNames = {operator: "Výrobný pracovník", manager: "Vedúci spoločnosti", technician: "Externý servis"};
const states = {
  confirmed: "Potvrdené", dismissed: "Nepotvrdené", submitted: "Čaká na schválenie", approved: "Schválené",
  deferred: "Odložené", declined: "Zamietnuté", in_progress: "V realizácii", performed: "Čaká na uzavretie",
  closed: "Uzavreté", proposed: "Na posúdenie", open: "Zistený výpadok", inspected: "Skontrolované",
  reported: "Nahlásené", diagnosed: "Diagnostikované", planned: "Zásah naplánovaný", verifying: "Čaká na platné meranie",
  restored: "Obnovené", requested: "Požadované", designed: "Nastavenie navrhnuté", trial: "Skúšobná prevádzka",
  verified: "Skúška overená", trained: "Zaškolené", active: "Aktívne",
};
const errors = {
  invalid_transition: "Stav záznamu sa zmenil. Obnovte prehľad a zopakujte krok.",
  forbidden: "Pre tento krok prepnite rolu v pravom hornom rohu.",
  approval_required: "Termín odstavenia musí najprv schváliť vedúci.",
  already_assessed: "Upozornenie už má zaznamenané posúdenie.",
  unconfirmed_alert: "Zásah možno prepojiť s potvrdeným upozornením daného zariadenia.",
  proposal_in_progress: "Toto zariadenie už má rozpracovanú zmenu konfigurácie.",
  invalid_period: "Začiatok obdobia musí byť pred koncom alebo v rovnaký deň.",
  invalid_physical_max: "Fyzikálne maximum musí byť vyššie než limit vibrácií.",
  review_device_mismatch: "Zmena musí patriť k zariadeniu, ktoré hodnotenie posudzuje.",
  implausible_measurement: "Meranie bolo odmietnuté. Incident nájdete v časti Výpadky merania.",
};
let data;
let page = "bs01";
let selectedDevice = "";
let filters = {};
let activeForm;
let resize;
let toastTimer;
let requestNumber = 0;
const clicks = new Map();

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[char]);
}
const numeric = new Intl.NumberFormat("sk-SK", {maximumFractionDigits: 2});
const fmt = (value) => value === null || value === undefined ? "—" : numeric.format(value);
const when = (value) => value ? new Date(value).toLocaleString("sk-SK", {dateStyle: "short", timeStyle: "short"}) : "—";
const time = (value) => new Date(value).toLocaleTimeString("sk-SK", {hour: "2-digit", minute: "2-digit"});
const deviceName = (id) => data.devices.find((device) => device.id === id)?.name || id;
const today = () => new Date().toISOString().slice(0, 10);
const empty = (message) => `<p class="empty">${esc(message)}</p>`;
const pill = (text, type = "") => `<span class="pill ${type}">${esc(text)}</span>`;
const statePill = (state) => pill(states[state] || state, ["active", "restored", "closed", "approved", "confirmed", "verified"].includes(state)
  ? "good" : ["open", "declined"].includes(state) ? "bad" : "warn");
const meta = (label, value) => `<span>${esc(label)} <b>${esc(value ?? "—")}</b></span>`;
const kpi = (label, value, note = "") => `<article class="kpi"><p>${esc(label)}</p><strong>${esc(value)}</strong>${note ? `<small>${esc(note)}</small>` : ""}</article>`;

function button(label, fn, primary = false) {
  const key = String(clicks.size);
  clicks.set(key, fn);
  return `<button type="button" class="${primary ? "primary" : "secondary"}" data-click="${key}">${esc(label)}</button>`;
}

function notify(message, error = false) {
  clearTimeout(toastTimer);
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.toggle("error", error);
  toast.hidden = false;
  toastTimer = setTimeout(() => { toast.hidden = true; }, 5500);
}

async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-Demo-Role": role.value},
    body: JSON.stringify(body),
  });
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(errors[result.error] || `Skontrolujte zadané údaje (${result.error || response.status}).`);
    error.code = result.error;
    throw error;
  }
  return result;
}

async function refresh() {
  const number = ++requestNumber;
  const query = page === "bs03" ? `?${new URLSearchParams(filters)}` : "";
  try {
    const result = await api(`/api/state${query}`);
    if (number !== requestNumber) return;
    data = result;
    render();
  } catch (error) {
    if (number === requestNumber) notify(error.message, true);
  }
  content.setAttribute("aria-busy", "false");
}

function heading(actions = "") {
  const [title, , description] = labels[page];
  return `<div class="page-heading"><div><h1>${title}</h1><p class="lead">${description}</p></div>${actions}</div>`;
}

function record(title, state, detail, actions = "", extra = "") {
  return `<article class="record">
    <div class="record-heading"><h3>${esc(title)}</h3>${state ? statePill(state) : ""}</div>
    <div class="meta">${detail}</div>${extra}${actions ? `<div class="actions">${actions}</div>` : ""}
  </article>`;
}

function details(entries) {
  const present = entries.filter(([, value]) => value !== null && value !== undefined && value !== "");
  if (!present.length) return "";
  return `<details><summary>Podrobnosti záznamu</summary><div class="meta actions">${present.map(([key, value]) => meta(key, value)).join("")}</div></details>`;
}

function panel(title, body, right = "") {
  return `<section class="panel"><div class="panel-heading"><h2>${esc(title)}</h2>${right}</div>${body}</section>`;
}

function table(columns, rows, message) {
  if (!rows.length) return empty(message);
  return `<div class="table-wrap"><table><thead><tr>${columns.map((col) => `<th scope="col">${esc(col)}</th>`).join("")}</tr></thead>
  <tbody>${rows.map((row) => `<tr>${row.map((cell) => `<td>${esc(cell)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

const f = (name, label, value = "", type = "text", options = {}) => ({name, label, value, type, ...options});
const area = (name, label, value = "", required = true) => f(name, label, value, "textarea", {required});
const num = (name, label, value, min = 0, step = 1) => f(name, label, value, "number", {min, step});
const check = (name, label) => f(name, label, false, "checkbox");
const choice = (name, label, options, value = "", required = true) => f(name, label, value, "select", {options, required});
const machineField = (id, all = false) => choice("device_id", "Zariadenie", [
  ...(all ? [["", "Všetky zariadenia"]] : []), ...data.devices.map((item) => [item.id, item.name]),
], id, !all);
const selectDate = (name, label, value = today()) => f(name, label, value, "date");

function fieldMarkup(field) {
  const {name, label, value, type, required = true, options, min, step} = field;
  const req = required ? "required" : "";
  let input;
  if (type === "select") {
    input = `<select name="${name}" ${req}>${options.map(([key, text]) => `<option value="${esc(key)}" ${String(key) === String(value) ? "selected" : ""}>${esc(text)}</option>`).join("")}</select>`;
  } else if (type === "textarea") {
    input = `<textarea name="${name}" rows="3" maxlength="850" ${req}>${esc(value)}</textarea>`;
  } else if (type === "checkbox") {
    return `<label class="field wide"><input name="${name}" type="checkbox" ${value ? "checked" : ""}>${esc(label)}</label>`;
  } else {
    input = `<input name="${name}" type="${type}" value="${esc(value)}" ${req} ${min === undefined ? "" : `min="${min}" step="${step}"`}>`;
  }
  return `<label class="field ${type === "textarea" ? "wide" : ""}"><span>${esc(label)}</span>${input}</label>`;
}

function actionForm(action, title, actor, fields, fixed = {}, after = null) {
  if (actor && role.value !== actor) {
    notify(`Pre tento krok prepnite rolu na „${roleNames[actor]}“.`, true);
    role.focus();
    return;
  }
  activeForm = {action, fields, fixed, after};
  $("dialog-title").textContent = title;
  $("fields").innerHTML = fields.length ? fields.map(fieldMarkup).join("") : "<p>Potvrďte vykonanie kroku.</p>";
  $("form-error").hidden = true;
  dialog.showModal();
}

function step(label, action, actor, row, fields = [], primary = false) {
  return button(label, () => actionForm(action, label, actor, fields, {id: row.id}), primary);
}

async function submitForm(event) {
  event.preventDefault();
  const {action, fields, fixed, after} = activeForm;
  const body = {...fixed};
  for (const field of fields) {
    const input = event.target.elements[field.name];
    body[field.name] = field.type === "number" ? input.valueAsNumber : field.type === "checkbox" ? input.checked : input.value;
  }
  $("submit-dialog").disabled = true;
  $("form-error").hidden = true;
  try {
    if (action === "measurement") {
      const result = await api("/measurements", {...body, measurement_id: `UI-${crypto.randomUUID()}`,
        measured_at: new Date().toISOString().replace(/\.\d{3}Z$/, "Z")});
      notify(result.alert ? "Meranie uložené a upozornenie vytvorené." : "Meranie bolo uložené.");
    } else {
      await api(`/api/actions/${action}`, body);
      notify("Zmena bola uložená.");
    }
    dialog.close();
    if (after) after(body);
    await refresh();
  } catch (error) {
    if (error.code === "implausible_measurement") {
      dialog.close();
      notify(error.message, true);
      await refresh();
    } else {
      $("form-error").textContent = error.message;
      $("form-error").hidden = false;
    }
  } finally {
    $("submit-dialog").disabled = false;
  }
}

function measurementForm(device, value = "") {
  actionForm("measurement", "Pridať meranie vibrácií", null, [
    machineField(device), num("vibration_mm_s", "Vibrácie v mm/s", value, 0, .01),
  ], {}, (body) => { selectedDevice = body.device_id; });
}

function assessment(alert) {
  actionForm("assess", "Posúdiť upozornenie", "operator", [
    choice("verdict", "Výsledok kontroly", [["confirmed", "Potvrdená odchýlka"], ["dismissed", "Odchýlka sa nepotvrdila"]]),
    area("notes", "Zistenia z kontroly zariadenia"),
  ], {alert_id: alert.alert_id});
}

function renderMonitoring() {
  const machine = data.devices.find((item) => item.id === selectedDevice) || data.devices[0];
  const readings = machine ? data.measurements.filter((entry) => entry.device_id === machine.id).slice(0, 18) : [];
  const incidents = data.incidents.filter((entry) => !entry.restored_at);
  const openAlerts = data.alerts.filter((entry) => !entry.verdict);
  selectedDevice = machine?.id || "";
  const selector = `<select id="device-picker" aria-label="Zariadenie v grafe">${data.devices.map((item) =>
    `<option value="${esc(item.id)}" ${item.id === selectedDevice ? "selected" : ""}>${esc(item.name)}</option>`).join("")}</select>`;
  const chart = readings.length ? `<canvas class="chart" id="chart" role="img" aria-label="Vývoj vibrácií a limit zariadenia"></canvas>
    <div class="legend subtle"><span><i></i> Vibrácie (mm/s)</span><span><i class="limit"></i> Limit ${fmt(machine.vibration_limit)} mm/s</span></div>`
    : empty("Pre toto zariadenie zatiaľ nie sú merania.");
  const machines = data.devices.map((item) => {
    const outage = incidents.some((entry) => entry.device_id === item.id);
    return `<article class="machine"><div><strong>${esc(item.name)}</strong>${outage ? pill("Výpadok", "bad") : pill("Monitorované", "good")}</div>
      <p class="subtle">${esc(item.id)} · Limit ${fmt(item.vibration_limit)} mm/s</p>
      <p class="subtle">Príjem údajov ${esc(when(item.last_seen))}</p></article>`;
  }).join("");
  const alertList = data.alerts.map((alert) => `<article class="alert-line"><div><strong>${esc(deviceName(alert.device_id))}</strong>
    ${alert.verdict ? statePill(alert.verdict) : pill("Na posúdenie", "warn")}</div>
    <p>${esc(alert.description)}</p><p class="subtle">${fmt(alert.vibration_mm_s)} mm/s · limit ${fmt(alert.limit_mm_s)} mm/s · ${esc(when(alert.measured_at))}</p>
    <p class="subtle">${esc(alert.notes || alert.recommendation)}</p>
    <div class="actions">${!alert.verdict ? button("Posúdiť upozornenie", () => assessment(alert))
      : alert.verdict === "confirmed" ? button("Navrhnúť zásah", () => orderForm(alert)) : ""}</div></article>`).join("");
  content.innerHTML = heading(button("+ Pridať meranie", () => measurementForm(selectedDevice), true))
    + `<div class="kpis">${kpi("Zariadenia", data.devices.length, "Zaradené na sledovanie")}
      ${kpi("Upozornenia na posúdenie", openAlerts.length, "Technický stav")}
      ${kpi("Aktívne výpadky", incidents.length, "Kvalita údajov")}
      ${kpi("Otvorené zásahy", data.orders.filter((order) => !["declined", "closed"].includes(order.state)).length, "Servis")}</div>`
    + `<div class="grid">${panel("Priebeh vibrácií", chart, selector)}
      ${panel("Stav zariadení", `<div class="machine-list">${machines}</div>`, pill("Merania v mm/s"))}</div>`
    + panel("Upozornenia", alertList ? `<div class="alert-list">${alertList}</div>` : empty("Zatiaľ nevzniklo upozornenie."))
    + panel("Posledné merania", table(["Čas merania", "Meranie", "Vibrácie", "Vyhodnotenie"], readings.slice(0, 8).map((entry) =>
      [when(entry.measured_at), entry.measurement_id, `${fmt(entry.vibration_mm_s)} mm/s`, entry.above_limit ? "Nad limitom" : "V limite"]), "Zatiaľ nie sú merania."));
  $("device-picker").onchange = (event) => { selectedDevice = event.target.value; render(); };
  if (readings.length) drawChart($("chart"), readings.slice().reverse(), machine.vibration_limit);
}

function drawChart(canvas, readings, limit) {
  function draw() {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!width || !height) return;
    const density = devicePixelRatio || 1;
    canvas.width = width * density;
    canvas.height = height * density;
    const ctx = canvas.getContext("2d");
    ctx.scale(density, density);
    const left = 32, right = width - 18, top = 14, bottom = height - 23;
    const highest = Math.max(limit, ...readings.map((item) => item.vibration_mm_s));
    const max = highest * 1.16;
    const x = (n) => readings.length === 1 ? (left + right) / 2 : left + n * (right - left) / (readings.length - 1);
    const y = (value) => bottom - value * (bottom - top) / max;
    ctx.font = "11px system-ui, sans-serif";
    ctx.fillStyle = "#52657b";
    for (let i = 0; i <= 4; i++) {
      const value = max * i / 4;
      ctx.fillText(fmt(value), 0, y(value) + 4);
      ctx.strokeStyle = "#e7edf5";
      ctx.beginPath(); ctx.moveTo(left, y(value)); ctx.lineTo(right, y(value)); ctx.stroke();
    }
    const points = readings.map((item, index) => [x(index), y(item.vibration_mm_s)]);
    const gradient = ctx.createLinearGradient(0, top, 0, bottom);
    gradient.addColorStop(0, "#cedcff");
    gradient.addColorStop(1, "#f6f9ff");
    ctx.fillStyle = gradient;
    ctx.beginPath(); ctx.moveTo(points[0][0], bottom);
    points.forEach(([px, py]) => ctx.lineTo(px, py));
    ctx.lineTo(points.at(-1)[0], bottom); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = "#c17a31";
    ctx.setLineDash([5, 5]);
    ctx.beginPath(); ctx.moveTo(left, y(limit)); ctx.lineTo(right, y(limit)); ctx.stroke();
    ctx.setLineDash([]);
    ctx.strokeStyle = "#2d58cd"; ctx.lineWidth = 2.4;
    ctx.beginPath(); points.forEach(([px, py], i) => i ? ctx.lineTo(px, py) : ctx.moveTo(px, py)); ctx.stroke();
    points.forEach(([px, py], i) => {
      ctx.fillStyle = readings[i].above_limit ? "#b75122" : "#2d58cd";
      ctx.beginPath(); ctx.arc(px, py, 3.2, 0, 2 * Math.PI); ctx.fill();
    });
    ctx.fillStyle = "#52657b";
    ctx.textAlign = "center";
    for (const index of new Set([0, Math.floor((readings.length - 1) / 2), readings.length - 1])) {
      ctx.fillText(time(readings[index].measured_at), x(index), height - 5);
    }
  }
  draw();
  resize = new ResizeObserver(draw);
  resize.observe(canvas);
}

const urgency = (value) => choice("urgency", "Naliehavosť", [["planned", "Plánovaný zásah"], ["urgent", "Neplánovaný / urgentný"]], value);

function orderForm(alert = null) {
  const hardware = alert ? deviceName(alert.device_id) : "";
  const fields = alert ? [] : [machineField(selectedDevice)];
  fields.push(area("activity", "Navrhovaný zásah"), area("findings", "Zistenia z kontroly", alert?.notes || ""),
    urgency("planned"), num("planned_minutes", "Odhad trvania (min)", 30, 1),
    check("shutdown", "Vyžaduje odstavenie zariadenia"), area("supplies", "Materiál, diely alebo externý servis", "", false));
  actionForm("order_create", hardware ? `Navrhnúť zásah · ${hardware}` : "Navrhnúť servisný zásah", "operator", fields,
    alert ? {device_id: alert.device_id, alert_id: alert.alert_id} : {}, () => { location.hash = "bs02"; });
}

function orderActions(order) {
  const note = area("decision", "Dôvod rozhodnutia");
  if (order.state === "submitted") return step("Schváliť a naplánovať", "order_approve", "manager", order, [
    selectDate("scheduled_for", "Schválený termín", order.scheduled_for || today()),
    f("assignee", "Pracovník alebo externý servis"), area("decision", "Poznámka k schváleniu", "", false),
  ], true) + step("Odložiť alebo zamietnuť", "order_decline", "manager", order, [
    choice("outcome", "Rozhodnutie", [["deferred", "Odložiť"], ["declined", "Zamietnuť"]]), note,
  ]);
  if (["deferred", "approved"].includes(order.state)) {
    const resubmit = step("Zmeniť termín alebo naliehavosť", "order_resubmit", "operator", order,
      [selectDate("scheduled_for", "Navrhovaný termín"), urgency(order.urgency), area("activity", "Aktualizovaný rozsah", order.activity)]);
    return order.state === "approved" ? step("Začať zásah", "order_start", "operator", order, [], true) + resubmit : resubmit;
  }
  if (order.state === "in_progress") return step("Zapísať výsledok", "order_complete", "operator", order, [
    area("performed", "Vykonané činnosti"), area("cause", "Zistená príčina"),
    area("parts", "Použité diely", "", false), num("downtime", "Skutočná odstávka (min)", 0),
    check("failed", "Pri zásahu bola potvrdená porucha"),
  ], true);
  if (order.state === "performed") return step("Uzavrieť zásah", "order_close", "manager", order, [
    check("returned_to_service", "Zariadenie je schválené na návrat do výroby"), note,
  ], true) + step("Pokračovať v oprave", "order_reopen", "manager", order, [note]);
  return "";
}

function renderOrders() {
  const orders = data.orders.map((order) => record(`Z-${order.id} · ${deviceName(order.device_id)}`, order.state,
    meta("Činnosť", order.activity) + meta("Plán", `${order.planned_minutes} min`)
    + meta("Termín", order.scheduled_for) + meta("Odstavenie", order.shutdown ? "Áno" : "Nie"),
    orderActions(order), details([
      ["Upozornenie", order.alert_id], ["Zistenia pri návrhu", order.findings], ["Materiál", order.supplies],
      ["Zodpovednosť", order.assignee], ["Rozhodnutie", order.decision], ["Výsledok", order.performed],
      ["Príčina", order.cause], ["Použité diely", order.parts], ["Odstávka (min)", order.downtime],
      ["Návrat do výroby", order.returned_to_service === null ? null : order.returned_to_service ? "Schválený" : "Neschválený"],
    ]))).join("");
  content.innerHTML = heading(button("+ Navrhnúť zásah", () => orderForm(), true))
    + `<div class="kpis">${kpi("Na schválenie", data.orders.filter((row) => row.state === "submitted").length)}
      ${kpi("Schválené / v realizácii", data.orders.filter((row) => ["approved", "in_progress"].includes(row.state)).length)}
      ${kpi("Uzavreté zásahy", data.orders.filter((row) => row.state === "closed").length)}</div>`
    + panel("Pracovné príkazy", orders ? `<div class="records">${orders}</div>` : empty("Zásah môžete vytvoriť tu alebo z potvrdeného upozornenia v Monitoringu."));
}

function reviewForm() {
  actionForm("review_create", "Vytvoriť hodnotenie", "manager", [
    machineField(filters.device_id || "", true), num("operating_hours", "Prevádzkové hodiny", 0, 0, .1),
    selectDate("date_from", "Od", data.period.from), selectDate("date_to", "Do", data.period.to),
    area("notes", "Zistenia a výrobné podmienky"), area("recommendation", "Odporúčaná zmena monitorovania"),
  ]);
}

function renderReviews() {
  const metrics = data.metrics;
  const rows = data.reviews.map((review) => {
    const snapshot = JSON.parse(review.metrics);
    const action = review.state === "proposed" ? step("Schváliť hodnotenie", "review_approve", "manager", review, [], true)
      : button("Navrhnúť zmenu konfigurácie", () => proposalForm(review), true);
    return record(`H-${review.id} · ${review.device_id ? deviceName(review.device_id) : "Všetky zariadenia"}`, review.state,
      meta("Obdobie", `${review.date_from} – ${review.date_to}`) + meta("Odporúčanie", review.recommendation),
      action, details([
        ["Zistenia", review.notes], ["Prevádzkové hodiny", review.operating_hours],
        ["Potvrdené / posúdené", `${snapshot.confirmed} / ${snapshot.assessed}`],
        ["Neplánovaná odstávka (min)", snapshot.unplanned_minutes],
        ["Minúty odstávky / 100 h", snapshot.unplanned_minutes_per_100h],
        ["Poruchy bez upozornenia", snapshot.unwarned_failures],
        ["Opakované príčiny", snapshot.repeated_failures],
      ]));
  }).join("");
  content.innerHTML = heading(button("+ Vytvoriť hodnotenie", reviewForm, true))
    + panel("Obdobie vyhodnotenia", `<form id="filters" class="filters">${fieldMarkup(machineField(filters.device_id || "", true))}
      ${fieldMarkup(selectDate("from", "Od", data.period.from))}${fieldMarkup(selectDate("to", "Do", data.period.to))}
      <button class="secondary" type="submit">Použiť filter</button></form>`)
    + `<div class="kpis">${kpi("Potvrdené upozornenia", `${metrics.confirmed} / ${metrics.assessed}`, "Z posúdených upozornení")}
      ${kpi("Urgentné odstávky", `${fmt(metrics.unplanned_minutes)} min`, "Zo zaevidovaných výsledkov")}
      ${kpi("Poruchy bez upozornenia", metrics.unwarned_failures, "Uzavreté zásahy")}
      ${kpi("Priemerná reakcia", metrics.average_reaction_minutes === null ? "—" : `${fmt(metrics.average_reaction_minutes)} min`, "Čas od merania po posúdenie")}</div>`
    + panel("História upozornení a údržby", table(["Zariadenie", "Meranie", "Upozornenie", "Posúdenie", "Zásah"], data.period_alerts.map((alert) => [
      deviceName(alert.device_id), alert.measurement_id, when(alert.measured_at), states[alert.verdict] || "Na posúdenie",
      data.orders.filter((order) => order.alert_id === alert.alert_id).map((order) => `Z-${order.id} · ${states[order.state]}`).join(", ") || "—",
    ]), "V zvolenom období nie sú upozornenia."))
    + panel("Servisné záznamy za obdobie", table(["Zásah", "Zariadenie", "Stav", "Príčina", "Odstávka", "Upozornenie"], data.period_orders.map((order) => [
      `Z-${order.id}`, deviceName(order.device_id), states[order.state], order.cause || "—",
      order.downtime === null ? "—" : `${fmt(order.downtime)} min`, order.alert_id || "Bez upozornenia",
    ]), "V zvolenom období nie sú servisné záznamy."))
    + panel("Uložené hodnotenia", rows ? `<div class="records">${rows}</div>` : empty("Zatiaľ nie je uložené hodnotenie."));
  $("filters").onsubmit = (event) => {
    event.preventDefault();
    const proposed = Object.fromEntries(new FormData(event.target));
    if (proposed.from > proposed.to) return notify(errors.invalid_period, true);
    filters = proposed;
    refresh();
  };
}

function incidentActions(incident) {
  const action = {
    open: ["Zapísať kontrolu", "incident_inspect", "operator", [area("inspection", "Kontrola snímača, konektora a kábla")]],
    inspected: ["Nahlásiť externému servisu", "incident_report", "operator", [area("report", "Nahlásená závada")]],
    reported: ["Zapísať diagnózu", "incident_diagnose", "technician", [area("diagnosis", "Príčina v snímači, bráne alebo softvéri")]],
    diagnosed: ["Naplánovať opravu", "incident_plan", "technician", [area("repair_plan", "Termín a plán opravy"), check("shutdown", "Oprava vyžaduje odstavenie")]],
    approved: ["Overiť obnovenie", "incident_verify", "technician", [area("verification", "Vykonaná oprava a kontrola prenosu")]],
  }[incident.state];
  if (action) return step(action[0], action[1], action[2], incident, action[3], true);
  if (incident.state === "planned") return incident.shutdown
    ? step("Schváliť odstavenie", "incident_approve", "manager", incident, [], true)
    : step("Overiť obnovenie", "incident_verify", "technician", incident, [area("verification", "Vykonaná oprava a kontrola prenosu")], true);
  if (incident.state === "verifying") return button("Pridať overovacie meranie", () => measurementForm(incident.device_id), true);
  return "";
}

function renderIncidents() {
  const rows = data.incidents.map((incident) => record(`V-${incident.id} · ${deviceName(incident.device_id)}`, incident.state,
    meta("Príčina upozornenia", incident.kind === "timeout" ? "Údaje neprichádzajú" : "Hodnota mimo fyzikálneho rozsahu")
    + meta("Od", when(incident.started_at)) + meta("Obnovené", when(incident.restored_at)),
    incidentActions(incident), details([
      ["Detekcia", when(incident.detected_at)], ["Kontrola", incident.inspection], ["Hlásenie", incident.report],
      ["Diagnóza", incident.diagnosis], ["Plán opravy", incident.repair_plan], ["Overenie", incident.verification],
    ]))).join("");
  const opening = () => {
    const machine = data.devices.find((item) => item.id === selectedDevice) || data.devices[0];
    measurementForm(machine?.id, machine ? machine.physical_max + 1 : "");
  };
  content.innerHTML = heading(button("Simulovať nevierohodné meranie", opening, true))
    + `<div class="kpis">${kpi("Aktívne incidenty", data.incidents.filter((item) => !item.restored_at).length)}
      ${kpi("Obnovené monitorovania", data.incidents.filter((item) => item.restored_at).length)}
      ${kpi("Kontrola dostupnosti", "15 s", "Interval kontroly v bežiacom pilote")}</div>`
    + panel("Incidenty monitorovania", rows ? `<div class="records">${rows}</div>`
      : empty("Zatiaľ nebol zistený výpadok ani nevierohodné meranie."));
}

function proposalForm(review = null) {
  const machine = data.devices.find((item) => item.id === review?.device_id);
  actionForm("proposal_create", "Nová požiadavka na monitorovanie", "manager", [
    f("device_id", "ID zariadenia", machine?.id || ""), f("name", "Názov zariadenia", machine?.name || ""),
    f("owner", "Zodpovedný výrobný pracovník", machine?.owner || ""),
    area("reason", "Dôvod zaradenia alebo zmeny", review?.recommendation || ""),
  ], review ? {review_id: review.id} : {}, () => { location.hash = "bs05"; });
}

function configActions(proposal) {
  const machine = data.devices.find((item) => item.id === proposal.device_id);
  switch (proposal.state) {
    case "requested":
      return step("Navrhnúť konfiguráciu", "proposal_design", "technician", proposal, [
        f("sensor", "Snímač a dátový bod", machine?.sensor || "Snímač vibrácií"),
        num("vibration_limit", "Limit vibrácií (mm/s)", machine?.vibration_limit || 4.5, .01, .01),
        num("physical_max", "Fyzikálne maximum (mm/s)", machine?.physical_max || 50, .01, .01),
        num("interval_seconds", "Max. prestávka v meraní (s)", machine?.interval_seconds || 3600, 30),
        area("installation", "Umiestnenie a montáž alebo úprava limitov"),
      ], true) + step("Zamietnuť požiadavku", "proposal_decline", "manager", proposal, [area("decision", "Dôvod zamietnutia")]);
    case "designed":
      return step("Schváliť konfiguráciu", "proposal_approve", "manager", proposal, [selectDate("scheduled_for", "Termín zavedenia")], true)
        + step("Zamietnuť požiadavku", "proposal_decline", "manager", proposal, [area("decision", "Dôvod zamietnutia")]);
    case "approved":
      return step("Spustiť skúšobnú prevádzku", "proposal_install", "technician", proposal, [], true);
    case "trial":
      return step("Overiť skúšobné meranie", "proposal_sample", "operator", proposal, [
        num("trial_reading", "Skúšobná hodnota (mm/s)", 0, 0, .01),
      ], true);
    case "verified":
      return step("Zapísať zaškolenie", "proposal_train", "technician", proposal, [area("training", "Účastníci a rozsah školenia")], true);
    case "trained":
      return step("Zaradiť do prevádzky", "proposal_activate", "manager", proposal, [], true);
    default:
      return "";
  }
}

function renderConfiguration() {
  const proposals = data.proposals.map((proposal) => record(`K-${proposal.id} · ${proposal.name}`, proposal.state,
    meta("ID", proposal.device_id) + meta("Zodpovedný", proposal.owner) + meta("Dôvod", proposal.reason),
    configActions(proposal), details([
      ["Hodnotenie", proposal.review_id ? `H-${proposal.review_id}` : null], ["Snímač", proposal.sensor],
      ["Montáž", proposal.installation], ["Limit (mm/s)", proposal.vibration_limit], ["Maximum (mm/s)", proposal.physical_max],
      ["Termín", proposal.scheduled_for], ["Rozhodnutie", proposal.decision], ["Skúšobná hodnota", proposal.trial_reading],
      ["Skúšobné prekročenie", proposal.trial_above === null ? null : proposal.trial_above ? "Áno" : "Nie"],
      ["Zaškolenie", proposal.training], ["Aktivácia", proposal.activated_at ? when(proposal.activated_at) : null],
    ]))).join("");
  const devices = data.devices.map((item) => [
    item.name, item.id, item.sensor, `${fmt(item.vibration_limit)} mm/s`, `${fmt(item.interval_seconds)} s`, item.owner,
  ]);
  const log = data.configuration_log.map((item) => {
    const current = JSON.parse(item.configuration);
    const previous = JSON.parse(item.previous);
    return [when(item.changed_at), deviceName(item.device_id), roleNames[item.author], item.reason,
      `${previous ? fmt(previous.vibration_limit) : "—"} → ${fmt(current.vibration_limit)} mm/s`];
  });
  content.innerHTML = heading(button("+ Nová požiadavka", () => proposalForm(), true))
    + panel("Aktívne nastavenia", table(["Zariadenie", "Identifikátor", "Snímač", "Limit", "Interval", "Zodpovedný"], devices, "Zatiaľ bez zariadení."))
    + panel("Požiadavky na zmenu", proposals ? `<div class="records">${proposals}</div>` : empty("Zatiaľ nie je rozpracovaná žiadna zmena."))
    + panel("História konfigurácie", table(["Dátum", "Zariadenie", "Autor", "Dôvod", "Zmena limitu"], log, "História sa naplní pri aktivácii zmeny."));
}

function render() {
  clicks.clear();
  if (resize) resize.disconnect();
  $("crumb").textContent = labels[page][1];
  for (const link of $("nav").querySelectorAll("a")) {
    if (link.hash === `#${page}`) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  ({bs01: renderMonitoring, bs02: renderOrders, bs03: renderReviews, bs04: renderIncidents, bs05: renderConfiguration})[page]();
}

function go() {
  const destination = location.hash.slice(1);
  page = Object.hasOwn(labels, destination) ? destination : "bs01";
  refresh();
}

role.value = localStorage.getItem("demo-role") || "operator";
if (!role.value) role.value = "operator";
role.onchange = () => localStorage.setItem("demo-role", role.value);
$("cancel-dialog").onclick = $("close-dialog").onclick = () => dialog.close();
$("action-form").onsubmit = submitForm;
content.onclick = (event) => {
  const target = event.target.closest("[data-click]");
  if (target) clicks.get(target.dataset.click)?.();
};
window.addEventListener("hashchange", go);
setInterval(() => {
  if (!document.hidden && !dialog.open && !content.contains(document.activeElement)) refresh();
}, 15000);
go();
