"""Progressive enhancement for code examples."""

from html import escape

from .i18n import translate
from .highlight import language_label


def code_block(source_html: str, language: str, locale: str) -> str:
    tr = lambda message: escape(translate(locale, message), quote=True)
    attr = f' class="language-{escape(language, quote=True)}"' if language else ""
    return (
        '<div class="code-block"><div class="code-toolbar">'
        f'<span class="code-language">{tr(language_label(language))}</span>'
        f'<button type="button" class="copy-code" data-copied="{tr("Copied!")}" '
        f'data-manual="{tr("Code selected. Use your keyboard to copy.")}" hidden>'
        f'{tr("Copy code")}</button></div>'
        f'<pre><code{attr}>{source_html}</code></pre>'
        '<span class="sr-only copy-status" role="status"></span></div>'
    )


COPY_JS = """
(() => {
    for (const block of document.querySelectorAll(".code-block")) {
        const button = block.querySelector(".copy-code");
        const code = block.querySelector("code");
        const status = block.querySelector(".copy-status");
        const label = button.textContent;
        let timer;
        button.addEventListener("click", async () => {
            window.clearTimeout(timer);
            try {
                await navigator.clipboard.writeText(code.textContent);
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
                button.textContent = label;
                status.textContent = "";
            }, 2500);
        });
        button.hidden = false;
    }
})();
"""
