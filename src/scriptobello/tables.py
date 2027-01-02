"""Opt-in client-side exploration of already published, escaped table data."""
from html import escape


def table_parts(value, directive="table"):
    """Validate shared table syntax without reading the data or executing Python."""
    parts = [part.strip() for part in value.split("|")]
    if not 1 <= len(parts) <= 3 or not parts[0].isidentifier():
        raise ValueError(f"Table syntax: @{directive} records | Caption (optional) | Columns (optional)")
    caption = parts[1] if len(parts) >= 2 else ""
    selected = [column.strip() for column in parts[2].split(",")] if len(parts) == 3 else None
    if selected is not None and (not all(selected) or len(set(selected)) != len(selected)):
        raise ValueError("Table columns must be distinct, nonempty names")
    return parts[0], caption, selected


def explore_table(html, nav, caption):
    """Add controls that only become visible once enhancement succeeds."""
    tr = lambda message: escape(nav.tr(message), quote=True)
    label = nav.tr("Filter rows") + (": " + caption if caption else "")
    return (
        f'<div class="data-table" data-sort-label="{tr("Sort by {column}")}">'
        '<div class="data-table-toolbar" hidden>'
        f'<label>{tr("Filter rows")}<input type="search" class="data-table-filter" '
        f'aria-label="{escape(label, quote=True)}" placeholder="{tr("Search rows...")}"></label>'
        f'<button type="button" class="data-table-reset">{tr("Reset table")}</button>'
        f'<span class="data-table-count" role="status" data-template="{tr("Showing {shown} of {total} rows")}"></span>'
        f'</div>{html}</div>'
    )


TABLE_JS = r"""
(() => {
    const normalize = value => value.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
    let collator;
    try {
        collator = new Intl.Collator(document.documentElement.lang || undefined, {numeric: true, sensitivity: "base"});
    } catch (_) {
        collator = new Intl.Collator(undefined, {numeric: true, sensitivity: "base"});
    }
    const isNumber = value => /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(value) && Number.isFinite(Number(value));
    for (const group of document.querySelectorAll(".data-table")) {
        const toolbar = group.querySelector(".data-table-toolbar");
        const input = group.querySelector(".data-table-filter");
        const reset = group.querySelector(".data-table-reset");
        const status = group.querySelector(".data-table-count");
        const tbody = group.querySelector("tbody");
        const headers = Array.from(group.querySelectorAll("thead th"));
        const rows = Array.from(tbody.rows, (row, index) => {
            const cells = Array.from(row.cells, cell => cell.textContent.trim());
            return {row, index, cells, search: cells.map(normalize).join(" ")};
        });
        // Choose one comparison mode per column, not per pair. This keeps
        // sorting transitive for mixed text and numbers. Empty cells sort last.
        const numeric = headers.map((_, i) => rows.every(entry => !entry.cells[i] || isNumber(entry.cells[i])));
        let active = -1;
        let ascending = true;
        const indicators = [];
        function filter() {
            const tokens = normalize(input.value).trim().split(/\s+/).filter(Boolean);
            let shown = 0;
            for (const entry of rows) {
                entry.row.hidden = !tokens.every(token => entry.search.includes(token));
                if (!entry.row.hidden) shown++;
            }
            status.textContent = status.dataset.template.replace("{shown}", String(shown)).replace("{total}", String(rows.length));
        }
        function reorder() {
            const ordered = rows.slice();
            if (active >= 0) {
                ordered.sort((a, b) => {
                    const left = a.cells[active], right = b.cells[active];
                    if (!left || !right) return Number(!left) - Number(!right) || a.index - b.index;
                    const order = numeric[active] ? Number(left) - Number(right) : collator.compare(left, right);
                    return (ascending ? order : -order) || a.index - b.index;
                });
            }
            for (const entry of ordered) tbody.append(entry.row);
            headers.forEach((header, i) => {
                if (i === active) header.setAttribute("aria-sort", ascending ? "ascending" : "descending");
                else header.removeAttribute("aria-sort");
                indicators[i].textContent = i === active ? (ascending ? "↑" : "↓") : "↕";
            });
        }
        headers.forEach((header, i) => {
            const title = header.textContent;
            const button = document.createElement("button");
            button.type = "button";
            button.className = "data-table-sort";
            button.setAttribute("aria-label", group.dataset.sortLabel.replace("{column}", () => title));
            const label = document.createElement("span");
            label.textContent = title;
            const indicator = document.createElement("span");
            indicator.className = "data-table-sort-indicator";
            indicator.setAttribute("aria-hidden", "true");
            indicator.textContent = "↕";
            indicators.push(indicator);
            button.append(label, indicator);
            header.replaceChildren(button);
            button.addEventListener("click", () => {
                ascending = active === i ? !ascending : true;
                active = i;
                reorder();
            });
        });
        input.addEventListener("input", filter);
        reset.addEventListener("click", () => {
            input.value = "";
            active = -1;
            ascending = true;
            reorder();
            filter();
            input.focus();
        });
        filter();
        toolbar.hidden = false;
    }
})();
"""
