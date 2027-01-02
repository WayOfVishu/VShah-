// User text only ever reaches the page through append() or textContent, which
// treat it as text. Do not use innerHTML in this file.

const $ = (id) => document.getElementById(id);
let today; // the date in the app's time zone, YYYY-MM-DD; the phone's may differ

function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key in el) el[key] = value;
    else el.setAttribute(key, value);
  }
  el.append(...children);
  return el;
}

function nice(iso) {
  const options = { month: "long", day: "numeric", timeZone: "UTC" };
  if (iso.slice(0, 4) !== today.slice(0, 4)) options.year = "numeric";
  return new Date(iso).toLocaleDateString("en-US", options);
}

// --- talking to the server ---

async function api(method, path, data) {
  let response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers: method === "GET" ? {} : { "Content-Type": "application/json" },
      body: data && JSON.stringify(data),
    });
  } catch {
    throw new Error("Can’t reach Afterglow. Check your connection, then try again.");
  }
  if (response.status === 204) return null;
  const answer = await response.json().catch(() => ({}));
  if (response.ok) return answer;
  if (response.status === 401 && path !== "/login") showLogin();
  const error = new Error(answer.error || "Something went wrong on the server. Try again.");
  error.fields = answer.errors;
  throw error;
}

// Runs an action with its button switched off, so a double tap counts once.
async function busy(button, action) {
  if (button.disabled) return;
  const hadFocus = document.activeElement === button;
  button.disabled = true;
  try {
    await action();
  } catch (error) {
    notify(error.message);
  } finally {
    button.disabled = false;
    // Switching off or redrawing a button drops the keyboard's place on the page.
    if (hadFocus && document.activeElement === document.body) {
      const same = button.id ? $(button.id) : button.offsetParent && button;
      (same || $("week-title")).focus({ preventScroll: true });
    }
  }
}

function notify(message, undo) {
  const [text, button] = $("notice").children;
  $("notice").hidden = false;
  text.textContent = message;
  button.hidden = !undo;
  button.onclick = () => busy(button, async () => {
    await undo();
    notify("Undone.");
  });
}

// --- forms ---

function field(label, props) {
  const id = props.id;
  return h("div", { className: "field" }, h("label", { htmlFor: id }, label), h("input", props));
}

function readForm(form) {
  const data = {};
  for (const input of form.querySelectorAll("input")) {
    data[input.name] = input.type === "number" ? (input.value === "" ? null : Number(input.value)) : input.value;
  }
  return data;
}

function showErrors(form, errors = {}) {
  form.querySelectorAll(".error").forEach((el) => el.remove());
  for (const input of form.querySelectorAll("input")) {
    const message = errors[input.name];
    input.toggleAttribute("aria-invalid", false);
    input.removeAttribute("aria-describedby");
    if (!message) continue;
    const id = `${input.id}-error`;
    input.setAttribute("aria-invalid", "true");
    input.setAttribute("aria-describedby", id);
    input.after(h("p", { className: "error", id }, message));
  }
  form.querySelector("[aria-invalid]")?.focus();
}

function onSubmit(form, save) {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    busy(form.querySelector("button:not([type=button])"), async () => {
      showErrors(form);
      try {
        await save(readForm(form));
      } catch (error) {
        if (!error.fields) throw error;
        showErrors(form, error.fields);
      }
    });
  });
}

// --- This Week ---

function stepText(goal) {
  const { unit_one: unit, next_unit: n, next_due: due } = goal;
  if (!n) return `You did it: ${goal.progress} of ${goal.target} ${goal.unit}.`;
  if (goal.deadline < today) {
    return `The deadline was ${nice(goal.deadline)}. You got to ${goal.progress} of ${goal.target}, and all of it counts.`;
  }
  if (goal.days_overdue > 0) return `Next up: finish ${unit} ${n}. The plan had it on ${nice(due)}, and any day works.`;
  return `Finish ${unit} ${n} by ${due === today ? "the end of today" : nice(due)}.`;
}

