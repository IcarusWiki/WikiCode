/*
 * Build planner for the Bio-Lab viewer of Module:BioLab. Published to MediaWiki:Gadgets/bioLab/main.js.
 *
 * Any editor can write the HTML that this script reads, and it runs with the reader's login. So everything read from the page is untrusted:
 * - parts of the page are never copied. New parts are built here, with text set as text and only the file and size of pictures on the page
 * - a viewer's size and structure are checked before anything on the page changes. An editor could otherwise nest parts inside each other,
 *   so that a small page makes the browser do endless work
 * - no requests, no storage, nothing on window
 */
(function () {
    'use strict';

    // -- Reading the data -------------------------------------------------
    // Real data stays far below these (the store has 2,200 elements). Anything bigger is refused, so it can't freeze the page.
    var MAX = {
        json: 200000, text: 300, description: 1000, amount: 1e9, effects: 500, entries: 40, currencies: 10, slots: 12, upgrades: 12, weapons: 50,
        viewers: 20, found: 200, elements: 8000, allText: 200000
    };
    var NO_WORDING = 'This should not be a negative value.'; // the game's note where an effect has no negative wording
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

    function asText(value, allowEmpty, max) {
        return typeof value === 'string' && value.length <= (max || MAX.text) && (allowEmpty || value) ? value : fail();
    }

    /** An effect's wording. Each {0} becomes a number, so many of them would make a long text out of a short one. */
    function asWording(value, allowEmpty) {
        return asText(value, allowEmpty).split('{0}').length <= 4 ? value : fail();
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
                    plus: asWording(row.plus),
                    minus: asWording(row.minus, true),
                    factor: row.factor === undefined ? 1 : asNumber(row.factor),
                    max: row.max === undefined ? MAX.amount : asNumber(row.max)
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

        /** Refuses a list in which an entry's name comes twice. */
        function unique(names, max) {
            var seen = Object.create(null);
            names.forEach(function (name) { seen[name] = true; });
            return asList(Object.keys(seen), max || names.length, max ? 0 : names.length);
        }

        return read(json, function (data) {
            var weapon = {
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
            unique(weapon.stats.map(function (stat) { return stat.label; }));
            weapon.currencies = unique([].concat.apply([], [].concat.apply([], weapon.slots).map(function (upgrade) {
                return upgrade.cost.map(function (entry) { return entry[0]; });
            })), MAX.currencies);
            return weapon;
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

    /** The game's wording for an effect, such as "+50% Critical Damage". The same as effect_text in Module:BioLab. */
    function effectText(effect, amount) {
        var value = amount * effect.factor;
        var wording = effect.plus;
        var number = formatNumber(Math.abs(value), 2);
        if (value < 0) {
            if (effect.minus.indexOf('{0}') >= 0 && effect.minus !== effect.plus) {
                wording = effect.minus;
            } else if (effect.plus.indexOf('{0}') >= 0) {
                wording = wording.replace('+{0}', '{0}');
                number = '-' + number;
            } else if (effect.minus && effect.minus !== NO_WORDING) {
                wording = effect.minus;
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
        Object.keys(totals).forEach(function (name) { totals[name] = Math.min(totals[name], effects[name].max); });

        var used = Object.create(null);
        var stats = [];
        weapon.stats.forEach(function (stat) {
            var flat = stat.flat && totals[stat.flat] || 0;
            var factor = 1 + (stat.percent && totals[stat.percent] || 0) / 100;
            var speed = 1 + (stat.divide && totals[stat.divide] || 0) / 100;
            if ((!stat.base && !flat) || speed <= 0) {
                return;
            }
            stats.push({ label: stat.label, text: formatStat(stat.kind, Math.max(0, stat.base + flat) * Math.max(0, factor) / speed) });
            [stat.flat, stat.percent, stat.divide].forEach(function (name) {
                if (name) {
                    used[name] = true;
                }
            });
        });

        var cost = Object.create(null);
        weapon.currencies.forEach(function (name) { cost[name] = 0; });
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
            var others = Object.create(null);
            var known = Object.create(null);
            second.forEach(function (entry) { others[entry[key]] = entry; });
            var result = first.map(function (entry) {
                known[entry[key]] = true;
                return [entry, others[entry[key]]];
            });
            second.forEach(function (entry) {
                if (!known[entry[key]]) {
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

    // -- Placing a slot's upgrades ----------------------------------------
    function overlap(a, b) {
        var width = Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left);
        var height = Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top);
        return width > 0 && height > 0 ? width * height : 0;
    }

    /**
     * Where a menu goes, as { left, top }: beside its button if that is free, else the nearest place inside the stage that covers no other slot.
     * All boxes have left, top, width and height. toLeft: the menu belongs on the left side.
     */
    function placeMenu(menu, button, others, stage, toLeft) {
        var GAP = 10;
        var right = button.left + button.width + GAP;
        var left = button.left - GAP - menu.width;
        var middle = button.top + (button.height - menu.height) / 2;
        var above = button.top - GAP - menu.height;
        var below = button.top + button.height + GAP;
        var center = button.left + (button.width - menu.width) / 2;
        var sides = toLeft ? [left, right] : [right, left];
        var places = [[sides[0], middle], [sides[1], middle]];
        [below, above].forEach(function (top) {
            [center, button.left, button.left + button.width - menu.width].concat(sides).forEach(function (x) { places.push([x, top]); });
        });
        var best = null;
        places.forEach(function (place) {
            var box = {
                left: Math.max(stage.left, Math.min(place[0], stage.left + stage.width - menu.width)),
                top: Math.max(stage.top, Math.min(place[1], stage.top + stage.height - menu.height)),
                width: menu.width, height: menu.height
            };
            // Its own button must stay free, so that it can close the menu
            var covered = others.reduce(function (sum, other) { return sum + overlap(box, other); }, overlap(box, button) * 1000);
            if (!best || covered < best.covered) {
                best = { left: box.left, top: box.top, covered: covered };
            }
        });
        return { left: best.left, top: best.top };
    }

    // For the tests, which run without a page
    if (typeof module === 'object' && module) {
        module.exports = { readEffects: readEffects, readWeapon: readWeapon, calculate: calculate, compare: compare, effectText: effectText, placeMenu: placeMenu };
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

    function textOf(part, max) {
        return part ? asText(part.el.textContent.replace(/\s+/g, ' ').trim(), true, max) : '';
    }

    /** Joins texts for a screen reader, which would otherwise read them as one word. */
    function sentence(texts) {
        return texts.filter(Boolean).reduce(function (all, text) { return all + (!all ? '' : /[.!?]$/.test(all) ? ' ' : ', ') + text; }, '');
    }

    function isShown(el) {
        return el.getClientRects().length > 0;
    }

    // The parts that Module:BioLab writes, and which part each may be in
    var PARTS = {
        store: ['viewer'], card: ['store'], 'card-name': ['card'],
        weapon: ['viewer'], about: ['weapon'], title: ['about'], flavor: ['about'], description: ['about', 'details'],
        stats: ['weapon'], total: ['weapon'], back: ['weapon'],
        slot: ['weapon'], 'slot-button': ['slot'], upgrade: ['slot'], icon: ['upgrade'], details: ['upgrade'], 'upgrade-name': ['details'],
        cost: ['store', 'card', 'details'], amount: ['cost'], currency: ['cost'], effect: ['stats', 'details']
    };
    var PREFIX = 'iww-biolab-';

    /** Returns the viewer's parts as a tree. Refuses a viewer that is too big, or whose parts aren't where the module puts them. */
    function readParts(root) {
        var elements = root.getElementsByTagName('*');
        if (elements.length > MAX.elements || root.textContent.length > MAX.allText) {
            fail();
        }
        var tree = { el: root, name: 'viewer', parts: Object.create(null) };
        var owners = new Map([[root, tree]]); // the part that each element is in, or is itself
        Array.prototype.forEach.call(elements, function (el) {
            var owner = owners.get(el.parentNode) || fail();
            if (el.classList.contains('iww-biolab') || el.classList.contains(PREFIX + 'tip')) {
                fail();
            }
            var names = Array.prototype.filter.call(el.classList, function (name) {
                return name.indexOf(PREFIX) === 0 && has(PARTS, name.slice(PREFIX.length));
            });
            if (names.length) {
                var name = names[0].slice(PREFIX.length);
                if (names.length > 1 || PARTS[name].indexOf(owner.name) < 0) {
                    fail();
                }
                var part = { el: el, name: name, parts: Object.create(null) };
                if (!owner.parts[name]) {
                    owner.parts[name] = [];
                }
                owner.parts[name].push(part);
                owner = part;
            }
            owners.set(el, owner);
        });
        return tree;
    }

    function all(part, name) {
        return part.parts[name] || [];
    }

    /** The only part with this name. */
    function one(part, name) {
        return asList(all(part, name), 1, 1)[0];
    }

    /** A new picture that shows the same file as one on the page. */
    function copyPicture(part) {
        var from = part.el.querySelector('img');
        var img = document.createElement('img');
        if (from) {
            ['src', 'srcset', 'width', 'height'].forEach(function (name) {
                if (from.hasAttribute(name)) {
                    img.setAttribute(name, from.getAttribute(name));
                }
            });
        }
        img.alt = '';
        return img;
    }

    /** budget.text: how many characters this viewer's upgrades may still have. */
    function readUpgrade(part, data, effects, budget) {
        var details = one(part, 'details');
        var upgrade = {
            el: part.el, icon: one(part, 'icon'), cost: data.cost, costs: all(details, 'cost'),
            name: textOf(one(details, 'upgrade-name')) || fail(),
            description: textOf(all(details, 'description')[0], MAX.description),
            // Written from the data, so the box always shows what a pick does
            effects: data.effects.map(function (entry) { return effectText(effects[entry[0]], entry[1]); })
        };
        budget.text -= sentence([upgrade.name, upgrade.description].concat(upgrade.effects)).length;
        return budget.text >= 0 ? upgrade : fail();
    }

    function readWeaponPart(part, effects, budget) {
        var data = readWeapon(part.el.getAttribute('data-iww-biolab-weapon'), effects) || fail();
        var about = one(part, 'about');
        var slots = asList(all(part, 'slot'), data.slots.length, data.slots.length).map(function (slot, index) {
            var count = data.slots[index].length;
            return {
                el: slot.el, button: one(slot, 'slot-button').el,
                upgrades: asList(all(slot, 'upgrade'), count, count).map(function (upgrade, number) {
                    return readUpgrade(upgrade, data.slots[index][number], effects, budget);
                })
            };
        });
        // What the page shows for each currency: its name, picture and color
        var currencies = Object.create(null);
        slots.forEach(function (slot) {
            slot.upgrades.forEach(function (upgrade) {
                upgrade.costs.forEach(function (cost) {
                    var name = cost.el.getAttribute('data-iww-biolab-currency');
                    if (data.currencies.indexOf(name) >= 0 && !currencies[name]) {
                        currencies[name] = { part: cost, label: textOf(one(cost, 'currency')), color: cost.el.style.color };
                    }
                });
            });
        });
        data.currencies.forEach(function (name) { return currencies[name] || fail(); });
        return {
            el: part.el, data: data, slots: slots, currencies: currencies, stats: one(part, 'stats').el, total: one(part, 'total').el, back: one(part, 'back').el,
            title: textOf(one(about, 'title')) || fail(),
            description: textOf(all(about, 'description')[0], MAX.description),
            flavor: textOf(all(about, 'flavor')[0], MAX.description),
            picks: slots.map(function () { return -1; })
        };
    }

    function readCard(part, weapons) {
        var number = Number(part.el.getAttribute('data-iww-biolab-card'));
        var name = textOf(one(part, 'card-name'));
        var weapon = weapons[number - 1] || fail();
        return {
            el: part.el,
            // A card must open the weapon that it shows
            weapon: weapon.title === name ? weapon : fail(),
            label: sentence([name].concat(all(part, 'cost').map(function (cost) {
                return textOf(one(cost, 'amount')) + ' ' + textOf(one(cost, 'currency'));
            })))
        };
    }

    function startViewer(root) {
        var viewer = readParts(root);
        var effects = readEffects(root.getAttribute('data-iww-biolab')) || fail();
        var budget = { text: MAX.allText };
        var weapons = asList(all(viewer, 'weapon'), MAX.weapons, 1).map(function (part) { return readWeaponPart(part, effects, budget); });
        var stores = asList(all(viewer, 'store'), 1);
        var store = stores.length ? stores[0].el : null;
        var cards = store ? asList(all(stores[0], 'card'), weapons.length, weapons.length).map(function (part) { return readCard(part, weapons); }) : [];
        weapons.forEach(function (weapon) {
            // Every weapon needs a way to it: its own card, or it's the only one
            asList(store ? cards.filter(function (card) { return card.weapon === weapon; }) : weapons, 1, 1);
        });
        // Nothing on the page was changed so far, so broken data leaves the plain version as it was

        // -- Hover box --
        var tip = element('div', 'iww-biolab-tip');
        tip.setAttribute('aria-hidden', 'true'); // the same text is in the button's label

        function hideTip() {
            tip.classList.remove('is-shown');
        }

        function showTip(anchor, content) {
            tip.textContent = '';
            tip.appendChild(content);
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

        function costNode(weapon, entry) {
            var currency = weapon.currencies[entry[0]];
            var chip = element('span', 'iww-biolab-cost');
            chip.style.color = currency.color;
            chip.appendChild(copyPicture(currency.part));
            chip.appendChild(element('span', 'iww-biolab-amount', formatNumber(entry[1], 0)));
            chip.appendChild(element('span', 'iww-biolab-currency', currency.label));
            return chip;
        }

        function costText(weapon, entry) {
            return formatNumber(entry[1], 0) + ' ' + weapon.currencies[entry[0]].label;
        }

        /** Texts for the hover box, each as [class, text]. */
        function textNodes(texts) {
            var box = element('div', 'iww-biolab-details');
            texts.forEach(function (entry) {
                if (entry[1]) {
                    box.appendChild(element('div', 'iww-biolab-' + entry[0], entry[1]));
                }
            });
            return box;
        }

        function upgradeNodes(weapon, upgrade) {
            var box = textNodes([['upgrade-name', upgrade.name], ['description', upgrade.description]]);
            var costs = element('div', 'iww-biolab-costs');
            upgrade.cost.forEach(function (entry) { costs.appendChild(costNode(weapon, entry)); });
            box.appendChild(costs);
            upgrade.effects.forEach(function (text) { box.appendChild(element('div', 'iww-biolab-effect', text)); });
            return box;
        }

        /** Shows a weapon's stats, compared with the ones it would have with other picks. */
        function showStats(weapon, tried) {
            var now = calculate(weapon.data, effects, weapon.picks);
            var next = tried ? calculate(weapon.data, effects, tried) : now;
            weapon.stats.textContent = '';
            weapon.stats.appendChild(statRows(compare(now, next)));
            weapon.total.textContent = '';
            next.cost.forEach(function (entry) { weapon.total.appendChild(costNode(weapon, entry)); });
        }

        /** Tells a screen reader what a pick changed. */
        function announce(weapon, before) {
            var now = calculate(weapon.data, effects, weapon.picks);
            var rows = compare(before, now);
            weapon.status.textContent = sentence([].concat(
                rows.stats.filter(function (row) { return row.changed; }).map(function (row) { return row.label + ' ' + row.after; }),
                rows.lines.filter(function (row) { return row.change === 'added'; }).map(function (row) { return row.text; }),
                now.cost.map(function (entry) { return costText(weapon, entry); })
            ));
        }

        // -- Slots --
        /** Moves a slot's upgrades so that they don't stick out of the stage or cover a slot's button. */
        function keepInside(weapon, slot) {
            var box = slot.upgrades[0].el.parentNode;
            box.style.marginLeft = box.style.marginTop = '';
            if (slot.el.classList.contains('is-open') && isShown(slot.button)) {
                var at = box.getBoundingClientRect();
                var stage = (weapon.el.querySelector('.iww-biolab-stage') || weapon.el).getBoundingClientRect();
                var others = weapon.slots.filter(function (other) { return other !== slot; }).map(function (other) { return other.button.getBoundingClientRect(); });
                var place = placeMenu(at, slot.button.getBoundingClientRect(), others, stage, box.classList.contains('is-left'));
                box.style.marginLeft = Math.round(place.left - at.left) + 'px';
                box.style.marginTop = Math.round(place.top - at.top) + 'px';
            }
        }

        function openSlot(weapon, slot) {
            weapon.slots.forEach(function (other) {
                var open = other === slot;
                other.el.classList.toggle('is-open', open);
                other.button.setAttribute('aria-expanded', String(open));
                keepInside(weapon, other);
            });
            hideTip();
        }

        function showPick(weapon, index) {
            var slot = weapon.slots[index];
            var picked = slot.upgrades[weapon.picks[index]];
            slot.button.textContent = '';
            var content = element('span', picked ? 'iww-biolab-icon' : 'iww-biolab-plus', picked ? '' : '+');
            if (picked) {
                content.appendChild(copyPicture(picked.icon));
            }
            slot.button.appendChild(content);
            slot.button.setAttribute('aria-label', picked ? picked.name : EMPTY_SLOT);
            slot.button.classList.toggle('is-filled', Boolean(picked));
            slot.upgrades.forEach(function (upgrade, number) {
                upgrade.el.setAttribute('aria-pressed', String(number === weapon.picks[index]));
            });
            slot.empty.setAttribute('aria-pressed', String(!picked));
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
            /** Makes el pick an upgrade of the slot, or none with -1. */
            function startChoice(el, label, number, tipContent) {
                setButton(el, label, function () {
                    var before = calculate(weapon.data, effects, weapon.picks);
                    weapon.picks = changed(weapon, index, number);
                    showPick(weapon, index);
                    showStats(weapon);
                    announce(weapon, before);
                });
                onPoint(el, function () {
                    if (weapon.picks[index] !== number) {
                        showStats(weapon, changed(weapon, index, number));
                    }
                    showTip(el, tipContent());
                }, function () {
                    showStats(weapon);
                    hideTip();
                });
            }
            slot.upgrades.forEach(function (upgrade, number) {
                var costs = upgrade.cost.map(function (entry) { return costText(weapon, entry); });
                startChoice(upgrade.el, sentence([upgrade.name, upgrade.description].concat(costs, upgrade.effects)), number, function () {
                    return upgradeNodes(weapon, upgrade);
                });
            });
            // The first choice leaves the slot empty
            slot.empty = element('div', 'iww-biolab-upgrade is-empty');
            slot.empty.appendChild(element('div', 'iww-biolab-icon', '\u00d7'));
            slot.empty.appendChild(textNodes([['upgrade-name', EMPTY_SLOT]]));
            startChoice(slot.empty, EMPTY_SLOT, -1, function () { return element('div', '', EMPTY_SLOT); });
            slot.upgrades[0].el.parentNode.insertBefore(slot.empty, slot.upgrades[0].el);
            onPoint(slot.button, function () {
                var picked = slot.upgrades[weapon.picks[index]];
                if (!slot.el.classList.contains('is-open')) {
                    showTip(slot.button, picked ? upgradeNodes(weapon, picked) : element('div', '', EMPTY_SLOT));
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

        weapons.forEach(function (weapon) {
            weapon.status = element('div', 'iww-biolab-status');
            weapon.status.setAttribute('role', 'status');
            weapon.el.appendChild(weapon.status);
            weapon.el.setAttribute('tabindex', '-1');
            weapon.slots.forEach(function (slot, index) { startSlot(weapon, slot, index); });
            showStats(weapon);
            if (store) {
                setButton(weapon.back, '', function () {
                    showWeapon(null);
                    cards.filter(function (card) { return card.weapon === weapon; })[0].el.focus();
                    hideTip();
                });
            } else {
                weapon.back.parentNode.removeChild(weapon.back);
            }
        });
        cards.forEach(function (card) {
            var weapon = card.weapon;
            setButton(card.el, card.label, function () {
                showWeapon(weapon);
                // Phones have no slot buttons
                var button = weapon.slots[0].button;
                (isShown(button) ? button : weapon.el).focus({ preventScroll: true });
                hideTip();
                if (root.getBoundingClientRect().top < 0) {
                    root.scrollIntoView();
                }
            });
            onPoint(card.el, function () {
                var none = calculate(weapon.data, effects, []);
                var box = textNodes([['title', weapon.title], ['description', weapon.description], ['flavor', weapon.flavor]]);
                box.appendChild(statRows(compare(none, none)));
                showTip(card.el, box);
            }, hideTip);
        });

        function closeSlots() {
            weapons.forEach(function (weapon) {
                weapon.slots.forEach(function (slot) {
                    if (slot.el.classList.contains('is-open')) {
                        // The upgrades disappear, so the focus can't stay on them, and neither can the stats of the one tried out
                        if (isShown(slot.button) && slot.el.contains(document.activeElement)) {
                            slot.button.focus({ preventScroll: true });
                        }
                        openSlot(weapon, null);
                        showStats(weapon);
                    }
                });
            });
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
        var viewers = [];
        Array.prototype.forEach.call(content && content.length ? content : [document], function (scope) {
            viewers = viewers.concat(scope.matches && scope.matches('.iww-biolab') ? scope : [], Array.prototype.slice.call(scope.querySelectorAll('.iww-biolab'), 0, MAX.found));
        });
        viewers.filter(function (root, index) {
            var nested = root.parentNode && root.parentNode.closest && root.parentNode.closest('.iww-biolab');
            return !started.has(root) && !nested && viewers.indexOf(root) === index;
        }).slice(0, MAX.viewers).forEach(function (root) {
            try {
                startViewer(root);
                started.add(root);
                root.classList.remove('is-plain');
            } catch (e) {
                // Broken data: the page keeps the plain version, which shows everything
                root.classList.add('is-plain');
                mw.log.warn('Bio-Lab: ' + e.message);
            }
        });
    }

    window.addEventListener('scroll', function () { hideOpenTip(); }, { passive: true });
    mw.hook('wikipage.content').add(start);
}());
