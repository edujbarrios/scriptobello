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
<button type="button" class="search-more" aria-controls="site-search-list" hidden>{tr("Show more results")}</button>
</div></div>
"""


SEARCH_JS = """
(() => {
    const box = document.getElementById("site-search");
    const input = document.getElementById("site-search-input");
    const panel = document.getElementById("site-search-results");
    const list = document.getElementById("site-search-list");
    const status = document.getElementById("site-search-status");
    const more = panel.querySelector(".search-more");
    let matches = [];
    let words = [];
    const labels = box.dataset || {};
    const entries = JSON.parse(document.getElementById("site-search-data").textContent).map(entry => ({
        entry, title: normalize(entry.title), page: normalize(entry.page), text: normalize(entry.terms)
    }));
    function normalize(value) {
        return value.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase().replace(/\\s+/g, " ").trim();
    }
    function appendMatches(element, value, words) {
        // Use text nodes rather than HTML so author content stays inert.
        for (const token of value.split(/(\\s+)/)) {
            if (token && words.some(word => normalize(token).includes(word))) {
                const mark = document.createElement("mark");
                mark.textContent = token;
                element.append(mark);
            } else {
                element.append(document.createTextNode(token));
            }
        }
    }
    function excerptFor(entry, words) {
        if (words.some(word => normalize(entry.excerpt).includes(word))) return entry.excerpt;
        // A hit may lie beyond the default 240-character excerpt.
        for (const match of entry.terms.matchAll(/\\S+/g)) {
            const token = normalize(match[0]);
            const positions = words.map(word => token.indexOf(word)).filter(index => index >= 0);
            if (!positions.length) continue;
            const hit = match.index + Math.min(...positions);
            const start = Math.max(0, hit - 80);
            const end = Math.min(entry.terms.length, start + 240);
            return (start ? "…" : "") + entry.terms.slice(start, end).trim() + (end < entry.terms.length ? "…" : "");
        }
        return entry.excerpt;
    }
    function close() {
        panel.hidden = true;
        input.setAttribute("aria-expanded", "false");
    }
    function update() {
        const query = normalize(input.value);
        words = [...new Set(query.split(" ").filter(Boolean))];
        list.replaceChildren();
        panel.scrollTop = 0;
        more.hidden = true;
        if (!words.length) {
            close();
            return;
        }
        matches = [];
        for (const {entry, title, page, text} of entries) {
            if (!words.every(word => (title + " " + page + " " + text).includes(word))) continue;
            const score = words.reduce((n, word) => n + (title.includes(word) ? 5 : page.includes(word) ? 3 : 1), 0);
            // Exact or contiguous heading matches outrank unordered body hits.
            const rank = title === query ? 5 : title.startsWith(query + " ") ? 4
                : title.includes(query) ? 3 : page === query ? 2 : page.includes(query) ? 1 : 0;
            matches.push({entry, score, rank});
        }
        matches.sort((a, b) => b.rank - a.rank || b.score - a.score);
        appendBatch();
        panel.hidden = false;
        input.setAttribute("aria-expanded", "true");
    }
    function appendBatch() {
        const start = list.childElementCount;
        const batch = matches.slice(start, start + 10);
        const count = start + batch.length;
        status.textContent = matches.length > count
            ? (labels.limited || "Showing {shown} of {total} results").replace("{shown}", count).replace("{total}", matches.length)
            : matches.length ? matches.length + " " + (matches.length === 1 ? labels.result || "result" : labels.results || "results") : labels.noResults || "No results";
        for (const {entry} of batch) {
            const item = document.createElement("li");
            const link = document.createElement("a");
            const title = document.createElement("strong");
            const meta = document.createElement("small");
            link.href = entry.url;
            appendMatches(title, entry.title, words);
            appendMatches(meta, entry.page, words);
            link.append(title, meta);
            const excerpt = excerptFor(entry, words);
            if (excerpt) {
                const snippet = document.createElement("span");
                snippet.className = "search-excerpt";
                appendMatches(snippet, excerpt, words);
                link.append(snippet);
            }
            item.append(link);
            list.append(item);
        }
        if (start && batch.length) list.children[start].querySelector("a").focus();
        more.hidden = count >= matches.length;
    }
    more.addEventListener("click", appendBatch);
    list.addEventListener("click", event => {
        if (event.target.closest("a")) close();
    });
    input.addEventListener("input", update);
    input.addEventListener("focus", () => { if (panel.hidden) update(); });
    input.addEventListener("click", () => { if (panel.hidden) update(); });
    box.addEventListener("keydown", event => {
        if (event.key === "Escape" && !panel.hidden) { event.preventDefault(); input.focus(); close(); return; }
        if (panel.hidden && event.key === "ArrowDown" && document.activeElement === input) update();
        if (panel.hidden) return;
        const links = Array.from(list.querySelectorAll("a"));
        if (!links.length) return;
        if (!more.hidden) links.push(more);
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
