/*
 * Build planner for the Bio-Lab viewer of Module:BioLab. Published to MediaWiki:Gadgets/bioLab/main.js.
 *
 * Any editor can write the HTML that this script reads, and it runs with the reader's login. So everything read from the page is untrusted:
 * - text is only ever set as text, and pictures are copies of ones already on the page
 * - no HTML, link, address, style or class name is made from page data
 * - no requests, no storage, nothing on window
 */
(function () {
    'use strict';

    // -- Reading the data -------------------------------------------------
    // Real data stays far below these. Anything bigger is refused, so it can't freeze the page.
    var MAX = { json: 200000, text: 300, amount: 1e9, effects: 500, entries: 40, slots: 12, upgrades: 12, weapons: 50, viewers: 60 };
    var KINDS = ['number', 'per minute', 'seconds', 'weight'];

    function fail() {
        throw new Error('unexpected data');
    }

    function has(object, key) {
        return Object.prototype.hasOwnProperty.call(object, key);
    }

    function asObject(value) {
        return value && typeof value === 'object' && !Array.isArray(value) ? value : fail();
    }

    function asText(value, allowEmpty) {
        return typeof value === 'string' && value.length <= MAX.text && (allowEmpty || value) ? value : fail();
    }

    function asNumber(value) {
        return typeof value === 'number' && isFinite(value) && Math.abs(value) <= MAX.amount ? value : fail();
    }

    function asList(value, max, min) {
        return Array.isArray(value) && value.length <= max && value.length >= (min || 0) ? value : fail();
    }

    /** Runs a reader on JSON text. Returns null if the data isn't what Module:BioLab writes. */
    function read(json, reader) {
        if (typeof json !== 'string' || json.length > MAX.json) {
            return null;
        }
        try {
            return reader(asObject(JSON.parse(json)));
        } catch (e) {
            return null;
        }
    }

    function readEffects(json) {
        return read(json, function (data) {
            var source = asObject(data.effects);
            var names = asList(Object.keys(source), MAX.effects);
            var effects = Object.create(null); // no built-in names such as constructor
            names.forEach(function (name) {
                var row = asObject(source[name]);
                effects[asText(name)] = {
                    plus: asText(row.plus),
                    minus: asText(row.minus, true),
                    factor: row.factor === undefined ? 1 : asNumber(row.factor)
                };
            });
            return effects;
        });
    }

    function readWeapon(json, effects) {
        function pairs(list, check) {
            return asList(list, MAX.entries).map(function (entry) {
                asList(entry, 2, 2);
                return [check(entry[0]), asNumber(entry[1])];
            });
        }

        function effectName(name) {
            return asText(name) in effects ? name : fail();
        }

        return read(json, function (data) {
            return {
                stats: asList(data.stats, MAX.entries).map(function (row) {
                    asObject(row);
                    var stat = {
                        label: asText(row.label),
                        kind: KINDS.indexOf(row.kind) >= 0 ? row.kind : fail(),
                        base: asNumber(row.base)
                    };
                    ['flat', 'percent', 'divide'].forEach(function (part) {
                        // An effect that no upgrade has needs no entry in the list
                        if (row[part] !== undefined) {
                            stat[part] = asText(row[part]);
                        }
                    });
                    return stat;
                }),
                effects: pairs(data.effects, effectName),
                slots: asList(data.slots, MAX.slots, 1).map(function (slot) {
                    return asList(slot, MAX.upgrades, 1).map(function (upgrade) {
                        asObject(upgrade);
                        return { cost: pairs(upgrade.cost, function (name) { return asText(name); }), effects: pairs(upgrade.effects, effectName) };
                    });
                })
            };
        });
    }

    // -- Calculating ------------------------------------------------------
    function formatNumber(value, decimals) {
        var scale = Math.pow(10, decimals);
        // toPrecision removes errors such as 1.005 * 100 = 100.49999999999999
        var parts = String(Math.round(Number((Math.abs(value) * scale).toPrecision(12))) / scale).split('.');
        parts[0] = parts[0].replace(/\B(?=(\d{3})+$)/g, ',');
        return (value < 0 && parts.join('.') !== '0' ? '-' : '') + parts.join('.');
    }

    function formatStat(kind, value) {
        switch (kind) {
        case 'per minute': return formatNumber(value, 0) + ' per minute';
        case 'seconds': return formatNumber(value, 2) + ' seconds';
        case 'weight': return formatNumber(value / 1000, 2) + ' kg';
        default: return formatNumber(value, 0);
        }
    }

    /** The game's wording for an effect, such as "+50% Critical Damage". */
    function effectText(effect, amount) {
        var value = amount * effect.factor;
        var wording = effect.plus;
        var number = formatNumber(Math.abs(value), 2);
        if (value < 0) {
            if (effect.minus.indexOf('{0}') >= 0) {
                wording = effect.minus;
            } else {
                wording = wording.replace('+{0}', '{0}');
                number = '-' + number;
            }
        }
        return wording.split('{0}').join(number);
    }

    /** picks: for each slot the number of its upgrade, or -1. */
    function calculate(weapon, effects, picks) {
        var chosen = [];
        weapon.slots.forEach(function (slot, index) {
            if (slot[picks[index]]) {
                chosen.push(slot[picks[index]]);
            }
        });

        function addUp(target, entries) {
            entries.forEach(function (entry) {
                target[entry[0]] = (target[entry[0]] || 0) + entry[1];
            });
        }

        var totals = Object.create(null);
        addUp(totals, weapon.effects);
        chosen.forEach(function (upgrade) { addUp(totals, upgrade.effects); });

        var used = Object.create(null);
        var stats = [];
        weapon.stats.forEach(function (stat) {
            var flat = stat.flat && totals[stat.flat] || 0;
            var factor = 1 + (stat.percent && totals[stat.percent] || 0) / 100;
            var speed = 1 + (stat.divide && totals[stat.divide] || 0) / 100;
            if ((!stat.base && !flat) || speed <= 0) {
                return;
            }
            stats.push({ label: stat.label, text: formatStat(stat.kind, Math.max(0, (stat.base + flat) * factor / speed)) });
            [stat.flat, stat.percent, stat.divide].forEach(function (name) {
                if (name) {
                    used[name] = true;
                }
            });
        });

        var cost = Object.create(null);
        weapon.slots.forEach(function (slot) {
            slot.forEach(function (upgrade) {
                upgrade.cost.forEach(function (entry) { cost[entry[0]] = 0; });
            });
        });
        chosen.forEach(function (upgrade) { addUp(cost, upgrade.cost); });

        return {
            stats: stats,
            lines: Object.keys(totals).filter(function (name) {
                return totals[name] && !used[name];
            }).map(function (name) {
                return { name: name, text: effectText(effects[name], totals[name]) };
            }),
            cost: Object.keys(cost).map(function (name) { return [name, cost[name]]; })
        };
    }

    /** What the stats panel shows while an upgrade is tried out. */
    function compare(before, after) {
        // Pairs up the entries of both lists by key, in the order of the first list
        function pair(first, second, key) {
            var result = first.map(function (entry) {
                return [entry, second.filter(function (other) { return other[key] === entry[key]; })[0]];
            });
            second.forEach(function (entry) {
                if (!first.some(function (other) { return other[key] === entry[key]; })) {
                    result.push([undefined, entry]);
                }
            });
            return result;
        }

        var lines = [];
        pair(before.lines, after.lines, 'name').forEach(function (both) {
            if (both[0] && both[1] && both[0].text === both[1].text) {
                lines.push({ text: both[0].text, change: '' });
                return;
            }
            if (both[0]) {
                lines.push({ text: both[0].text, change: 'removed' });
            }
            if (both[1]) {
                lines.push({ text: both[1].text, change: 'added' });
            }
        });
        return {
            stats: pair(before.stats, after.stats, 'label').map(function (both) {
                var old = both[0] ? both[0].text : '-';
                var now = both[1] ? both[1].text : '-';
                return { label: (both[0] || both[1]).label, before: old, after: now, changed: old !== now };
            }),
            lines: lines
        };
    }

    // For the tests, which run without a page
    if (typeof module === 'object' && module) {
        module.exports = { readEffects: readEffects, readWeapon: readWeapon, calculate: calculate, compare: compare, effectText: effectText };
    }
    if (typeof document === 'undefined' || typeof mw === 'undefined') {
        return;
    }

    // -- The page ---------------------------------------------------------
    var EMPTY_SLOT = 'Empty Upgrade Slot';
    var started = new WeakSet();
    var hideOpenTip = function () {};

    function element(tag, className, text) {
        var el = document.createElement(tag);
        el.className = className;
        if (text !== undefined) {
            el.textContent = text;
        }
        return el;
    }

    function setButton(el, label, onClick) {
        el.setAttribute('role', 'button');
        el.setAttribute('tabindex', '0');
        if (label) {
            el.setAttribute('aria-label', label);
        }
        el.addEventListener('click', function (event) {
            event.preventDefault();
            event.stopPropagation();
            onClick();
        });
        el.addEventListener('keydown', function (event) {
            if (event.target === el && (event.key === 'Enter' || event.key === ' ')) {
                event.preventDefault();
                onClick();
            }
        });
    }

    function textOf(el) {
        return el ? el.textContent.replace(/\s+/g, ' ').trim() : '';
    }

    function startViewer(root) {
        // Only parts of this viewer, not of one written inside it
        function all(parent, name) {
            return Array.prototype.filter.call(parent.querySelectorAll('.iww-biolab-' + name), function (el) {
                return el.parentNode.closest('.iww-biolab') === root;
            });
        }

        function one(parent, name) {
            return all(parent, name)[0] || fail();
        }

        var effects = readEffects(root.getAttribute('data-iww-biolab')) || fail();
        var weapons = asList(all(root, 'weapon'), MAX.weapons, 1).map(function (el) {
            var data = readWeapon(el.getAttribute('data-iww-biolab-weapon'), effects) || fail();
            var slots = all(el, 'slot').map(function (slot, index) {
                var upgrades = all(slot, 'upgrade');
                if (!data.slots[index] || upgrades.length !== data.slots[index].length) {
                    fail();
                }
                return {
                    el: slot,
                    button: one(slot, 'slot-button'),
                    upgrades: upgrades.map(function (upgrade) {
                        return { el: upgrade, icon: one(upgrade, 'icon'), details: one(upgrade, 'details'), name: textOf(one(upgrade, 'upgrade-name')) };
                    })
                };
            });
            if (slots.length !== data.slots.length) {
                fail();
            }
            return {
                el: el, data: data, slots: slots, about: one(el, 'about'), stats: one(el, 'stats'), total: one(el, 'total'),
                chips: all(el, 'cost'), picks: slots.map(function () { return -1; })
            };
        });
        var store = all(root, 'store')[0];
        var cards = store ? all(store, 'card') : [];
        var cardWeapons = cards.map(function (card) {
            return weapons[Number(card.getAttribute('data-iww-biolab-card')) - 1] || fail();
        });
        var backs = weapons.map(function (weapon) { return one(weapon.el, 'back'); });
        // Nothing on the page was changed so far, so broken data leaves the plain version as it was

        // -- Hover box --
        var tip = element('div', 'iww-biolab-tip');
        tip.setAttribute('aria-hidden', 'true'); // the same text is in the button's label

        function hideTip() {
            tip.classList.remove('is-shown');
        }

        function showTip(anchor, content) {
            tip.textContent = '';
            content.forEach(function (node) { tip.appendChild(node); });
            tip.classList.add('is-shown');
            hideOpenTip = hideTip;
            var EDGE = 8;
            var at = anchor.getBoundingClientRect();
            var box = tip.getBoundingClientRect();
            var top = at.bottom + EDGE;
            var left = at.left + (at.width - box.width) / 2;
            if (top + box.height > window.innerHeight - EDGE) {
                top = at.top - EDGE - box.height;
                if (top < EDGE) {
                    // Neither below nor above: beside it
                    top = Math.max(EDGE, window.innerHeight - EDGE - box.height);
                    left = at.right + EDGE + box.width > window.innerWidth ? at.left - EDGE - box.width : at.right + EDGE;
                }
            }
            tip.style.top = Math.round(top) + 'px';
            tip.style.left = Math.round(Math.max(EDGE, Math.min(left, window.innerWidth - EDGE - box.width))) + 'px';
        }

        function onPoint(el, show, hide) {
            el.addEventListener('mouseenter', show);
            el.addEventListener('mouseleave', hide);
            el.addEventListener('focus', show);
            el.addEventListener('blur', hide);
        }

        // -- Stats and cost --
        function statRows(rows) {
            var list = element('div', 'iww-biolab-rows');
            rows.stats.forEach(function (row) {
                var line = element('div', 'iww-biolab-row' + (row.changed ? ' is-changed' : ''));
                line.appendChild(element('span', 'iww-biolab-row-label', row.label));
                var value = element('span', 'iww-biolab-row-value');
                if (row.changed) {
                    value.appendChild(element('del', 'iww-biolab-removed', row.before));
                    value.appendChild(document.createTextNode(' > '));
                    value.appendChild(element('ins', 'iww-biolab-added', row.after));
                } else {
                    value.textContent = row.after;
                }
                line.appendChild(value);
                list.appendChild(line);
            });
            rows.lines.forEach(function (row) {
                var line = element('div', 'iww-biolab-effect');
                if (row.change) {
                    line.appendChild(element(row.change === 'added' ? 'ins' : 'del', 'iww-biolab-' + row.change, row.text));
                } else {
                    line.textContent = row.text;
                }
                list.appendChild(line);
            });
            return list;
        }

        function costNodes(weapon, cost) {
            return cost.map(function (entry) {
                // A copy of the amount that the page shows for one of the upgrades, with its currency's picture
                var chip = weapon.chips.filter(function (el) { return el.getAttribute('data-iww-biolab-currency') === entry[0]; })[0];
                var number = chip && chip.querySelector('.iww-biolab-amount');
                if (!number) {
                    return element('span', 'iww-biolab-cost', formatNumber(entry[1], 0));
                }
                chip = chip.cloneNode(true);
                chip.querySelector('.iww-biolab-amount').textContent = formatNumber(entry[1], 0);
                return chip;
            });
        }

        /** Shows a weapon's stats, compared with the ones it would have with other picks. */
        function showStats(weapon, tried) {
            var now = calculate(weapon.data, effects, weapon.picks);
            var next = tried ? calculate(weapon.data, effects, tried) : now;
            weapon.stats.textContent = '';
            weapon.stats.appendChild(statRows(compare(now, next)));
            weapon.total.textContent = '';
            costNodes(weapon, next.cost).forEach(function (node) { weapon.total.appendChild(node); });
        }

        // -- Slots --
        function openSlot(weapon, slot) {
            weapon.slots.forEach(function (other) {
                var open = other === slot;
                other.el.classList.toggle('is-open', open);
                other.button.setAttribute('aria-expanded', String(open));
            });
            hideTip();
        }

        function showPick(weapon, index) {
            var slot = weapon.slots[index];
            var picked = slot.upgrades[weapon.picks[index]];
            slot.button.textContent = '';
            slot.button.appendChild(picked ? picked.icon.cloneNode(true) : element('span', 'iww-biolab-plus', '+'));
            slot.button.setAttribute('aria-label', picked ? picked.name : EMPTY_SLOT);
            slot.button.classList.toggle('is-filled', Boolean(picked));
            slot.upgrades.forEach(function (upgrade, number) {
                upgrade.el.setAttribute('aria-pressed', String(number === weapon.picks[index]));
            });
        }

        function changed(weapon, index, number) {
            var picks = weapon.picks.slice();
            picks[index] = picks[index] === number ? -1 : number;
            return picks;
        }

        function startSlot(weapon, slot, index) {
            setButton(slot.button, '', function () {
                openSlot(weapon, slot.el.classList.contains('is-open') ? null : slot);
            });
            slot.upgrades.forEach(function (upgrade, number) {
                setButton(upgrade.el, textOf(upgrade.details), function () {
                    weapon.picks = changed(weapon, index, number);
                    showPick(weapon, index);
                    showStats(weapon);
                });
                onPoint(upgrade.el, function () {
                    if (weapon.picks[index] !== number) {
                        showStats(weapon, changed(weapon, index, number));
                    }
                    showTip(upgrade.el, [upgrade.details.cloneNode(true)]);
                }, function () {
                    showStats(weapon);
                    hideTip();
                });
            });
            onPoint(slot.button, function () {
                var picked = slot.upgrades[weapon.picks[index]];
                if (!slot.el.classList.contains('is-open')) {
                    showTip(slot.button, [picked ? picked.details.cloneNode(true) : element('div', '', EMPTY_SLOT)]);
                }
            }, hideTip);
            showPick(weapon, index);
        }

        // -- Views --
        function showWeapon(shown) {
            weapons.forEach(function (weapon) {
                weapon.el.classList.toggle('is-active', weapon === shown);
                openSlot(weapon, null);
            });
            if (store) {
                store.classList.toggle('is-active', !shown);
            }
            hideTip();
        }

        weapons.forEach(function (weapon, number) {
            weapon.slots.forEach(function (slot, index) { startSlot(weapon, slot, index); });
            showStats(weapon);
            if (store) {
                setButton(backs[number], '', function () {
                    showWeapon(null);
                    var card = cards[cardWeapons.indexOf(weapon)];
                    if (card) {
                        card.focus({ preventScroll: true });
                        hideTip();
                    }
                });
            } else {
                backs[number].parentNode.removeChild(backs[number]);
            }
        });
        cards.forEach(function (card, number) {
            var weapon = cardWeapons[number];
            setButton(card, textOf(card), function () {
                showWeapon(weapon);
                weapon.slots[0].button.focus({ preventScroll: true });
                hideTip();
            });
            onPoint(card, function () {
                var none = calculate(weapon.data, effects, []);
                showTip(card, [weapon.about.cloneNode(true), statRows(compare(none, none))]);
            }, hideTip);
        });

        function closeSlots() {
            weapons.forEach(function (weapon) { openSlot(weapon, null); });
        }

        root.addEventListener('click', closeSlots);
        root.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') {
                closeSlots();
            }
        });
        root.appendChild(tip);
        showWeapon(store ? null : weapons[0]);
        root.classList.add('is-ready');
    }

    function start(content) {
        var scope = content && content[0] || document;
        var viewers = Array.prototype.slice.call(scope.querySelectorAll('.iww-biolab'), 0, MAX.viewers);
        if (scope.matches && scope.matches('.iww-biolab')) {
            viewers.unshift(scope);
        }
        viewers.forEach(function (root) {
            if (started.has(root)) {
                return;
            }
            started.add(root);
            try {
                startViewer(root);
            } catch (e) {
                // Broken data: the page keeps the plain version, which shows everything
            }
        });
    }

    window.addEventListener('scroll', function () { hideOpenTip(); }, { passive: true });
    mw.hook('wikipage.content').add(start);
}());
