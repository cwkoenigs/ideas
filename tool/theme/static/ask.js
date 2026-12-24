// The Ask Claude panel. It appears only while `ideas open` is running on this computer.
(async function () {
  const api = `http://${location.hostname}:${Number(location.port) + 1}`;
  const path = decodeURIComponent(location.pathname).replace(/^\/|\/$/g, "");
  const page = {"": "README.md", projects: "projects/README.md"}[path] || path + ".md";
  const call = async (name, data) => {
    const reply = await fetch(api + name, data && {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data),
    });
    return reply.json();
  };
  let state;
  try { state = await call("/state"); } catch { return; }
  if (!state.messages) return;

  const make = (tag, text, parent, props) => {
    const e = Object.assign(document.createElement(tag), props);
    if (text) e.textContent = text;
    if (parent) parent.append(e);
    return e;
  };
  // The page reloads when Claude edits it, so what is open and half typed is remembered.
  const open = make("button", "Ask Claude", document.body, {id: "ask-open", type: "button"});
  const panel = make("section", "", document.body, {id: "ask", ariaLabel: "Ask Claude"});
  const top = make("header", "", panel);
  make("strong", "Ask Claude", top);
  const close = make("button", "Close", top, {type: "button"});
  const about = make("p", "", panel, {className: "ask-about"});
  about.append("About ", make("b", document.querySelector("h1")?.firstChild?.textContent || page));
  const log = make("div", "", panel, {className: "ask-log", role: "log"});
  const wants = make("div", "", panel, {className: "ask-run"});
  const line = make("code", "", wants);
  const run = make("button", "Run", wants, {type: "button"});
  const skip = make("button", "Don't run", wants, {type: "button"});
  const actions = make("div", "", panel, {className: "ask-actions"});
  const keep = make("button", "Keep it", actions, {type: "button"});
  const undo = make("button", "Undo last change", actions, {type: "button"});
  const right = make("button", "This page is right", actions, {type: "button"});
  const form = make("form", "", panel);
  const box = make("textarea", "", form, {rows: 3, placeholder: "Correct this page, add an idea, or run a command", ariaLabel: "Message"});
  const send = make("button", "Send", form);
  const wrong = make("p", "", panel, {className: "ask-wrong", role: "alert"});
  const draft = /· draft/.test(document.querySelector(".revision")?.textContent || "");
  let drawn = -1, timer;

  const show = (on) => {
    sessionStorage.askOpen = on ? "1" : "";
    panel.hidden = !on; open.hidden = on;
    if (on) { log.scrollTop = log.scrollHeight; box.focus(); }
  };
  const draw = () => {
    if (drawn !== state.messages.length) {
      log.replaceChildren(...state.messages.map((m) => make("p", m.text, null, {className: "ask-" + m.who})));
      drawn = state.messages.length;
      log.scrollTop = log.scrollHeight;
    }
    log.querySelector(".ask-busy")?.remove();
    if (state.busy) { make("p", `Working… ${state.seconds}s`, log, {className: "ask-busy"}); log.scrollTop = log.scrollHeight; }
    send.textContent = state.busy ? "Stop" : "Send";
    wants.hidden = !state.run || state.busy; line.textContent = state.run || "";
    keep.hidden = !state.held || state.busy;
    undo.hidden = !state.undo || state.busy; undo.title = state.undo || "";
    right.hidden = !draft || state.busy || state.held;
    clearTimeout(timer);
    if (state.busy) timer = setTimeout(async () => {
      try { state = await call("/state"); draw(); } catch { wrong.textContent = "The wiki stopped. Run: ideas open"; }
    }, 1000);
  };
  const act = async (name, data = {}) => {
    wrong.textContent = "";
    try {
      const reply = await call(name, data);
      if (reply.error) { wrong.textContent = reply.error; return false; }
      state = reply; draw(); return true;
    } catch { wrong.textContent = "The wiki stopped. Run: ideas open"; return false; }
  };
  document.addEventListener("ask-changed", (e) => { state = e.detail; show(true); draw(); });
  open.addEventListener("click", () => show(true));
  close.addEventListener("click", () => show(false));
  run.addEventListener("click", () => act("/run", {page}));
  skip.addEventListener("click", () => act("/skip"));
  keep.addEventListener("click", () => act("/keep"));
  undo.addEventListener("click", () => act("/undo"));
  right.addEventListener("click", () => act("/right", {page}));
  box.value = sessionStorage.askText || "";
  box.addEventListener("input", () => { sessionStorage.askText = box.value; });
  box.addEventListener("keydown", (e) => {
    e.stopPropagation(); // the site's own shortcuts, such as / for search
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!state.busy) form.requestSubmit(); }
  });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (state.busy) return act("/stop");
    if (await act("/ask", {page, text: box.value})) { box.value = ""; sessionStorage.askText = ""; }
  });
  show(!!sessionStorage.askOpen);
  draw();
})();
