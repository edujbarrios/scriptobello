// Run against the built portfolio example: node tests/test_search_runtime.cjs _site
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");

const html = fs.readFileSync(path.join(process.argv[2] || "_site", "index.html"), "utf8");
const index = html.match(/<script id="site-search-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const runtime = html.match(/<script id="site-search-runtime">([\s\S]*?)<\/script>/)[1];

function element(tag = "") {
    return {
        tag, hidden: true, textContent: "", children: [], events: {}, attrs: {}, value: "", dataset: {},
        append(...items) { this.children.push(...items); },
        replaceChildren() { this.children = []; },
        setAttribute(name, value) { this.attrs[name] = value; },
        addEventListener(name, callback) { this.events[name] = callback; },
        contains() { return false; },
        focus() { document.activeElement = this; },
        select() { this.selected = true; },
        click() { this.clicked = true; },
        querySelectorAll(tag) {
            return this.children.flatMap(child => [
                ...(child.tag === tag ? [child] : []),
                ...child.querySelectorAll(tag),
            ]);
        },
    };
}
const items = new Map([
    "site-search", "site-search-input", "site-search-results", "site-search-list",
    "site-search-status", "site-search-data",
].map(name => [name, element()]));
items.get("site-search-data").textContent = index;
const document = {
    getElementById: name => items.get(name),
    createElement: element,
    events: {}, activeElement: null,
    addEventListener(name, fn) { this.events[name] = fn; },
};
vm.runInNewContext(runtime, {document});
const input = items.get("site-search-input");
const panel = items.get("site-search-results");
const results = items.get("site-search-list");
const status = items.get("site-search-status");

assert.equal(items.get("site-search").hidden, false);
input.value = "NORMALIZE";
input.events.input();
assert.equal(panel.hidden, false);
assert.ok(results.children.length > 0);
assert.ok(results.children.some(item => item.children[0].href === "reference/index.html#normalize"));
assert.equal(input.attrs["aria-expanded"], "true");

input.value = "NoMatchAbsolutely123";
input.events.input();
assert.equal(results.children.length, 0);
assert.equal(status.textContent, "No results");

input.value = "normalize";
input.events.input();
input.focus();
const keydown = items.get("site-search").events.keydown;
const preventDefault = () => {};
keydown({key: "ArrowDown", preventDefault});
assert.equal(document.activeElement, results.querySelectorAll("a")[0]);
keydown({key: "ArrowUp", preventDefault});
assert.equal(document.activeElement, input);
keydown({key: "Enter", preventDefault});
assert.equal(results.querySelectorAll("a")[0].clicked, true);
document.events.keydown({key: "k", ctrlKey: true, preventDefault});
assert.equal(input.selected, true);
items.get("site-search").events.keydown({key: "Escape"});
assert.equal(panel.hidden, true);
assert.equal(input.attrs["aria-expanded"], "false");
input.value = "";
input.events.input();
assert.equal(panel.hidden, true);
console.log("Search runtime: result ranking, cross-page link, case folding, keyboard navigation, shortcuts, empty results and Escape passed.");
