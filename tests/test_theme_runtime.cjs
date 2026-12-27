// Optional dependency-free JavaScript smoke test (requires Node).
// Run after building the demonstration: node tests/test_theme_runtime.cjs _site
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");

const site = process.argv[2] || "_site";
const stored = new Map();
const localStorage = {
    getItem: key => stored.get(key) ?? null,
    setItem: (key, value) => stored.set(key, value),
};

function page(file, storage = localStorage) {
    const html = fs.readFileSync(path.join(site, file), "utf8");
    const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(match => match[1]);
    const root = {dataset: {theme: "dark", themeKey: "ScriptoBello"}};
    const icon = {}, label = {};
    let click, ariaLabel;
    const toggle = {
        hidden: true,
        querySelector: selector => selector === "[data-theme-icon]" ? icon : label,
        setAttribute: (name, value) => { if (name === "aria-label") ariaLabel = value; },
        addEventListener: (event, fn) => { if (event === "click") click = fn; },
    };
    const document = {documentElement: root, getElementById: () => toggle};
    const context = vm.createContext({document, localStorage: storage});
    assert.equal(scripts.length, 2);
    scripts.forEach(script => vm.runInContext(script, context));
    assert.equal(toggle.hidden, false);
    return {root, label, click: () => click(), get ariaLabel() { return ariaLabel; }};
}

const home = page("index.html");
assert.equal(home.root.dataset.theme, "dark");
assert.equal(home.ariaLabel, "Switch to light mode");
home.click();
assert.equal(home.root.dataset.theme, "light");
assert.equal(home.label.textContent, "Dark mode");

const reference = page("reference/index.html");
assert.equal(reference.root.dataset.theme, "light");
reference.click();
assert.equal(reference.root.dataset.theme, "dark");
assert.equal(page("index.html").root.dataset.theme, "dark");

const restricted = page("index.html", {
    getItem() { throw Error("Storage unavailable"); },
    setItem() { throw Error("Storage unavailable"); },
});
assert.equal(restricted.root.dataset.theme, "dark");
restricted.click();
assert.equal(restricted.root.dataset.theme, "light");
console.log("Theme runtime: dark default, toggle, cross-page persistence and storage-disabled fallback passed.");
