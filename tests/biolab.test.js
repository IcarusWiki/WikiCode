// Run with: node --test tests/biolab.test.js (tests/test_biolab_script.py does it too)
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const lab = require('../gadgets/bioLab.js');

const EFFECTS = {
    'Melee_+': { plus: '+{0} Melee Damage', minus: '-{0} Melee Damage' },
    'Melee_+%': { plus: '+{0}% Melee Damage', minus: '-{0}% Melee Damage' },
    'Reload_+%': { plus: '+{0}% Reload Speed', minus: '-{0}% Reload Speed' },
    'Rate_+%': { plus: '+{0}% Rate of Fire', minus: '-{0}% Rate of Fire' },
    'Fire_+%': { plus: '+{0}% Fire Damage', minus: '-{0}% Fire Damage' },
    'Fire_+': { plus: '+{0} Fire Damage', minus: '-{0} Fire Damage' },
    'Weight_+': { plus: '+{0}g Item Weight', minus: '-{0}g Item Weight' },
    'Crit_+%': { plus: '+{0}% Critical Damage', minus: '-{0}% Critical Damage' },
    'Radius_+': { plus: '{0}m Radius', minus: '', factor: 0.01 },
    'Slam_?': { plus: 'Heavy Slam', minus: '' }
};
const up = (effects, amount) => ({ cost: [['Biomass', amount || 20]], effects });
const WEAPON = {
    stats: [
        { label: 'Health', kind: 'number', base: 25000 },
        { label: 'Melee Damage', kind: 'number', base: 130, flat: 'Melee_+', percent: 'Melee_+%' },
        { label: 'Fire Damage', kind: 'number', base: 0, flat: 'Fire_+', percent: 'Fire_+%' },
        { label: 'Rate of Fire', kind: 'per minute', base: 80, percent: 'Rate_+%' },
        { label: 'Reload Speed', kind: 'seconds', base: 3, divide: 'Reload_+%' },
        { label: 'Item Weight', kind: 'weight', base: 12000, flat: 'Weight_+' }
    ],
    effects: [['Slam_?', 1], ['Crit_+%', 25]],
    slots: [
        [up([['Melee_+', 50]]), up([['Crit_+%', 50]], 30)],
        [up([['Melee_+%', 35], ['Reload_+%', 25], ['Rate_+%', 33]]), up([['Fire_+%', 20]]), up([['Reload_+%', -100]])],
        [up([['Crit_+%', -25]]), up([['Fire_+', 25], ['Weight_+', -5000]])]
    ]
};
const effects = () => lab.readEffects(JSON.stringify({ effects: EFFECTS }));
const weapon = () => lab.readWeapon(JSON.stringify(WEAPON), effects());
const shown = (picks) => {
    const result = lab.calculate(weapon(), effects(), picks);
    return { stats: Object.fromEntries(result.stats.map((s) => [s.label, s.text])), lines: result.lines.map((l) => l.text), cost: result.cost };
};
const NONE = [-1, -1, -1];

test('without upgrades it shows the base stats', () => {
    assert.deepStrictEqual(shown(NONE), {
        stats: { Health: '25,000', 'Melee Damage': '130', 'Rate of Fire': '80 per minute', 'Reload Speed': '3 seconds', 'Item Weight': '12 kg' },
        lines: ['Heavy Slam', '+25% Critical Damage'],
        cost: [['Biomass', 0]]
    });
});

test('calculates like the game: (130 + 50) x 1.35, 80 x 1.33, 3 / 1.25', () => {
    const { stats, cost } = shown([0, 0, -1]);
    assert.equal(stats['Melee Damage'], '243');
    assert.equal(stats['Rate of Fire'], '106 per minute');
    assert.equal(stats['Reload Speed'], '2.4 seconds');
    assert.deepStrictEqual(cost, [['Biomass', 40]]);
});

test('adds the same effect from the weapon and several upgrades', () => {
    assert.ok(shown([1, -1, -1]).lines.includes('+75% Critical Damage'));
    assert.deepStrictEqual(shown([-1, -1, 0]).lines, ['Heavy Slam']);
});

test('an effect that no stat can use stays a line', () => {
    assert.ok(shown([-1, 1, -1]).lines.includes('+20% Fire Damage'));
    const both = shown([-1, 1, 1]);
    assert.equal(both.stats['Fire Damage'], '30');
    assert.ok(!both.lines.some((line) => line.includes('Fire Damage')));
    assert.equal(both.stats['Item Weight'], '7 kg');
});

test('a reload time that cannot be calculated stays a line', () => {
    const { stats, lines } = shown([-1, 2, -1]);
    assert.ok(!('Reload Speed' in stats));
    assert.ok(lines.includes('-100% Reload Speed'));
});

