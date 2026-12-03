---
name: json-image-prompts
description: This skill should be used when generating or editing images through the image MCP (Nano Banana, FLUX.2, FLUX 3 Klein, Bria FIBO, GPT Image, Seedream, Recraft) and the prompt benefits from structure — product and automotive ads, posters with exact headline text, character or product consistency across shots, and reference-image edits. It supplies the creator-derived JSON brief templates, the extract-image-to-JSON loop, and the MCP payloads and failure fixes.
---

# JSON image prompts for the image MCP

## Purpose

Write image-generation prompts as structured JSON briefs, following the practice of working prompt creators, and send them to the image MCP. The MCP stringifies `input.prompt` automatically, so the brief is passed as an object. JSON is chosen for repeatability and field-level iteration, not because braces improve rendering — the quality comes from itemized, checkable fields.

## When to use

- Building product, automotive, or campaign ads where layout, text, and hardware must be exact.
- Keeping a truck, wheel, product, or character consistent across multiple shots.
- Editing a supplied photo: swapping wheels, shocks, backgrounds, or environments.
- Converting a reference ad photo into an editable spec.
- Any time a prompt must be revised one field at a time instead of rewritten.

For a one-off exploratory image with no exactness requirements, a descriptive prose prompt is equally effective; say so rather than forcing structure.

## Workflow

0. **Source references first when the image shows a specific product, logo or vehicle.** Check the user's files, then `ad-research/references/`, then the brand's own product page or press kit. Download, verify size with `file`, then base64. Full order, quality floor and role table: `references/reference-sourcing.md`. Skip only for pure exploration.
1. **Pick the brief.** Generate: `assets/ad-brief.template.json`. Edit or composite: `assets/edit-brief.template.json`.
2. **Fill placeholders.**
   ```bash
   python3 scripts/promptkit.py fill --template assets/ad-brief.template.json --vars /tmp/vars.json
   ```
   The command prints the finished brief and fails on any unresolved `{{key}}`. `{{wheel_lock}}` and `{{suspension_lock}}` are complete sentences you write; do not rely on the template to add qualifiers.
3. **Reference photos must be base64.**
   ```bash
   python3 scripts/promptkit.py data-uri path/to/reference.jpg
   ```
   Remote URLs in `image_input` fail with `7003 User Input Error`.
4. **Submit** with `execute`: `{"model": "...", "input": {"prompt": <brief>, "image_input": [...] , "aspect_ratio": "4:5"}}`, then poll with `{"job_id": "<uuid>"}`. Exact payloads, polling format, and model table are in `references/mcp-execution.md`.
5. **Reference photo → brief.** Never describe a reference photo from memory. Send it to `google/gemini-2.5-flash` with the extraction instruction, then map its output onto a brief:
   ```jsonc
   {"model":"google/gemini-2.5-flash","input":{"messages":[{"role":"user","content":[
     {"type":"text","text":"Extract all the information from this image and convert it into structured JSON. Return valid JSON only, no prose. Include: subject details and every accessory with brand; environment and ground; lighting direction and quality; camera angle, lens and framing; color palette with hex; all visible text and its placement."},
     {"type":"image_url","image_url":{"url":"https://…"}}]}]}}
   ```
   Map the result: subject + accessories → `product_lock` and `scene.midground`; environment → `scene.foreground/background` and `lighting`; camera → `camera`; visible text → `typography`. See `references/schema.md` for the mapping table.
   The local file works in `image_url` as a base64 data URI from `promptkit.py data-uri`; no upload needed.
   For more than one reference, duplicate the object in `inputs` with `image: 2` and its own role.
   - To vary a photo, fill `edit-brief` with the photo as `image_input` and the spec's subject block in `preserve`.
   - To imitate a photo, copy its camera and lighting blocks into `ad-brief` and change the subject.
   - Extraction alone does not lock identity: without explicit `preserve` entries for grille, badge and plate, those drift (observed: F-250 grille became Bronco-like and the plate turned to "14TUS").

6. **Iterate one field.** Inspect the render against every `product_lock` / `preserve` / `constraints` item, name the failing field, change only that field, resubmit.

## Rules

- Keep API settings outside the brief: aspect ratio, image input, output format, resolution.
- Itemize preservation claims (body, paint, badge, grille, plate, crop); one vague sentence does not lock identity.
- Give each reference image a role and a priority.
- Quote on-image text exactly, place it, and cap it at three words.
- Name real camera and lighting values (24mm, low hero angle, warm low sun from camera left) instead of adjectives like cinematic.
- Avoid Seedream, Qwen, Pruna, and Krea (above `creativity=raw`) for exact copy: their rewriting layers mangle JSON and headlines.
- Do not claim JSON improves quality; it improves control, reuse, and revision.

## Resources

- `references/schema.md` — field-by-field roles, iteration protocol, ad defaults.
- `references/creator-practice.md` — the creator loop, the techniques that change outcomes, and honest limits with sources.
- `references/mcp-execution.md` — request shapes, operational gotchas, model selection, failure triage.
- `assets/ad-brief.template.json`, `assets/edit-brief.template.json` — fill-in briefs.
- `scripts/promptkit.py` — `fill`, `data-uri`, `selftest`.
