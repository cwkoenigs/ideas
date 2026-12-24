// Adds what lives outside the page: a project's box and README, the projects list, and what links here.
(async function () {
  const api = `http://${location.hostname}:${Number(location.port) + 1}`;
  const path = decodeURIComponent(location.pathname).replace(/^\/|\/$/g, "");
  const page = {"": "README.md", projects: "projects/README.md"}[path] || path + ".md";
  let data;
  try { data = await (await fetch(`${api}/page?page=${encodeURIComponent(page)}`)).json(); } catch { return; }
  const article = document.querySelector("article.md-content__inner");
  if (!article || !data.links) return;

  const make = (tag, text, parent, props) => {
    const e = Object.assign(document.createElement(tag), props);
    if (text) e.textContent = text;
    if (parent) parent.append(e);
    return e;
  };
  const at = (name) => "/" + name.replace(/(^|\/)README\.md$/, "$1").replace(/\.md$/, "/");
  const outside = (address, text, parent) =>
    /^https:\/\//.test(address) && make("a", text, parent, {href: address, target: "_blank", rel: "noopener"});
  const post = async (name, body, button) => {
    button.disabled = true;
    try {
      const reply = await (await fetch(api + name, {
        method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
      })).json();
      if (reply.error) throw new Error(reply.error);
      // The panel shows the progress, and the page reloads when the work is done.
      if (name === "/adopt") document.dispatchEvent(new CustomEvent("ask-changed", {detail: reply}));
    } catch (e) { button.after(" ", make("span", e.message, null, {className: "wiki-quiet"})); }
    button.disabled = false;
  };

  // A README can hold any HTML, so only plain elements and safe links are kept, one by one.
  const tags = new Set(("A B BLOCKQUOTE BR CODE DD DEL DETAILS DIV DL DT EM H1 H2 H3 H4 H5 H6 HR I IMG KBD LI OL P PRE S " +
    "SMALL SPAN STRONG SUB SUMMARY SUP TABLE TBODY TD TH THEAD TR UL").split(" "));
  const dropped = new Set("SCRIPT STYLE IFRAME OBJECT EMBED TEMPLATE SVG MATH NOSCRIPT TITLE FORM".split(" "));
  const keep = (from, to) => {
    for (const node of from.childNodes) {
      if (node.nodeType === Node.TEXT_NODE) to.append(node.data);
      if (node.nodeType !== Node.ELEMENT_NODE || dropped.has(node.tagName.toUpperCase())) continue;
      if (!tags.has(node.tagName)) { keep(node, to); continue; }
      const e = document.createElement(node.tagName);
      if (node.id) e.id = "readme-" + node.id;
      for (const name of ["alt", "title", "align", "width", "height", "colspan", "rowspan", "start"])
        if (node.hasAttribute(name)) e.setAttribute(name, node.getAttribute(name));
      const href = node.getAttribute("href") || "", src = node.getAttribute("src") || "";
      if (e.tagName === "A" && href.startsWith("#")) e.href = "#readme-" + href.slice(1);
      else if (e.tagName === "A" && /^(https?:|mailto:)/i.test(href)) Object.assign(e, {href, target: "_blank", rel: "noopener"});
      if (e.tagName === "IMG" && /^(https:|data:image\/)/i.test(src)) { e.src = src; e.loading = "lazy"; }
      keep(node, e);
      to.append(e);
    }
  };

  const title = article.querySelector("h1");
  if (data.project) {
    const p = data.project;
    const box = make("aside", "", null, {className: "wiki-box", ariaLabel: "About this project"});
    make("strong", title?.firstChild?.textContent || "", box);
    const list = make("dl", "", box);
    const row = (name) => { make("dt", name, list); return make("dd", "", list); };
    if (p.repo) outside(p.repo, p.repo.replace(/^https:\/\/(github\.com\/)?/, ""), row("Repository"));
    if (p.folder) {
      const cell = row("Folder");
      make("code", p.folder, cell);
      if (p.here) {
        const show = make("button", "Show in Finder", cell, {type: "button"});
        show.addEventListener("click", () => post("/reveal", {page}, show));
      } else make("span", " not on this computer", cell, {className: "wiki-quiet"});
    }
    if (p.changed) { const cell = row("Last change"); cell.append(p.changed); make("span", p.subject, cell, {className: "wiki-quiet"}); }
    if (p.command) make("code", p.command, row("Command"));
    if (p.ideas.length) { const ul = make("ul", "", row("Ideas it uses")); for (const i of p.ideas) make("a", i.title, make("li", "", ul), {href: at(i.page)}); }
    if (list.children.length) title?.after(box);

    if (p.stale) {
      const note = make("p", "The README changed after this overview was written. ", null, {className: "wiki-note"});
      const again = make("button", "Refresh the overview", note, {type: "button", title: "One request to Claude, usually a few cents"});
      again.addEventListener("click", () => post("/adopt", {folder: p.folder}, again));
      (document.getElementById("overview") || box).after(note);
    }
    if (p.readme) {
      make("h2", "README", article, {id: "readme"});
      make("p", `Shown from ${p.folder}, as it is now.`, article, {className: "wiki-quiet"});
      const readme = make("section", "", article, {className: "wiki-readme"});
      keep(new DOMParser().parseFromString(p.readme, "text/html").body, readme);
    }
  }

  const spot = document.getElementById("project-list");
  if (spot && data.projects) {
    spot.replaceChildren();
    const letters = make("p", "", spot, {className: "wiki-letters"});
    let letter = "", list;
    for (const p of data.projects) {
      const first = p.title[0].toUpperCase();
      if (first !== letter) {
        letter = first;
        make("a", letter, letters, {href: "#letter-" + letter});
        make("h2", letter, spot, {id: "letter-" + letter});
        list = make("ul", "", spot, {className: "wiki-list"});
      }
      const item = make("li", "", list);
      make("a", p.title, item, {href: at(p.page)});
      item.append(" " + p.summary);
      const more = [p.changed && `Last change ${p.changed}`, p.stale && "README changed since its overview"].filter(Boolean).join(" · ");
      if (more) make("span", more, item, {className: "wiki-quiet"});
    }
    make("h2", "Not in the wiki yet", spot, {id: "waiting"});
    make("p", data.waiting.length
      ? `Found in ${data.places.join(" and ")}. Adopting one asks Claude for a short overview of its README, usually a few cents.`
      : `Every project found in ${data.places.join(" and ") || "no folder"} has a page.`, spot);
    const table = data.waiting.length && make("tbody", "", make("table", "", spot));
    for (const w of data.waiting) {
      const row = make("tr", "", table);
      const name = make("td", "", row);
      make("strong", w.name, name);
      make("span", w.folder, name, {className: "wiki-quiet"});
      make("td", w.changed, row);
      const button = make("button", "Adopt", make("td", "", row), {type: "button", ariaLabel: `Adopt ${w.name}`});
      button.addEventListener("click", () => post("/adopt", {folder: w.folder}, button));
    }
  }

  if (data.links.length && page !== "README.md") {
    make("h2", "What links here", article, {id: "what-links-here"});
    const list = make("ul", "", article);
    for (const l of data.links) make("a", l.title, make("li", "", list), {href: at(l.page)});
  }
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
})();
