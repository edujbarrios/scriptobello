"""Progressive enhancement for code examples."""

from html import escape

from .i18n import translate
from .highlight import language_label


def _copy_controls(locale: str, label: str, interactive: bool) -> tuple[str, str]:
    tr = lambda message: escape(translate(locale, message), quote=True)
    button = (
        f'<button type="button" class="copy-code" data-copied="{tr("Copied!")}" '
        f'data-manual="{tr("Code selected. Use your keyboard to copy.")}" hidden>'
        f'{tr(label)}</button>'
    ) if interactive else ""
    status = '<span class="sr-only copy-status" role="status"></span>' if interactive else ""
    return button, status


def hero_command(command: str, locale: str, *, interactive: bool) -> str:
    """Display literal command text without interpreting or running it."""
    button, status = _copy_controls(locale, "Copy command", interactive)
    return (f'<div class="hero-command"><code dir="ltr">{escape(command)}</code>'
            f'{button}{status}</div>')


def code_block(source_html: str, language: str, locale: str, filename: str = "", *, interactive: bool = True) -> str:
    tr = lambda message: escape(translate(locale, message), quote=True)
    attr = f' class="language-{escape(language, quote=True)}"' if language else ""
    file_label = f' <span class="code-filename">{escape(filename)}</span>' if filename else ""
    scroll_label = translate(locale, "{language} code").format(language=translate(locale, language_label(language)))
    if filename:
        scroll_label += ": " + filename
    scroll_label = escape(scroll_label, quote=True)
    button, status = _copy_controls(locale, "Copy code", interactive)
    wrap = (f'<button type="button" class="wrap-code" aria-pressed="false" hidden>'
            f'{tr("Wrap lines")}</button>') if interactive else ""
    return (
        '<div class="code-block"><div class="code-toolbar">'
        f'<div class="code-title"><span class="code-language">{tr(language_label(language))}</span>{file_label}</div>'
        f'<div class="code-actions">{wrap}{button}</div></div><pre tabindex="0" role="region" aria-label="{scroll_label}"><code{attr}>{source_html}</code></pre>{status}</div>'
    )


COPY_JS = """
(() => {
    function updateWrap(pre) {
        const toggle = pre.parentElement.querySelector(".wrap-code");
        toggle.hidden = !pre.classList.contains("wrapped") && pre.scrollWidth <= pre.clientWidth;
    }
    const observer = typeof ResizeObserver === "function"
        ? new ResizeObserver(entries => entries.forEach(entry => updateWrap(entry.target)))
        : null;
    for (const toggle of document.querySelectorAll(".wrap-code")) {
        const pre = toggle.closest(".code-block").querySelector("pre");
        toggle.addEventListener("click", () => {
            const wrapped = pre.classList.toggle("wrapped");
            toggle.setAttribute("aria-pressed", String(wrapped));
            if (!wrapped && pre.scrollWidth <= pre.clientWidth) pre.focus();
            updateWrap(pre);
        });
        if (observer) {
            observer.observe(pre);
            updateWrap(pre);
        } else {
            toggle.hidden = false;
        }
    }
    for (const block of document.querySelectorAll(".code-block, .hero-command")) {
        const button = block.querySelector(".copy-code");
        const code = block.querySelector("code");
        const status = block.querySelector(".copy-status");
        const label = button.textContent;
        let timer;
        button.addEventListener("click", async () => {
            window.clearTimeout(timer);
            delete button.dataset.success;
            try {
                await navigator.clipboard.writeText(code.textContent);
                button.dataset.success = "true";
                button.textContent = button.dataset.copied;
                status.textContent = button.dataset.copied;
            } catch (error) {
                // In insecure contexts or if permission is denied, select the
                // exact source and let the visitor copy it manually.
                const range = document.createRange();
                range.selectNodeContents(code);
                const selection = window.getSelection();
                if (selection) {
                    selection.removeAllRanges();
                    selection.addRange(range);
                }
                button.textContent = button.dataset.manual;
                status.textContent = button.dataset.manual;
            }
            timer = window.setTimeout(() => {
                delete button.dataset.success;
                button.textContent = label;
                status.textContent = "";
            }, 2500);
        });
        button.hidden = false;
    }
})();
"""