test('writes effects with the wording for their sign and unit', () => {
    const e = effects();
    assert.equal(lab.effectText(e['Crit_+%'], -5), '-5% Critical Damage');
    assert.equal(lab.effectText(e['Radius_+'], 250), '2.5m Radius');
    assert.equal(lab.effectText(e['Radius_+'], -250), '-2.5m Radius');
    assert.equal(lab.effectText({ plus: '+{0}% Aim', minus: '', factor: 1 }, -5), '-5% Aim');
    assert.equal(lab.effectText({ plus: '{0} Degrees', minus: 'This should not be a negative value.', factor: 1 }, -5), '-5 Degrees');
    assert.equal(lab.effectText({ plus: '+{0} $& $1', minus: '', factor: 1 }, 1234567), '+1,234,567 $& $1');
});

test('writes a negative effect without a number, or without a sign of its own', () => {
    assert.equal(lab.effectText({ plus: 'Weak Point Damage Enabled', minus: 'No Weak Point Damage', factor: 1 }, -1), 'No Weak Point Damage');
    assert.equal(lab.effectText({ plus: 'Weak Point Damage Enabled', minus: 'This should not be a negative value.', factor: 1 }, -1), 'Weak Point Damage Enabled');
    assert.equal(lab.effectText({ plus: '{0}% Screenshake', minus: '{0}% Screenshake', factor: 1 }, -75), '-75% Screenshake');
});

test('an effect with a limit stops there, as penetration does in the game', () => {
    const e = lab.readEffects(JSON.stringify({ effects: { Pierce: { plus: '{0}% Penetration', minus: '', max: 100 } } }));
    const w = lab.readWeapon(JSON.stringify({ stats: [], effects: [['Pierce', 50]], slots: [[up([['Pierce', 100]])]] }), e);
    assert.deepStrictEqual([-1, 0].map((pick) => lab.calculate(w, e, [pick]).lines[0].text), ['50% Penetration', '100% Penetration']);
    assert.equal(lab.readEffects('{"effects":{"a":{"plus":"x","minus":"","max":"5"}}}'), null);
});

const box = (left, top, width, height) => ({ left, top, width, height });
const STAGE = box(0, 0, 480, 320), MENU = { width: 214, height: 58 };
const place = (button, others, left) => lab.placeMenu(MENU, button, others, STAGE, left);
const covers = (at, other) => at.left < other.left + other.width && at.left + MENU.width > other.left && at.top < other.top + other.height && at.top + MENU.height > other.top;

test('a menu opens beside its button, on the side it belongs to', () => {
    assert.deepStrictEqual(place(box(100, 140, 40, 40), []), { left: 150, top: 131 });
    assert.deepStrictEqual(place(box(400, 140, 40, 40), [], true), { left: 176, top: 131 });
});

test('a menu goes elsewhere when another slot is in the way', () => {
    // The Frontier Revolver next to the ads: cylinder and barrel
    const button = box(183, 45, 40, 40), barrel = box(320, 50, 40, 40);
    const at = place(button, [barrel]);
    assert.ok(!covers(at, barrel) && !covers(at, button), JSON.stringify(at));
    assert.ok(at.left >= 0 && at.top >= 0 && at.left + MENU.width <= 480 && at.top + MENU.height <= 320, JSON.stringify(at));
});

test('a menu without any free place stays inside and off its own button', () => {
    const button = box(220, 140, 40, 40);
    const at = place(button, [box(0, 0, 480, 130), box(0, 190, 480, 130)]);
    assert.ok(!covers(at, button) && at.left >= 0 && at.left + MENU.width <= 480, JSON.stringify(at));
});

test('two negative parts never make a positive stat', () => {
    const w = lab.readWeapon(JSON.stringify({ ...WEAPON, effects: [['Melee_+', -200], ['Melee_+%', -150]] }), effects());
    assert.equal(lab.calculate(w, effects(), NONE).stats.find((s) => s.label === 'Melee Damage').text, '0');
});

test('trying another upgrade of the same slot compares with the picked one', () => {
    const rows = lab.compare(lab.calculate(weapon(), effects(), [0, -1, -1]), lab.calculate(weapon(), effects(), [1, -1, -1]));
    assert.deepStrictEqual(rows.stats.find((r) => r.label === 'Melee Damage'), { label: 'Melee Damage', before: '180', after: '130', changed: true });
    assert.deepStrictEqual(rows.lines.slice(1), [{ text: '+25% Critical Damage', change: 'removed' }, { text: '+75% Critical Damage', change: 'added' }]);
});

test('refuses two stats with one label and too many currencies', () => {
    assert.equal(lab.readWeapon(JSON.stringify({ ...WEAPON, stats: [WEAPON.stats[0], WEAPON.stats[0]] }), effects()), null);
    const slots = [[{ cost: Array.from({ length: 11 }, (_, i) => ['c' + i, 1]), effects: [] }]];
    assert.equal(lab.readWeapon(JSON.stringify({ ...WEAPON, slots }), effects()), null);
});

