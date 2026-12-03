# Brief schema reference

Two templates: `assets/ad-brief.template.json` (generate) and `assets/edit-brief.template.json` (edit/composite). Fill placeholders with `scripts/promptkit.py fill`.

## Field roles

| Field | Job | Rules |
|---|---|---|
| `task` | One sentence naming the operation | Start with a strong verb: create, replace, combine, transform |
| `variables` / placeholders | Per-shot values | Only values change between shots; never restructure the brief |
| `inputs[]` | Reference roles | `image`, `role`, `priority` (1 = must preserve). Optional in `ad-brief` (empty by default), required for edits |
| `product_lock` / `preserve` | What must not change | 3–8 itemized, checkable claims. Itemize: body, paint, badges, grille, plate, crop |
| `scene.foreground/midground/background` | Spatial layering | One clause per layer; truck normally the midground anchor |
| `camera` | Shot grammar | `shot`, `lens`, `aperture`, `focus`, `framing`. Real focal lengths (24mm, 85mm), not adjectives |
| `lighting` | Physical rig | `key` with direction, `rim`, `fill`, `color_temperature`. Direction matters more than "cinematic" |
| `style` | Look and grade | `look`, `grade`, `realism`. Name real campaign feel, not "masterpiece" |
| `typography` | Rendered text | Quote exact copy, give placement + font character, cap total words at 3 |
| `constraints` | Failure prevention | Target observed failures, phrased positively where possible |
| `inputs[]` | Reference roles | `image`, `role`, `priority` (1 = must preserve) |
| `edit` | Mutation | `operation`, `target`, `replacement` — nothing else |
| `match` | Integration | `perspective`, `lighting`, `shadows` |

## Reference photo → brief

Extract with `google/gemini-2.5-flash` (payload in SKILL.md step 5), then map:

| Extracted field | Goes into | Notes |
|---|---|---|
| subject + accessories (brand, position, color) | `product_lock[]`, `scene.midground` | Itemize per accessory; brand names belong in the lock list |
| environment, ground, weather | `scene.foreground`, `scene.background` | One clause per layer |
| lighting direction, quality, temperature | `lighting.key` / `rim` / `fill` | Keep the direction; drop vague mood words |
| camera angle, framing, lens | `camera.shot` / `framing` / `lens` | Convert "low angle, dominant" into a shot + height |
| palette with hex | `style.grade` or explicit palette field | Hex values help when matching a campaign look |
| visible text and placement | `typography` | Quote exact strings; cap at three words |
| plate, badge, grille, trim | `preserve[]` | Non-negotiable for edits — these drift first |

Two uses:

- **Imitate:** copy `camera` + `lighting` + `style` into `ad-brief`, replace the subject block with yours.
- **Vary:** fill `edit-brief`, pass the photo as base64 `image_input`, put the extracted subject block in `preserve`, and change only `edit.target`.



## Iteration protocol

1. Submit, inspect the render against `product_lock` and `constraints` item by item.
2. Name the failing field (for example `camera.shot` or `product_lock[4]`).
3. Change only that field or constraint; resubmit.
4. Never rewrite the whole brief to fix one defect.

## Ad-work defaults

- Truck ads: 4:5 or 1:1 for paid social, 16:9 when the headline needs negative space.
- Keep the logo under 8% of frame width, corner-placed; full-bleed photo, no header bars.
- Ask for three visible wheels minimum on a three-quarter view; specify "no extra wheels" explicitly.
- For suspension detail shots, name the hardware (reservoir, bracket, stabilizer) so the model has something concrete to mount.