function sparks(goal, before) {
  // One spark per unit. Past 100 they stop being countable, so 50 share the target.
  const count = goal.target <= 100 ? goal.target : 50;
  const lit = (progress) => Math.min(count, Math.floor((progress * count) / goal.target));
  const now = lit(goal.progress);
  const row = h("div", { className: "sparks", "aria-hidden": "true" });
  for (let i = 0; i < count; i++) {
    const state = i < now ? (i >= lit(before) ? "lit just-lit" : "lit") : i === now ? "next" : "";
    row.append(h("i", { className: state }));
  }
  return row;
}

async function addCheckin(goal, data) {
  const made = await api("POST", `/resolutions/${goal.id}/checkins`, data);
  await load(goal.id);
  notify(
    made.amount ? `Logged ${made.amount} ${made.amount === 1 ? goal.unit_one : goal.unit}.` : "Logged. Showing up counts.",
    async () => {
      await api("DELETE", `/checkins/${made.id}`);
      await load(goal.id);
    },
  );
}

function checkinForm(goal, prefix, values, buttonText, save) {
  const form = h("form", { className: "checkin", noValidate: true },
    h("div", { className: "pair" },
      field(`How many ${goal.unit}?`, {
        id: `${prefix}-amount`, name: "amount", type: "number", inputMode: "numeric", min: 0, step: 1, value: values.amount,
      }),
      field("Date", {
        id: `${prefix}-date`, name: "date", type: "date", min: goal.start_date, max: today, value: values.date,
      })),
    field("Note (optional)", { id: `${prefix}-note`, name: "note", maxLength: 500, autocomplete: "off", value: values.note }),
    h("button", { className: "button" }, buttonText));
  onSubmit(form, save);
  return form;
}

async function fillLog(goal, list) {
  const { checkins } = await api("GET", `/resolutions/${goal.id}/checkins`);
  if (!checkins.length) {
    list.replaceChildren(h("li", {}, "No check-ins yet."));
    return;
  }
  list.replaceChildren(...checkins.map((entry) => {
    const what = `${entry.amount} on ${nice(entry.date)}`;
    const text = h("p", {}, what);
    if (entry.note) text.append(h("span", { className: "note" }, entry.note));
    const edit = h("button", { type: "button", className: "button", "aria-label": `Edit ${what}` }, "Edit");
    const remove = h("button", { type: "button", className: "button", "aria-label": `Delete ${what}` }, "Delete");
    const item = h("li", {}, h("div", { className: "row" }, text, edit, remove));

    edit.onclick = () => {
      const row = item.firstChild;
      const form = checkinForm(goal, `edit-${entry.id}`, entry, "Save changes", async (data) => {
        await api("PUT", `/checkins/${entry.id}`, data);
        await load(goal.id);
        $(`log-${goal.id}`).firstChild.focus();
        notify("Changes saved.");
      });
      const cancel = h("button", { type: "button", className: "button" }, "Cancel");
      cancel.onclick = () => {
        item.replaceChildren(row);
        edit.focus();
      };
      form.append(" ", cancel);
      item.replaceChildren(form);
      form.querySelector("input").focus();
    };

    remove.onclick = () => busy(remove, async () => {
      await api("DELETE", `/checkins/${entry.id}`);
      await load(goal.id);
      $(`log-${goal.id}`).firstChild.focus();
      notify("Check-in deleted.", async () => {
        const { date, amount, note } = entry;
        await api("POST", `/resolutions/${goal.id}/checkins`, { date, amount, note });
        await load(goal.id);
      });
    });
    return item;
  }));
}

