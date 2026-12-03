---
name: tavus-listing-proposal-video
description: This skill should be used when creating a realistic seller-facing real-estate listing proposal video with Tavus, especially a personalized pre-listing introduction or short listing consultation that scrolls through a public proposal website while a named agent speaks on screen. It covers research-grounded scripting, property imagery, scrollable proposal design, Tavus background scrolling, natural pacing, upload, transcription, and visual verification.
---

# Tavus Listing Proposal Video

## Purpose

Create a seller-specific Tavus video that resembles a real listing consultation rather than an anonymous advertisement. Present a named agent, address named sellers, show the actual property, scroll through a substantive proposal website, and verify the final narration and visuals.

## Non-negotiable standard

- Research real listing-presentation language before drafting.
- Introduce the agent by name and brokerage.
- Address the sellers by name when available; invent clearly fictional names for a demonstration when necessary.
- Center the seller's timing, priorities, and desired outcome before discussing the agent.
- Use verified property facts and actual property imagery.
- Never fabricate comparable-sale figures, market statistics, credentials, transaction history, testimonials, or brokerage affiliations.
- Use Tavus `background_url` with native website scrolling. Do not flatten the proposal into one screenshot.
- Use Tavus's native circular presenter treatment. Do not manually crop a full-screen avatar into a circle unless Tavus cannot render the requested layout.
- Verify the actual video, transcript, duration, and hosted file before delivery.

## Workflow

### 1. Establish the participants and property

Collect or resolve:

- Seller names
- Agent name
- Brokerage name
- Property address
- Target duration and aspect ratio
- Publicly usable property photos
- Verified market or property facts

For a fictional demonstration, create plausible names and a fictional brokerage. Avoid a real brokerage unless the user supplied or authorized it. State in delivery that the identities are fictional.

### 2. Ground the conversation in real practice

Read `references/listing-presentation-research.md` before writing the script. Use the actual appointment sequence demonstrated there:

1. Thank the sellers for the opportunity.
2. Establish their timing, priorities, and definition of success.
3. Preview comparable sales and current competition.
4. Explain that pricing is a recommendation supported by evidence.
5. Preview a specific marketing rollout.
6. Invite a discussion or next step without pressure.

Avoid generic copy such as “Inside, you’ll find,” “unlock your property’s potential,” or unsupported luxury language.

### 3. Write a short human script

Target 55–75 words and a natural 135–155 spoken words per minute. Treat duration as a consequence of comfortable delivery, not a number to hit by accelerating speech. Write for a direct conversation with the owners, not for a property advertisement.

Use this structure:

> Hi, [seller names]. I’m [agent name], with [brokerage]. Thank you for inviting me to prepare a plan for your property at [property address]. Before we talk about price, I’d like to understand your timing... your priorities... and what a successful sale looks like for you. Then, I’ll walk you through the comparable sales, my pricing recommendation, and exactly how I’d market your property. Let’s take a look together.

Use short sentences and punctuation that creates audible pauses. Put a period after the seller greeting and agent introduction. Use commas around the brokerage phrase. Use ellipses only for deliberate pauses between seller priorities. Read the script aloud mentally; split any sentence that requires rushing. Prefer “your property at [address]” or “your home at [address]” over treating the street address as the subject.

Prefer Tavus's face-native voice by passing `script`; use external audio when a specific voice, slower speaking rate, or proper-noun pronunciation requires control.

### 4. Build the scrollable proposal

Copy `assets/proposal-template.html` to a temporary working file and replace every `{{TOKEN}}`. Remove unavailable sections rather than leaving placeholders.

Use this page order:

1. Personalized cover: seller names, property address, agent, brokerage
2. Seller goals: timing, priorities, successful outcome
3. Property story: actual exterior/interior photography and specific strengths
4. Pricing with evidence: sold comps, active competition, pricing scenarios
5. Marketing rollout: prepare, launch, manage
6. Next step: concise agent commitment

Keep each section at least one viewport tall so Tavus has meaningful content to scroll. Leave the lower-left area visually quiet because Tavus commonly places the circular presenter there. Place the final call-to-action in the top third of the last section; Tavus may stop as soon as it reaches the page bottom. Use no unverified numbers; label the analysis categories when verified figures are unavailable.

Upload the page and images to stable public HTTPS URLs. For Wifski HTML, always use `write_file_base64` with `content_type: "text/html; charset=utf-8"`. Never use `write_file` for HTML because it stores no MIME metadata and Tavus may receive `application/octet-stream`. Use the correct image MIME type for every photo.

### 5. Verify the webpage before spending a render

Open the public page in a 1280×720 browser viewport. Capture and inspect at least:

- Cover
- One middle section
- Final section

Reject duplicate text, blocked images, clipping, unreadable contrast, missing seller/agent names, or content hidden beneath the expected lower-left presenter.

### 6. Generate with Tavus native scrolling

Use `tavus_generate_video` with:

```json
{
  "replica_id": "<face-id>",
  "script": "<seller-specific script>",
  "video_name": "<address> listing proposal",
  "background_url": "<public proposal HTML URL>",
  "properties": {
    "background_scroll": true,
    "background_scroll_type": "human",
    "background_scroll_depth": "bottom",
    "start_with_wave": false
  }
}
```

Omit `background_scroll_return` by default. Tavus documentation describes string values, while deployed Wifski/Tavus validation has also required a Boolean; sending the wrong type fails the request. Use it only after the active tool schema and a live request agree on the accepted type.

Prefer `background_url` for proposal walkthroughs. Use `background_source_url` only for a tested public video background; it is not the right default for a scrollable listing presentation.

Poll `tavus_get_video` until `ready` or `error`. Treat a generic Tavus error as evidence to inspect the page/media URLs and request fields; do not silently substitute another avatar provider.

### 7. Normalize timing only after Tavus renders

Inspect the native output first. Calculate spoken pace as `word_count / duration_minutes`. Keep 135–155 WPM for a calm seller consultation.

Do not shorten a Tavus render merely to hit a round duration. If speech exceeds 155 WPM, slow the entire lip-synced render by increasing the target duration:

```bash
python3 scripts/normalize_video.py INPUT.mp4 OUTPUT.mp4 --duration 28
```

The script uniformly adjusts video and audio speed, preserves lip sync, produces 25 fps H.264/AAC, and uses upload-friendly compression. Speed up the render only when the user explicitly requires an exact shorter duration and accepts the faster delivery. Never add several seconds of silence to simulate a natural pace.

### 8. Verify the final artifact

Perform all checks:

- Confirm the requested duration, resolution, codecs, and frame rate.
- Calculate and report spoken words per minute; reject delivery above 155 WPM unless the user explicitly requested a fast read.
- Inspect a preview grid spanning the entire video.
- Confirm that Tavus visibly scrolls through multiple proposal sections.
- Confirm that the circular presenter stays clear of important content.
- Confirm that the last section's main call-to-action—not only its eyebrow label—appears before the scroll stops.
- Upload the final video to stable storage.
- Transcribe the uploaded video.
- Compare the transcript with the approved script, including names and address.
- Compare proper nouns phonetically, not only semantically. If the agent, brokerage, seller, street, or city is mispronounced or mistranscribed, regenerate with pronunciation-adjusted text or a controlled `audio_url`.
- Open the final public URL to confirm availability.

### 9. Deliver concisely

Provide:

- Final video URL
- Agent, brokerage, and seller names used
- Exact duration
- Verification result
- Research sources used
- A clear note when names or brokerage are fictional

Do not describe an unverified render as complete.
