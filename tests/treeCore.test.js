// Tests for the part of gadgets/treeCore.js that needs no browser. Run: node --test tests/treeCore.test.js

const test = require('node:test');
const assert = require('node:assert');
const tree = require('../gadgets/treeCore.js');

test('a real list is kept as it is', () => {
    assert.deepStrictEqual(tree.tipList(['+5%', '+10%'], 50), ['+5%', '+10%']);
});

test('an object that only claims a length gives no rows', () => {
    // Anyone can write this in a page; the hover box once made a row for each claimed one
    assert.deepStrictEqual(tree.tipList(JSON.parse('{"length":1000000000}'), 50), []);
});

test('texts and missing values give no rows', () => {
    for (const value of ['abc', 12, true, null, undefined]) {
        assert.deepStrictEqual(tree.tipList(value, 50), []);
    }
});

test('a long list is cut at the limit', () => {
    assert.strictEqual(tree.tipList(new Array(1000).fill('x'), 50).length, 50);
});