# Tab content remains visible and readable if JavaScript is unavailable.
TABS_JS = """
(() => {
    const groups = [];
    for (const group of document.querySelectorAll(".tabs")) {
        const list = group.querySelector(":scope > .tab-list");
        const tabs = Array.from(list.children);
        const panels = Array.from(group.querySelectorAll(":scope > .tab-panel"));
        if (!tabs.length || tabs.length !== panels.length) continue;
        function select(index, focus = false) {
            tabs.forEach((tab, i) => {
                const active = i === index;
                tab.setAttribute("aria-selected", String(active));
                tab.tabIndex = active ? 0 : -1;
                panels[i].hidden = !active;
            });
            if (focus) tabs[index].focus();
        }
        list.setAttribute("role", "tablist");
        tabs.forEach((tab, i) => {
            tab.setAttribute("role", "tab");
            panels[i].setAttribute("role", "tabpanel");
            panels[i].setAttribute("aria-labelledby", tab.id);
            panels[i].tabIndex = 0;
            panels[i].querySelector(":scope > .tab-title").hidden = true;
            tab.addEventListener("click", () => select(i));
            tab.addEventListener("keydown", event => {
                let index;
                if (event.key === "ArrowRight") index = (i + 1) % tabs.length;
                else if (event.key === "ArrowLeft") index = (i + tabs.length - 1) % tabs.length;
                else if (event.key === "Home") index = 0;
                else if (event.key === "End") index = tabs.length - 1;
                else return;
                event.preventDefault();
                select(index, true);
            });
        });
        select(0);
        list.hidden = false;
        group.classList.add("tabs-enhanced");
        groups.push({panels, select});
    }
    function revealAnchor() {
        let id;
        try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
        const target = id && document.getElementById(id);
        if (!target) return;
        let revealed = false;
        for (const {panels, select} of groups) {
            const index = panels.findIndex(panel => panel.contains(target));
            if (index >= 0 && panels[index].hidden) {
                select(index);
                revealed = true;
            }
        }
        // Open every enclosing disclosure, including those nested in a tab.
        // Native fragment scrolling alone does not reliably reveal this combination.
        for (let details = target.closest("details"); details; details = details.parentElement.closest("details")) {
            if (!details.open) {
                details.open = true;
                revealed = true;
            }
        }
        if (revealed) target.scrollIntoView();
    }
    window.addEventListener("hashchange", revealAnchor);
    // A link to the current hash does not emit hashchange. The reader may
    // have switched tabs or closed a disclosure since first visiting it.
    document.addEventListener("click", event => {
        if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey ||
            event.shiftKey || event.altKey || !(event.target instanceof Element)) return;
        const link = event.target.closest("a[href]");
        if (!link || link.hasAttribute("download") || (link.target && link.target !== "_self")) return;
        const url = new URL(link.href, location.href);
        if (url.origin === location.origin && url.pathname === location.pathname &&
            url.search === location.search && url.hash && url.hash === location.hash) revealAnchor();
    });
    revealAnchor();
})();
"""


FAQ_JS = """
(() => {
    for (const button of document.querySelectorAll(".faq-toggle")) {
        const list = document.getElementById(button.getAttribute("aria-controls"));
        const questions = Array.from(list.children);
        const allOpen = () => questions.every(question => question.open);
        function update() {
            button.textContent = allOpen() ? button.dataset.collapse : button.dataset.expand;
        }
        for (const question of questions) question.addEventListener("toggle", update);
        button.addEventListener("click", () => {
            const open = !allOpen();
            for (const question of questions) question.open = open;
            update();
        });
        update();
        button.hidden = false;
    }
})();
"""