function goalView(goal, old) {
  const id = goal.id;
  const running = goal.next_unit && goal.deadline >= today;
  const el = h("article", { id: `goal-${id}`, className: "goal", "aria-labelledby": `name-${id}` },
    h("h2", { id: `name-${id}` }, goal.title),
    h("p", { className: "step" }, stepText(goal)));
  if (running) el.append(h("p", { className: "progress" }, `You’re at ${goal.progress} of ${goal.target}.`));
  el.append(sparks(goal, old ? Number(old.dataset.progress) : goal.progress));
  el.dataset.progress = goal.progress;

  if (running) {
    const plus = h("button", {
      type: "button", id: `plus-${id}`, className: "button primary plus", "aria-describedby": `name-${id}`,
    }, `+1 ${goal.unit_one}`);
    const nothing = h("button", {
      type: "button", id: `nothing-${id}`, className: "button quiet", "aria-describedby": `name-${id}`,
    }, "Nothing this week, still here");
    plus.onclick = () => busy(plus, () => addCheckin(goal, { amount: 1 }));
    nothing.onclick = () => busy(nothing, () => addCheckin(goal, { amount: 0 }));
    el.append(h("div", { className: "actions" }, plus, nothing));
  }

  const other = h("details", { id: `other-${id}` },
    h("summary", {}, "Add another amount, date or note"),
    checkinForm(goal, `add-${id}`, { amount: "", date: today, note: "" }, "Add check-in", async (data) => {
      await addCheckin(goal, data);
      $(`other-${id}`).firstChild.focus();
    }));

  const list = h("ul", { className: "log" });
  const log = h("details", { id: `log-${id}` }, h("summary", {}, "Check-ins"), list);
  log.addEventListener("toggle", () => {
    if (log.open) fillLog(goal, list).catch((error) => notify(error.message));
  });
  log.open = Boolean(old?.querySelector(`#log-${id}`).open);
  el.append(other, log);
  return el;
}

// Redraws every goal, or just one so that text typed into the others survives.
async function load(onlyId) {
  const answer = await api("GET", "/resolutions");
  today = answer.today;
  if (onlyId) {
    const old = $(`goal-${onlyId}`);
    const goal = answer.resolutions.find((r) => r.id === onlyId);
    if (old && goal) old.replaceWith(goalView(goal, old));
  } else {
    $("goals").replaceChildren(...answer.resolutions.map((goal) => goalView(goal)));
  }
  $("empty").hidden = answer.resolutions.length > 0;
}

// --- New resolution ---

function resetNewForm() {
  const year = today.slice(0, 4);
  const form = $("new-form");
  form.reset();
  showErrors(form);
  $("new-title").textContent = `In ${year}, I will…`;
  $("start_date").value = today;
  $("start_date").min = `${year}-01-01`;
  $("start_date").max = today;
  $("deadline").value = `${year}-12-31`;
  $("deadline").min = today;
}

onSubmit($("new-form"), async (data) => {
  const goal = await api("POST", "/resolutions", data);
  await load();
  resetNewForm();
  location.hash = "";
  // Changing screens clears the notice, so wait for that before showing this one.
  await new Promise((done) => window.addEventListener("hashchange", done, { once: true }));
  notify(`Saved. ${stepText(goal)}`);
});

// --- start ---

function showLogin() {
  for (const id of ["week", "new"]) $(id).hidden = true;
  document.querySelector(".nav").hidden = true;
  $("login").hidden = false;
  $("password").focus();
}

onSubmit($("login-form"), async (data) => {
  await api("POST", "/login", data);
  $("login-form").reset();
  await start();
});

function showScreen(moveFocus) {
  if (!$("login").hidden) return;
  const isNew = location.hash === "#new";
  $("new").hidden = !isNew;
  $("week").hidden = isNew;
  $("notice").hidden = true;
  if (moveFocus) (isNew ? $("title") : $("week-title")).focus();
}

async function start() {
  try {
    await load();
    $("login").hidden = true;
    document.querySelector(".nav").hidden = false;
    resetNewForm();
    showScreen(false);
  } catch (error) {
    // A first visit goes straight to the login form, which needs no explanation.
    if ($("login").hidden) notify(error.message);
  }
}

window.addEventListener("hashchange", () => showScreen(true));
// A tab left open on the phone overnight still shows yesterday's plan.
document.addEventListener("visibilitychange", () => {
  const now = new Date();
  const local = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map((n) => String(n).padStart(2, "0")).join("-");
  if (!document.hidden && local !== today && location.hash !== "#new") start(); // never clears a half-filled form
});
start();
