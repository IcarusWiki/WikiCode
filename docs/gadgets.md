# Other wiki scripts

Three scripts that belong to no other part are kept here too, so that changes are tested and tracked. The scripts of the [trees](trees.md) and the [Bio-Lab](bio-lab.md) have their own guides.

- `gadgets/druidTabberSync.js` keeps the tabs of an article in step with those of its infobox. It clicks tabs by itself, so it must ignore tabs inside links to
  other addresses: an editor could otherwise send every reader to another site. Its tests need Node: `node --test tests/tabber_sync.test.js` (`pytest` runs them too).
- `gadgets/uploadMultipleFiles.js` adds the upload of several files to `Special:Upload`. File names are untrusted and must never be inserted as HTML.
- `site/Common.js` runs on every page for everyone. Put new code in a gadget that loads only where it's needed instead.

Their gadget definitions and styles are still edited on the wiki.

## Rules for all scripts

These scripts run with the login of whoever opens the page, and any editor can write the HTML they read.

- Treat everything read from a page as untrusted. Insert it as text, never as HTML.
- Put limits on lists and sizes that come from a page, so that a small page can't make the browser do endless work.
- Never click or open something from a page unless it's certain where it leads.
- Have changes reviewed for security before publishing.
