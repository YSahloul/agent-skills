# Creator practice behind these briefs

Distilled from 50+ creator sources (YouTube transcripts, X posts, blogs, prompt libraries). Full corpus: `/Users/yousefsahloul/dev/projects/mcp_servers/ad-research/json-prompting/creators/`.

## The loop creators actually run

1. **Photo → JSON.** Send the reference to a vision model: "Extract all the information from this image and convert it into structured JSON." (AI Master, Phylux, OpenArt, @alex_verem; @alex_verem's 119k-view post adds composition, palette, lighting, typography, hands, background and generation parameters).
2. **Edit one field.** Paste the JSON back with "Modify this image based on the following JSON." Change one value; leave the rest untouched. (AI Master armchair ivory→burgundy; Phylux dress color and hair length; Nate B. Jones "stable handles").
3. **Reuse the style block.** Extract only photography settings (lighting, lens, grain, grade, film stock) and apply to a different subject. (AI Master, Phylux)
4. **Lock identity.** A verbatim character/product block pasted into every scene; vary only scene, lighting, outfit. (AI Master character bible, dharani `identity_lock`, Media.io `character_id`)
5. **Vary at scale.** fofr's prefix: "Generate a new image with SIGNIFICANTLY different nouns, objects, color palette and pose compared to the JSON below. CRITICAL: Strictly preserve the original 'vibe', 'aesthetic', and 'mood'."

## Techniques that change outcomes

- **Itemize preservation.** `preserve[]` lists beat one sentence: body, paint, badges, grille, plate, crop.
- **Give references roles and priority.** Media.io: `inputs[{image, role}]` + `priority[]`. Apatero adds numeric weights; identity highest.
- **Layer the scene.** Separate `foreground` / `midground` / `background`; nested `camera` and `lighting` rigs (dharani, BackdropBoost, DualView).
- **Realism = camera behavior, not the word "photorealistic".** Name lens, aperture, light direction, and the flaws: dust, uneven white balance, JPEG artifacts, visible pores (@tobiasfendt_, @EXM7777, dharani anti-AI).
- **Typography is its own block.** Exact quoted copy, placement, font character, alignment, word cap (VigoZhao mono-noir, horushe Swiss).
- **Keep constraints short and specific.** Long generic negative lists dilute; target the failure you saw.
- **One master template + variables.** Style system fixed, case values swapped (VigoZhao `environment_variables`, horushe `example_cases`, Sebastien Jefferies project template).

## Honest limits

- Creators do not agree that JSON beats prose. Chris Green: better reuse and iteration, not a better image. Chase Jarvis A/B on Nano Banana: essentially identical outputs. Nate B. Jones: use schemas for exact marketing output, prose for open-ended creativity.
- No controlled study isolates brace syntax from prompt decomposition. The measurable gains come from itemized, checkable fields.
- A reference image in JSON form does not lock identity by itself; identity comes from the image plus explicit `preserve`.
