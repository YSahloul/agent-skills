# Sourcing reference images

A brief without references re-describes hardware from memory, which is how wheels grow spokes, stabilizers become one cylinder, and brand marks come out unreadable. Source references before writing the brief whenever the image must show a specific product, logo, vehicle, or a specific photographic style.

## Source order

1. **User-supplied files.** Ask for the product photos and logo files when the job involves their own inventory. Highest authority, no licensing question.
2. **Local corpus.** `/Users/yousefsahloul/dev/projects/mcp_servers/ad-research/references/` holds real published automotive ads already vetted for style and composition:
   - `roughcountry-headon-dusk.jpg`, `roughcountry-f250-silhouette.jpg` — low-angle truck campaign photography
   - `bds-print-ad.jpg`, `bds-billboard.jpg`, `bds-logo.jpg` — suspension brand layout and mark
   - `uswheel-ratrod-ig.png`, `uswheel-stealth-fb.png` — small aftermarket wheel brand, paid social
   - `toyo-committed-cornering.jpg`, `commercial-tire-billboard-jake.jpg` — tire advertising layouts
   Use these for style, camera, and layout reference. Do not reproduce their creative copy or logos in a new ad.
3. **Brand and product pages.** For a specific product or mark, fetch from the manufacturer's own site or press kit (FOX, BDS, American Force, Rough Country). Product-detail photos and transparent PNG logos live there.
4. **Licensed stock.** When no owned asset exists and the shot must be believable, use a licensed stock library and record the license.

Never lift a competitor's ad creative into a delivered image. Reuse its camera and lighting structure, not its copy, marks, or layout.

## Bringing a reference in

```bash
curl -L -o /tmp/ref-wheel.jpg "https://manufacturer.example/wheel.jpg"
file /tmp/ref-wheel.jpg                     # check dimensions and format
python3 scripts/promptkit.py data-uri /tmp/ref-wheel.jpg
```

- Minimum usable size is roughly 1200px on the long edge; product details under 800px render mushy.
- Logos: transparent PNG, single mark, high contrast against the background it will sit on.
- **Never pass a remote URL in `image_input`** — it fails with `7003 User Input Error`. Download first, then base64.
- Extraction can also take the base64 data URI in `image_url`, so local files work end to end.

## Assign each reference a job

| Role | Typical source | Priority |
|---|---|---|
| Vehicle identity (body, stance, paint) | user photo or dealer photo | 1 |
| Product detail (wheel, shock, bumper) | brand product page | 2 |
| Logo or brand mark | press kit, transparent PNG | 2 |
| Style or composition | local corpus, licensed stock | 3 |

Rules: one job per reference, roles stated in the brief's `inputs`; Nano Banana wrappers accept **3 images per call**, so pick three and describe the rest. Priority 1 is what must survive; everything else is directional.

## When a reference is not the answer

- Pure exploration: a structural brief alone converges faster than a photo plus a brief.
- Text-heavy layouts: prompt the typography block; reference images of posters drag in their copy.
- If the needed asset does not exist and cannot be licensed, say so and propose generating a neutral product hero instead of inventing a branded one.

## Verification after generation

Compare the render against each reference at 100%: spoke count and center cap, reservoir and bracket placement, stabilizer count, logo spelling and color. Report which elements matched, which drifted, and whether the fix is another field change or a better reference.
