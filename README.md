# SR2 remodelling

Every model of Saints Row 2, remade as the real thing. This is where the plans, the pictures and the list are, and where you say which one you take.

<!--count-->**0.106 % finished:** 62 of 58,482 models. 4,332 have a plan, 122 are claimed.<!--/count-->

**[Open the list](https://genesisdone.github.io/sr2-remodelling/)**: search every model, see plans and pictures, claim one.

## Join

- **With an AI agent:** paste [prompt.txt](prompt.txt) into Claude Code, Codex or similar.
- **By hand:** pick something on the page, press *Claim*, and read [AGENTS.md](AGENTS.md).
- **Something looks wrong?** Open the model on the page and write a note.

The tools we build with are in [realistic-model-remaster](https://github.com/genesisdone/realistic-model-remaster).

## How the count works

- A model used in many places counts once. Two are the same when shape, size and textures agree, even if turned, mirrored or named differently. 188,661 entries in the game's map and prop files came down to about 59,600 this way. A second pass on 26 December 2026 laid the shapes themselves over each other and took off 2,288 more that are the same shape in other colors or materials, or that the first pass had missed. They stay in the list as *Same shape again* with a link to the one that counts. Flat pictures such as posters, stains and graffiti stay separate when the picture is another one. Vehicles, people, clothes and trees are added on top and were not part of that second pass. Clothes that come in several cuts count once.
- Not counted: far-away copies the game shows from a distance, and invisible helpers such as triggers. A remake brings its own far versions.
- The kinds (props, buildings, ground and so on) were sorted by name, size and texture, so a few are in the wrong drawer.
- Which models a plan covers was matched by object number, name and position. A few plans are not matched yet, and say so.
- *Finished* means all checks pass today and every single part was compared with a photo of the real one (`parts.json` beside the model). Everything else stays *fixes open*, whoever built it. The percentage is finished models out of all counted ones.

`data/` updates itself after each claim and merge, and once a day. `remakes/` contains scripts from others: read them before you run them.

## Credits

Saints Row 2 is by Volition. This is a fan project without any connection to the owners of the game, and it contains no game files, only pictures for comparison. Reference photos are linked, not copied. Code: MIT.
