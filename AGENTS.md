# Working on a model here

This file is for AI agents and for people. The building itself is described in [realistic-model-remaster](https://github.com/genesisdone/realistic-model-remaster), file `SKILL.md`. Here is what is special to Saints Row 2.

## Never work on the same model twice

1. `git pull`, then `python tools/pick.py` or `python tools/pick.py lamp`. It lists only what is free.
2. Claim before any work:
   ```
   gh issue create --repo genesisdone/sr2-remodelling --title "Claim: 32-police-station/desk-lamp" --body "Working on this."
   ```
   Use a plan name, or a number such as `SR2-00123` for a model without a plan. At most five per claim, better one.
3. Wait about a minute, then `gh issue view NUMBER --repo genesisdone/sr2-remodelling --json labels,comments`. Start only when the label is `claimed`. `taken` means pick another. `unclear` means the name was wrong: edit the issue.
4. Comment on the issue at least every three weeks or the claim ends. Close the issue to give it back.

Groups 1 to 6 are held by genesisdone and Claude.

## Settings

Before the first model, write this into `rules.json` of realistic-model-remaster, so its checks hold you to our rules:

```json
{"sold_before": 2008, "never_print": ["STILTECH"]}
```

## The plan

Plans are in `plans/GROUP/NAME.json`. To begin, with both folders side by side:

```
cd realistic-model-remaster && python remaster.py new desk-lamp
cd ../sr2-remodelling && python tools/start.py 32-police-station/desk-lamp ../realistic-model-remaster/props/desk-lamp
```

This brings the plan, the picture of the original and `photos.json`, which names every photo and links its page. Open each page, look at the photo and save it under the file name given there. If a page is gone, find another photo that shows the same part. The photos belong to others: never upload them.

- **Ready** plans (groups 1 to 6) follow every rule below.
- **Draft** plans (groups 8 to 45) have the measurements, parts and photo links, but were written before the newest rules. Many still copy the game's coarse shape or allow too many triangles. Correct the plan first, until `python remaster.py plan NAME` finds nothing missing. Some drafts in groups 42 to 45 are short; treat them as notes.
- No plan yet: write one. For that you need your own copy of the game to see and measure the model.

Pictures of the originals are in `pics/original/GROUP/NAME.webp`. No game files are in this repository, and none may be added.

## Rules

**The original says what a thing is, not how well it was made.** It gives size, place, working parts and color family. The real object decides shape, joints, surface and wear. An eight-sided lamp in the game is a round lamp. A box with a picture of buttons gets real buttons.

- **A real model of its time.** Everything follows one real product you can show in photos, and that product was sold before 2008. The game plays in 2007.
- **Every small part counts.** Ports, buttons, screws, rivets, hinges, casters: each follows a real one, with its true shape and depth. Sockets are holes, not squares. Moving parts clear their case. Cables go fully into what they plug into and come out straight.
- **No flat color.** Every surface uses a scanned material with changes in roughness. Texture matters more than anything else.
- **Nothing looks new.** Wear sits where hands, feet, dust and cleaning put it. Do not overdo it: office printers stay almost white.
- **Cushions bulge.** Never a flat pad.
- **Signs and symbols are real ones**, from the real product or a standard, never drawn by an image generator. Raised symbols stand clear of the button. Stickers are thin, flat, slightly shiny and a bit worn.
- **Brands.** Use the game's own made-up brand if the original shows one. Otherwise ULTOR for office computer gear. Never a real company name.
- **Lights that shine in the game shine here.** A lamp may be added or blink only where the real thing would do that.
- **Print has a reason.** Words and labels are there because the real thing has them in that spot, and never lie under a screw, lamp or handle.
- **Props used in many rooms stay neutral.** No room names or stickers on a light switch.
- **Every piece at every level.** LOD0 is seen up close in the game. LOD1 and LOD2 keep every piece of it, only simpler. LOD3 keeps every shape you can still make out.
- **Triangles** go where the outline or the light needs them. These are the most a model may use:

| class | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| sheet: paper, mats, decals | 500 | 160 | 50 | 12 |
| simple: bottles, switches | 1,500 | 800 | 350 | 120 |
| furniture | 8,000 | 4,000 | 1,600 | 500 |
| device: machines, lamps | 12,000 | 5,000 | 2,200 | 700 |
| complex: needs a reason in `budget_why` | 35,000 | 15,000 | 6,000 | 2,000 |

## Handing in

A folder `remakes/GROUP/NAME/` (or `remakes/SR2-00123/`) with:

- `shape.py`, `paint.py`, `model.json` and your corrected `plan.json`. They rebuild the model in minutes, so the big model files stay out of here. You may link them in `files`.
- three to eight pictures as webp or jpg, at most 1600 pixels: front, back, original beside new, close-ups
- `status.json`:

```json
{
 "what": "32-police-station/desk-lamp",
 "status": "finished",
 "by": "your GitHub name",
 "class": "device",
 "triangles": [21400, 7300, 1900, 520],
 "pictures": ["beside.webp", "front.webp", "back.webp"],
 "note": "",
 "files": ""
}
```

`status` is `finished` when all checks pass and it holds up beside the photos. Use `fixes` and say in `note` what is open if not.

Run `python tools/check_remake.py remakes/GROUP/NAME`, then open a pull request with `Closes #ISSUE` in the text. Do not change anything in `data/`: it updates itself after the merge. No personal data, computer names or folder paths in any file.
