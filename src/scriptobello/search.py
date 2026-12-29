"""Client-side static search; no remote service or dependencies."""
import json
from html import escape

from .i18n import translate

from .navigation import page_url


def search_data(entries: list[dict], current: str) -> str:
    records = []
    for item in entries:
        url = page_url(current, item["path"])
        if item["anchor"]:
            url += "#" + item["anchor"]
        records.append({"url": url, "page": item["title"], "title": item["label"],
                        "excerpt": item["excerpt"], "terms": item["terms"]})
    # Script-data context: prevent any user text from closing the script element.
    return json.dumps(records, ensure_ascii=False).replace("<", "\\u003c")


def search_html(language: str) -> str:
    tr = lambda message: escape(translate(language, message), quote=True)
    return f"""
<div class="site-search" id="site-search" data-no-results="{tr("No results")}"
     data-result="{tr("result")}" data-results="{tr("results")}"
     data-limited="{tr("Showing {shown} of {total} results")}" hidden>
<label for="site-search-input" class="sr-only">{tr("Search this site")}</label>
<input id="site-search-input" type="search" autocomplete="off" placeholder="{tr("Search...")}" aria-controls="site-search-results" aria-expanded="false" aria-keyshortcuts="Control+k Meta+k">
<div class="search-panel" id="site-search-results" hidden>
<p id="site-search-status" role="status"></p><ul id="site-search-list"></ul>
</div></div>
"""


SEARCH_JS = """
(() => {
    const box = document.getElementById("site-search");
    const input = document.getElementById("site-search-input");
    const panel = document.getElementById("site-search-results");
    const list = document.getElementById("site-search-list");
    const status = document.getElementById("site-search-status");
    const labels = box.dataset || {};
    const entries = JSON.parse(document.getElementById("site-search-data").textContent);
    function normalize(value) {
        return value.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase();
    }
    function close() {
        panel.hidden = true;
        input.setAttribute("aria-expanded", "false");
    }
    function update() {
        const words = normalize(input.value).trim().split(/\\s+/).filter(Boolean);
        list.replaceChildren();
        if (!words.length) {
            close();
            return;
        }
        const matches = [];
        for (const entry of entries) {
            const title = normalize(entry.title);
            const page = normalize(entry.page);
            const text = normalize(entry.terms);
            if (!words.every(word => (title + " " + page + " " + text).includes(word))) continue;
            const score = words.reduce((n, word) => n + (title.includes(word) ? 5 : page.includes(word) ? 3 : 1), 0);
            matches.push({entry, score});
        }
        matches.sort((a, b) => b.score - a.score);
        const shown = matches.slice(0, 10);
        status.textContent = matches.length > shown.length
            ? (labels.limited || "Showing {shown} of {total} results").replace("{shown}", shown.length).replace("{total}", matches.length)
            : matches.length ? matches.length + " " + (matches.length === 1 ? labels.result || "result" : labels.results || "results") : labels.noResults || "No results";
        for (const {entry} of shown) {
            const item = document.createElement("li");
            const link = document.createElement("a");
            const title = document.createElement("strong");
            const meta = document.createElement("small");
            link.href = entry.url;
            title.textContent = entry.title;
            meta.textContent = entry.page + (entry.excerpt ? " · " + entry.excerpt : "");
            link.append(title, meta);
            item.append(link);
            list.append(item);
        }
        panel.hidden = false;
        input.setAttribute("aria-expanded", "true");
    }
    input.addEventListener("input", update);
    input.addEventListener("focus", () => { if (panel.hidden) update(); });
    input.addEventListener("click", () => { if (panel.hidden) update(); });
    box.addEventListener("keydown", event => {
        if (event.key === "Escape" && !panel.hidden) { event.preventDefault(); input.focus(); close(); return; }
        if (panel.hidden && event.key === "ArrowDown" && document.activeElement === input) update();
        if (panel.hidden) return;
        const links = Array.from(list.querySelectorAll("a"));
        if (!links.length) return;
        const active = links.indexOf(document.activeElement);
        if (event.key === "ArrowDown" || event.key === "ArrowUp") {
            event.preventDefault();
            const next = event.key === "ArrowDown" ? active + 1 : active < 0 ? links.length - 1 : active - 1;
            if (next < 0 && active === 0) input.focus();
            else links[(next + links.length) % links.length].focus();
        } else if (event.key === "Enter" && document.activeElement === input) {
            event.preventDefault();
            links[0].click();
        }
    });
    document.addEventListener("keydown", event => {
        if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "k") {
            event.preventDefault();
            input.focus();
            input.select();
            if (panel.hidden) update();
        }
    });
    box.addEventListener("focusout", event => {
        if (event.relatedTarget && !box.contains(event.relatedTarget)) close();
    });
    document.addEventListener("click", event => {
        if (!box.contains(event.target)) close();
    });
    box.hidden = false;
})();
"""