test('comparing marks what changes', () => {
    const before = lab.calculate(weapon(), effects(), NONE);
    const after = lab.calculate(weapon(), effects(), [1, -1, 1]);
    const rows = lab.compare(before, after);
    assert.deepStrictEqual(rows.stats.find((r) => r.label === 'Fire Damage'), { label: 'Fire Damage', before: '-', after: '25', changed: true });
    assert.deepStrictEqual(rows.stats.find((r) => r.label === 'Item Weight'), { label: 'Item Weight', before: '12 kg', after: '7 kg', changed: true });
    assert.equal(rows.stats.find((r) => r.label === 'Health').changed, false);
    assert.deepStrictEqual(rows.lines, [
        { text: 'Heavy Slam', change: '' }, { text: '+25% Critical Damage', change: 'removed' }, { text: '+75% Critical Damage', change: 'added' }
    ]);
});

test('comparing lists a stat that disappears', () => {
    const rows = lab.compare(lab.calculate(weapon(), effects(), [-1, -1, 1]), lab.calculate(weapon(), effects(), NONE));
    assert.deepStrictEqual(rows.stats.find((r) => r.label === 'Fire Damage'), { label: 'Fire Damage', before: '25', after: '-', changed: true });
});

test('special names are only names', () => {
    const e = lab.readEffects('{"effects":{"__proto__":{"plus":"a","minus":""},"constructor":{"plus":"b","minus":""}}}');
    assert.deepStrictEqual(Object.keys(e).sort(), ['__proto__', 'constructor']);
    assert.equal({}.plus, undefined);
    // Named by the weapon but not listed
    for (const name of ['toString', '__proto__', 'hasOwnProperty']) {
        assert.equal(lab.readWeapon(JSON.stringify({ ...WEAPON, effects: [[name, 1]] }), effects()), null);
    }
    const w = lab.readWeapon(JSON.stringify({ stats: [], effects: [['__proto__', 5]], slots: [[{ cost: [['__proto__', 5]], effects: [['constructor', 1]] }]] }), e);
    const result = lab.calculate(w, e, [0]);
    assert.deepStrictEqual(result.lines.map((l) => l.text), ['a', 'b']);
    assert.deepStrictEqual(result.cost, [['__proto__', 5]]);
});

test('refuses broken data without an error', () => {
    const bad = (change) => { const w = JSON.parse(JSON.stringify(WEAPON)); change(w); return lab.readWeapon(JSON.stringify(w), effects()); };
    assert.ok(bad(() => {}));
    const changes = [
        (w) => { delete w.stats; }, (w) => { w.stats = {}; }, (w) => { w.stats[0] = null; }, (w) => { w.stats[0].base = '5'; }, (w) => { w.stats[0].base = 1e300; },
        (w) => { w.stats[0].kind = 'html'; }, (w) => { w.stats[0].label = 5; }, (w) => { w.stats[0].label = 'x'.repeat(1000); }, (w) => { w.stats[1].flat = {}; },
        (w) => { w.effects = [['Crit_+%']]; }, (w) => { w.effects = [['Crit_+%', null]]; }, (w) => { w.effects = [['Unknown', 1]]; }, (w) => { w.effects = 'x'; },
        (w) => { w.slots = []; }, (w) => { w.slots = [[]]; }, (w) => { w.slots[0][0].cost = null; }, (w) => { w.slots[0][0].cost = [[1, 2]]; },
        (w) => { w.slots[0][0] = 5; }, (w) => { w.slots = new Array(100).fill(w.slots[0]); }, (w) => { w.slots[0] = new Array(100).fill(w.slots[0][0]); },
        (w) => { w.slots[0][0].effects = new Array(1000).fill(['Crit_+%', 1]); }, (w) => { w.stats = new Array(1000).fill(w.stats[0]); }
    ];
    changes.forEach((change, i) => assert.equal(bad(change), null, 'change ' + i));
    for (const text of [null, '', '{', 'null', '[]', '5', '{"effects":[]}', '{"effects":{"a":5}}', '{"effects":{"a":{"plus":5}}}', '{"effects":{"a":{"plus":"","minus":""}}}',
        '{"effects":{"a":{"plus":"x","minus":"","factor":"2"}}}', '{"effects":{"a":{"plus":"{0}{0}{0}{0}","minus":""}}}', '{"effects":{"a":{"plus":"x","minus":"{0}{0}{0}{0}"}}}', ' '.repeat(1e6)]) {
        assert.equal(lab.readEffects(text), null, String(text).slice(0, 40));
    }
    assert.equal(lab.readWeapon('{', effects()), null);
});
