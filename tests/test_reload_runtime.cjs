// Feed the generated script with:
// python -c "from scriptobello.preview import _RELOAD_SCRIPT; print(_RELOAD_SCRIPT.replace('__REVISION__', '1'))" | node tests/test_reload_runtime.cjs
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");

const source = fs.readFileSync(0, "utf8");
const events = [];
let response = {revision: 1, error: ""};
let reloads = 0;
const children = [];
const document = {
    body: {append: item => children.push(item)},
    createElement() { return {style: {}, setAttribute() {}, hidden: false, textContent: ""}; },
};
const window = {
    location: {reload: () => { reloads += 1; }},
    setTimeout: fn => events.push(fn),
};
const fetch = async () => ({ok: true, json: async () => response});
vm.runInNewContext(source, {document, window, fetch});

(async () => {
    await events.shift()();
    assert.equal(reloads, 0);
    response = {revision: 1, error: "Build failed"};
    await events.shift()();
    assert.equal(children.length, 1);
    assert.equal(children[0].textContent, "Build failed");
    response = {revision: 1, error: ""};
    await events.shift()();
    assert.equal(children[0].hidden, true);
    response = {revision: 2, error: ""};
    await events.shift()();
    assert.equal(reloads, 1);
    console.log("Reload runtime: errors, recovery and page reload on revision change passed.");
})().catch(error => { console.error(error); process.exitCode = 1; });
