// Tests for gadgets/druidTabberSync.js with a small stand-in for the page. Run: node --test tests/tabber_sync.test.js

const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const SCRIPT = fs.readFileSync(path.join(__dirname, '../gadgets/druidTabberSync.js'), 'utf8');

// A tab that counts its clicks. `link` is the address of the link around it, if any
function makeTab(key, { active = false, link = null } = {}) {
    return {
        clicks: 0,
        childNodes: [],
        classList: { contains: (name) => active && name === 'focused' },
        getAttribute: (name) => ({ 'data-druid-tab-key': key, title: key, 'aria-selected': String(active) })[name] || null,
        closest: (selector) => (selector === 'a[href]' && link !== null ? { getAttribute: () => link } : null),
        addEventListener() {},
        click() { this.clicks += 1; }
    };
}

// Run the script on a page with one infobox followed by one tabber
function openPage(infoboxTabs, tabberTabs) {
    const infobox = { nodeType: 1, querySelectorAll: () => infoboxTabs };
    infobox.matches = () => true;
    const tabber = {
        nodeType: 1,
        isConnected: true,
        previousElementSibling: infobox,
        closest: () => null,
        querySelectorAll: () => tabberTabs,
        getBoundingClientRect: () => ({ top: 0, bottom: 100 })
    };
    const content = {
        nodeType: 1,
        matches: () => false,
        querySelectorAll: (selector) => (selector === '.tabber' ? [tabber] : [infobox])
    };
    const window = { innerHeight: 500, scrollX: 0, scrollY: 0, scrollTo() {} };
    const mw = { hook: () => ({ add: (run) => run({ each: (step) => step.call(content) }) }) };
    vm.runInNewContext(SCRIPT, { window, mw, Node: { TEXT_NODE: 3 }, requestAnimationFrame() {} });
}

test('a tabber follows the open tab of its infobox', () => {
    const second = makeTab('B', { link: '#tabber-B' });
    openPage([makeTab('A'), makeTab('B', { active: true })], [makeTab('A', { active: true, link: '#tabber-A' }), second]);
    assert.strictEqual(second.clicks, 1);
});

test('a tabber tab inside a link to another address is never clicked', () => {
    for (const link of ['https://example.com/', '/wiki/Main_Page', '//example.com', '']) {
        const tab = makeTab('A', { link });
        openPage([makeTab('A', { active: true })], [tab]);
        assert.strictEqual(tab.clicks, 0, link);
    }
});

test('an infobox tab inside a link to another address is never clicked', () => {
    const tab = makeTab('A', { link: 'https://example.com/' });
    openPage([tab, makeTab('A', { active: true })], [makeTab('A', { active: true })]);
    assert.strictEqual(tab.clicks, 0);
});
