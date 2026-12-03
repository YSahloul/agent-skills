# Calling the image MCP with structured prompts

## Request shapes

Submission returns immediately; poll with the returned `job_id`.

```jsonc
// generate
{"model":"google/nano-banana-pro","input":{"prompt":{...},"aspect_ratio":"4:5","output_format":"png"}}
// edit with reference images (base64, not URLs)
{"model":"google/nano-banana-pro","input":{"prompt":{...},"image_input":["data:image/jpeg;base64,..."]}}
// extract JSON from a photo (text model, not image model)
{"model":"google/gemini-2.5-flash","input":{"messages":[{"role":"user","content":[
  {"type":"text","text":"Extract all the information from this image and convert it into structured JSON. Return valid JSON only."},
  {"type":"image_url","image_url":{"url":"https://..."}}]}]}}
// poll
{"job_id":"<uuid>"}
```

`input.prompt` may be a JSON object or array; the executor stringifies it before calling the provider. Never hand-serialize.

## Hard-won operational facts

- **Remote image URLs in `image_input` fail** with `AiGatewayError: 7003: User Input Error` (reproduced against aidenurbine.com on `google/nano-banana-pro`). Convert the local file with `promptkit.py data-uri <path>`.
- **`image_input` on the Nano Banana wrappers caps at 3 images.** Keep reference sets to 1–3 and give each a role in the JSON `inputs` array.
- **API settings are not prompt fields.** `aspect_ratio`, `image_input`, `output_format`, `image_size`/`resolution` belong in `input`, not inside the JSON brief.
- **Polling output is two JSON documents separated by a blank line**: the job envelope, then the provider result. Split on the first `\n\n` before parsing.
- Background jobs continue without the MCP connection; media lands at `https://image.agenticflows.co/images/<job_id>/1.png`.
- **The returned file extension follows the provider's actual media type, not `output_format`.** Requesting `output_format: "png"` on `nano-banana-pro` has returned `.jpeg` URLs. That is not a failure; do not retry for the extension.
- 4:5 works on `nano-banana-pro`; verify any ratio against the exact model's schema from `search` before relying on it. Use 4:5 for feed, 9:16 for stories/reels, 1:1 for square placements.

## Model choice for ad work

| Need | Model | JSON stance |
|---|---|---|
| Best prompt adherence, text rendering, multi-turn edits | `google/nano-banana-pro` | JSON accepted as text; writer values should be prose sentences |
| Fast iterations | `google/nano-banana-2` / `-lite` | same |
| Multi-subject scenes, independent field edits, open weights | `black-forest-labs/flux-2-pro-preview`, `-max`, `-flex` | officially documented JSON schema |
| Exact placement / poster layout with boxes | `black-forest-labs/flux-3-image-klein` | `<id>` tokens plus `[{id,bbox,desc}]` appended to the prompt |
| Reference edit with reproducible refinement | `bria/fibo-generate-1.5` | JSON-native (VGL); returns `structured_prompt` + `seed` to resend |
| Typography-heavy design, vector output | `recraft/recraftv4-1-pro`, `-vector` | structured prose; colors via API `controls` |
| Extraction / analysis | `google/gemini-2.5-flash` | returns JSON text |

Avoid for strict literal copy: `bytedance/seedream-*` (`enhance_prompt` rewrites), `alibaba/qwen-image-3.0-pro` (`prompt_extend`), `pruna/p-image` (auto-enhancement), `krea/*` above `creativity=raw`. These mangle JSON keys and exact headlines.

## Failure triage

| Symptom | Cause | Fix |
|---|---|---|
| `7003 User Input Error` | remote image URL, bad aspect ratio, oversized prompt | base64 the image, check schema |
| Extra wheel / duplicated part under the truck | weak `product_lock`, no negative on duplicates | add explicit "no extra wheels" to `constraints`, keep `product_lock` itemized |
| Shock looks pasted on | lighting/perspective mismatch in edit brief | extend `match.lighting` and `match.shadows`, add "no edited-in look" to constraints |
| Grille or badge changes during an environment edit | missing preservation list | add `preserve` entries for grille, badge, plate |
| Headline spelled wrong | text not quoted / too many words | one short quoted `typography.headline.text`, `max_words` ≤ 3 |
| Keys appear as visible text | model treats braces as content | flatten the brief to prose for that model |
