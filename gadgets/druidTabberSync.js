/* Published from https://github.com/IcarusWiki/WikiCode. Do not edit manually. */
/**
 * Synchronize DRUID Infobox tabs with all matching <tabber> tabs on the same page.
 * Tabbers are automatically synced when they follow a DRUID infobox that has the
 * `data-druid-sync` attribute (added by Module:Infobox for any tabbed infobox).
 * Each tabber is associated with the nearest preceding sync-enabled infobox,
 * and every tabber associated with that infobox is synchronized as one group.
 *
 * Tabbers can opt out of synchronization by being wrapped in an element with
 * `.druid-tabber-no-sync` or `[data-druid-no-sync]`.
 *
 * Designed for use as a gadget on wiki.gg / MediaWiki pages that may re-run
 * content initialization via mw.hook('wikipage.content').
 */
(function () {
    'use strict';

    if (window.__druidTabberSyncInit) return;
    window.__druidTabberSyncInit = true;

    // Persist sync groups across repeated mw.hook('wikipage.content') runs.
    // WeakMaps let us attach runtime state to DOM nodes without leaking memory.
    var groupsByInfobox = new WeakMap();
    var tabberStatesByRoot = new WeakMap();
    var boundDruidTabs = new WeakSet();
    var boundTabberTabs = new WeakSet();
    var observedTabberRoots = new WeakSet();
    var tabberVisibilityObserver = null;

    // Selector for infoboxes that opted in to tabber synchronization.
    var SYNC_INFOBOX_SELECTOR = '.druid-infobox[data-druid-sync]';
    // Wrapper markers for tabbers that should not participate in synchronization.
    var TABBER_OPTOUT_SELECTOR = '.druid-tabber-no-sync, [data-druid-no-sync]';

    function normalizeKey(value) {
        return (value || '').replace(/\s+/g, ' ').trim();
    }

    function hasOwn(obj, key) {
        return Object.prototype.hasOwnProperty.call(obj, key);
    }

    function getTabLabel(tab) {
        var title = tab.getAttribute('title');
        if (title) return normalizeKey(title);

        var parts = [];
        var children = tab.childNodes;
        for (var i = 0; i < children.length; i++) {
            if (children[i].nodeType === Node.TEXT_NODE) {
                var text = normalizeKey(children[i].textContent);
                if (text) parts.push(text);
            }
        }
        if (parts.length) return normalizeKey(parts.join(' '));

        return normalizeKey(tab.textContent || '');
    }

    // This script clicks tabs by itself. A tab inside a link to somewhere else
    // would send the reader there, so it doesn't count as a tab.
    function isInsideOtherLink(tab) {
        var link = tab.closest('a[href]');
        return !!link && (link.getAttribute('href') || '').charAt(0) !== '#';
    }

    function isTabberSyncOptedOut(element) {
        return !!(element && element.closest && element.closest(TABBER_OPTOUT_SELECTOR));
    }

    // Walk backwards through preceding siblings and their ancestors
    // to find the nearest sync-enabled DRUID infobox before this element,
    // but stay within the main parser output / article body.
    function findPrecedingInfobox(element) {
        var node = element;

        while (node && node.nodeType === 1) {
            var sibling = node.previousElementSibling;
            while (sibling) {
                if (sibling.matches(SYNC_INFOBOX_SELECTOR)) return sibling;

                var nested = sibling.querySelectorAll(SYNC_INFOBOX_SELECTOR);
                if (nested.length) return nested[nested.length - 1];

                sibling = sibling.previousElementSibling;
            }

            if (node.classList.contains('mw-parser-output') || node.tagName === 'BODY') {
                break;
            }

            node = node.parentElement;
        }

        return null;
    }

    // Used only as an initial visibility guess before the observer reports.
    function isElementInViewport(element) {
        if (!element || !element.getBoundingClientRect) return true;

        var rect = element.getBoundingClientRect();
        return rect.bottom > 0 && rect.top < window.innerHeight;
    }

    function isDruidTabActive(tab) {
        if (!tab) return false;
        return tab.classList.contains('focused') ||
            tab.classList.contains('active') ||
            tab.getAttribute('aria-selected') === 'true';
    }

    function isTabberTabActive(tab) {
        return !!tab && tab.getAttribute('aria-selected') === 'true';
    }

    // Click a TabberNeue tab programmatically without letting it scroll the page.
    // TabberNeue's native handler sets location.hash to the panel's id, which
    // triggers a browser scroll.  We restore the scroll position immediately
    // after the click so the user never sees a jump.
    function clickTabberTabSafe(tab) {
        var scrollX = window.scrollX;
        var scrollY = window.scrollY;

        tab.click();

        if (window.scrollX !== scrollX || window.scrollY !== scrollY) {
            window.scrollTo(scrollX, scrollY);
        }
    }

    function buildDruidState(infobox) {
        var tabs = infobox.querySelectorAll('.druid-tab[data-druid-tab-key]');
        var druidByKey = Object.create(null);
        var druidTabs = [];

        for (var i = 0; i < tabs.length; i++) {
            var tab = tabs[i];
            var key = normalizeKey(tab.getAttribute('data-druid-tab-key'));
            if (!key || isInsideOtherLink(tab)) continue;

            druidTabs.push(tab);
            if (!hasOwn(druidByKey, key)) {
                druidByKey[key] = tab;
            }
        }

        return {
            tabs: druidTabs,
            byKey: druidByKey
        };
    }

    // Precompute tab lookups once so sync work stays cheap on every click.
    function buildTabberState(tabberRoot) {
        var tabs = tabberRoot.querySelectorAll('.tabber__tab');
        var tabberTabs = [];
        var tabByKey = Object.create(null);

        for (var i = 0; i < tabs.length; i++) {
            var tab = tabs[i];
            var key = getTabLabel(tab);
            if (!key || isInsideOtherLink(tab)) continue;

            tabberTabs.push(tab);
            if (!hasOwn(tabByKey, key)) {
                tabByKey[key] = tab;
            }
        }

        if (!tabberTabs.length) return null;

        return {
            root: tabberRoot,
            tabs: tabberTabs,
            byKey: tabByKey,
            pendingKey: '',
            isVisible: isElementInViewport(tabberRoot),
            flushScheduled: false
        };
    }

    function getFocusedDruidKey(group) {
        for (var i = 0; i < group.druid.tabs.length; i++) {
            var tab = group.druid.tabs[i];
            if (isDruidTabActive(tab)) {
                return normalizeKey(tab.getAttribute('data-druid-tab-key'));
            }
        }
        return '';
    }

    function getCurrentGroupKey(group) {
        var focusedKey = getFocusedDruidKey(group);
        if (focusedKey) return focusedKey;
        return hasOwn(group.druid.byKey, group.activeKey) ? group.activeKey : '';
    }

    function syncDruidToKey(group, key, sourceTab) {
        var target = group.druid.byKey[key];
        if (!target || target === sourceTab || isDruidTabActive(target)) return;
        target.click();
    }

    // Offscreen TabberNeue tabs may fall back to native anchor navigation if clicked.
    // Defer synthetic clicks until the tabber is visible again.
    function schedulePendingTabberSync(tabberState) {
        if (!tabberState || tabberState.flushScheduled) {
            return;
        }

        tabberState.flushScheduled = true;

        requestAnimationFrame(function () {
            // Give TabberNeue a frame to restore its own click handler after becoming visible.
            tabberState.flushScheduled = false;

            if (!tabberState.isVisible) {
                return;
            }

            var key = tabberState.pendingKey;
            if (!key) {
                return;
            }

            var target = tabberState.byKey[key];
            if (!target || isTabberTabActive(target)) {
                tabberState.pendingKey = '';
                return;
            }

            tabberState.pendingKey = '';
            clickTabberTabSafe(target);
        });
    }

    function cleanupObservedTabberRoot(root) {
        if (!root || !('IntersectionObserver' in window)) {
            return;
        }

        if (!observedTabberRoots.has(root)) {
            return;
        }

        tabberVisibilityObserver.unobserve(root);
        observedTabberRoots.delete(root);
        tabberStatesByRoot.delete(root);
    }

    // One shared observer is enough for all synced tabbers on the page.
    function observeTabberState(tabberState, previousRoot) {
        if (!('IntersectionObserver' in window)) {
            return;
        }

        if (!tabberVisibilityObserver) {
            tabberVisibilityObserver = new IntersectionObserver(function (entries) {
                for (var i = 0; i < entries.length; i++) {
                    var entry = entries[i];
                    var state = tabberStatesByRoot.get(entry.target);
                    if (!state) continue;

                    // Mirror TabberNeue's visible/offscreen split so we only click
                    // tabs while its own handler is expected to be attached.
                    state.isVisible = !!entry.isIntersecting;
                    if (state.isVisible && state.pendingKey) {
                        schedulePendingTabberSync(state);
                    }
                }
            });
        }

        if (previousRoot && previousRoot !== tabberState.root) {
            cleanupObservedTabberRoot(previousRoot);
        }

        tabberStatesByRoot.set(tabberState.root, tabberState);

        if (!observedTabberRoots.has(tabberState.root)) {
            tabberVisibilityObserver.observe(tabberState.root);
            observedTabberRoots.add(tabberState.root);
        }
    }

    function syncTabberToKey(tabberState, key, sourceTab) {
        if (isTabberSyncOptedOut(tabberState.root)) {
            tabberState.pendingKey = '';
            return;
        }

        var target = tabberState.byKey[key];
        if (!target || target === sourceTab) return;

        if (isTabberTabActive(target)) {
            tabberState.pendingKey = '';
            return;
        }

        if (tabberState.isVisible) {
            // Safe path: visible tabbers should have TabberNeue's click interception active.
            tabberState.pendingKey = '';
            clickTabberTabSafe(target);
        } else {
            // Offscreen tabbers are updated later to avoid fragment jumps / scroll jumps.
            tabberState.pendingKey = key;
        }
    }

    function syncTabbersToKey(group, key, sourceTab) {
        for (var i = 0; i < group.tabbers.length; i++) {
            syncTabberToKey(group.tabbers[i], key, sourceTab);
        }
    }

    function activateKey(group, rawKey, sourceTab) {
        var key = normalizeKey(rawKey);
        if (!key || !hasOwn(group.druid.byKey, key) || group.isSyncing) return;

        group.isSyncing = true;
        try {
            group.activeKey = key;
            syncDruidToKey(group, key, sourceTab);
            syncTabbersToKey(group, key, sourceTab);
        } finally {
            group.isSyncing = false;
        }
    }

    // Bind DRUID listeners to the current tab nodes. WeakSet prevents double-binding
    // when the group is refreshed but some child nodes are unchanged.
    function bindDruidTabs(group) {
        for (var i = 0; i < group.druid.tabs.length; i++) {
            var tab = group.druid.tabs[i];
            if (boundDruidTabs.has(tab)) {
                continue;
            }

            boundDruidTabs.add(tab);
            (function (currentTab) {
                currentTab.addEventListener('click', function () {
                    activateKey(group, currentTab.getAttribute('data-druid-tab-key'), currentTab);
                });
            })(tab);
        }
    }

    function bindTabberTabs(group, tabberState) {
        for (var i = 0; i < tabberState.tabs.length; i++) {
            var tab = tabberState.tabs[i];
            if (boundTabberTabs.has(tab)) {
                continue;
            }

            boundTabberTabs.add(tab);
            (function (currentTab) {
                currentTab.addEventListener('click', function () {
                    activateKey(group, getTabLabel(currentTab), currentTab);
                });
            })(tab);
        }
    }

    function refreshGroupDruid(group) {
        // Rebuild child tab references on every relevant hook run so surviving
        // infobox elements do not keep stale references after partial rerenders.
        group.druid = buildDruidState(group.infobox);
        bindDruidTabs(group);
    }

    function pruneDisconnectedTabbers(group) {
        for (var i = group.tabbers.length - 1; i >= 0; i--) {
            var state = group.tabbers[i];
            if (state.root.isConnected) {
                continue;
            }

            cleanupObservedTabberRoot(state.root);
            group.tabbers.splice(i, 1);
        }
    }

    function refreshTabberState(group, tabberRoot) {
        var previousState = tabberStatesByRoot.get(tabberRoot) || null;
        var nextState = buildTabberState(tabberRoot);

        if (!nextState) {
            // Tabber root lost its tabs; remove it from the group.
            if (previousState) {
                for (var j = group.tabbers.length - 1; j >= 0; j--) {
                    if (group.tabbers[j].root === tabberRoot) {
                        cleanupObservedTabberRoot(tabberRoot);
                        group.tabbers.splice(j, 1);
                        break;
                    }
                }
            }
            return false;
        }

        if (previousState) {
            nextState.pendingKey = previousState.pendingKey;
            nextState.flushScheduled = previousState.flushScheduled;
        }

        observeTabberState(nextState, previousState ? previousState.root : null);
        tabberStatesByRoot.set(tabberRoot, nextState);

        var found = false;
        for (var i = 0; i < group.tabbers.length; i++) {
            if (group.tabbers[i].root === tabberRoot) {
                group.tabbers[i] = nextState;
                found = true;
                break;
            }
        }
        if (!found) {
            group.tabbers.push(nextState);
        }

        bindTabberTabs(group, nextState);

        if (nextState.isVisible && nextState.pendingKey) {
            schedulePendingTabberSync(nextState);
        }

        return true;
    }

    function initOrUpdateGroup(infobox, tabberRoots) {
        var group = groupsByInfobox.get(infobox);
        var i;

        if (!group) {
            if (!tabberRoots.length) {
                return;
            }

            group = {
                infobox: infobox,
                druid: { tabs: [], byKey: Object.create(null) },
                tabbers: [],
                activeKey: '',
                isSyncing: false
            };

            groupsByInfobox.set(infobox, group);
        }

        pruneDisconnectedTabbers(group);
        refreshGroupDruid(group);

        if (!group.druid.tabs.length) {
            return;
        }

        // Refresh tabbers that are new or whose inner DOM may have changed.
        for (i = 0; i < tabberRoots.length; i++) {
            refreshTabberState(group, tabberRoots[i]);
        }

        if (!group.tabbers.length) {
            return;
        }

        var currentKey = getCurrentGroupKey(group);
        if (currentKey) {
            activateKey(group, currentKey, null);
        }
    }

    // Collect sync-enabled infoboxes from a content root.
    function collectSyncInfoboxes(root) {
        var infoboxes = [];

        if (!root || root.nodeType !== 1) {
            return infoboxes;
        }

        if (root.matches && root.matches(SYNC_INFOBOX_SELECTOR)) {
            infoboxes.push(root);
        }

        var descendants = root.querySelectorAll(SYNC_INFOBOX_SELECTOR);
        for (var i = 0; i < descendants.length; i++) {
            infoboxes.push(descendants[i]);
        }

        return infoboxes;
    }

    // Collect TabberNeue roots from a content root, excluding any that live
    // inside an infobox (those are the infobox's own internal tabs) or inside
    // an explicit opt-out wrapper.
    function collectTabbers(root) {
        var tabbers = [];

        if (!root || root.nodeType !== 1) {
            return tabbers;
        }

        var candidates;
        if (root.matches && root.matches('.tabber')) {
            candidates = [root];
        } else {
            candidates = root.querySelectorAll('.tabber');
        }

        for (var i = 0; i < candidates.length; i++) {
            if (candidates[i].closest('.druid-infobox') || isTabberSyncOptedOut(candidates[i])) {
                continue;
            }
            tabbers.push(candidates[i]);
        }

        return tabbers;
    }

    // MediaWiki may fire this hook multiple times as page content is added or re-rendered.
    mw.hook('wikipage.content').add(function ($content) {
        var pendingGroups = new Map();

        $content.each(function () {
            var i;

            // Seed groups for every sync-enabled infobox in this content root
            // so their DRUID state is refreshed even if no tabbers follow them.
            var infoboxes = collectSyncInfoboxes(this);
            for (i = 0; i < infoboxes.length; i++) {
                if (!pendingGroups.has(infoboxes[i])) {
                    pendingGroups.set(infoboxes[i], []);
                }
            }

            // Associate each tabber with its nearest preceding sync-enabled infobox.
            var tabbers = collectTabbers(this);
            for (i = 0; i < tabbers.length; i++) {
                var infobox = findPrecedingInfobox(tabbers[i]);
                if (!infobox) continue;

                if (!pendingGroups.has(infobox)) {
                    pendingGroups.set(infobox, []);
                }
                pendingGroups.get(infobox).push(tabbers[i]);
            }
        });

        pendingGroups.forEach(function (tabberRoots, infobox) {
            initOrUpdateGroup(infobox, tabberRoots);
        });
    });
})();