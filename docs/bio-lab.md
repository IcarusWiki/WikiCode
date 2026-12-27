# Bio-Lab

`{{#invoke:BioLab|render}}` shows the Bio-Lab's store and a build planner for its legendary weapons, `{{#invoke:BioLab|render|weapon=Biotech Maul}}` one weapon.
`tables/biolab.py` reads the weapons from the game files. `tables/biolab_pictures.json` moves connector points that don't fit the wiki's flat pictures;
a new weapon works without an entry.

The planner is a gadget of its own, loaded on pages in `Category:Pages using Bio-Lab`, which the module adds. It shares no code with the trees.
Editors can write the HTML it reads, so it treats page data as untrusted. Keep the rules at the top of `gadgets/bioLab.js`.
Its tests need Node: `node --test tests/biolab.test.js` (`pytest` runs them too).
