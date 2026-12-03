# Listing-presentation research

Use these sources to keep seller-facing videos grounded in actual real-estate practice.

## Actual listing-presentation roleplay

**Real Role Play: Real Listing Presentation That Closes the Deal**  
https://www.youtube.com/watch?v=xryUL0U2F6U

Observed sequence from the transcript:

- Thank the seller for the property tour.
- Ask, “What is most important to you about selling?” before presenting.
- Connect the seller’s answer to timing, carrying costs, or other stated goals.
- Explain confidentiality and the agent’s role.
- Walk through current listings and sold comparables, including why each comp belongs.
- Discuss days on market, original price, sold price, condition, and positioning.
- Present a professional price recommendation while making clear that the seller decides.
- Explain the marketing system with concrete actions: distribution, photography, social promotion, open houses, agent support, and reporting.
- Ask what questions remain, confirm confidence, and propose the next step.

This behavior is conversational and seller-led. It does not begin with a long biography or vague marketing claims.

## Realtor.com seller scripts

**Agent scripts for landing the listing**  
https://www.realtor.com/marketing/wp-content/uploads/2024/04/realtor.com_Agents-Use-these-16-scripts-to-land-the-listing-.pdf

Useful patterns:

- Address the sellers directly.
- Thank them for their time.
- State the meeting’s goal: give them enough information to feel confident about listing and selling.
- Preview professional background briefly, then local market evidence and a marketing plan tailored to the home.
- Invite questions throughout.

Avoid copying the scripts verbatim. Adapt the structure to the actual seller and address.

## Listing-presentation structure

**Highnote Listing Presentation Guide**  
https://highnote.io/ultimate-guide-to-listing-presentation/

Recommended order:

1. Cover with property address and sellers’ names
2. Short agent introduction
3. Local market
4. CMA
5. Home strengths and opportunities
6. Pricing scenarios
7. Marketing plan by channel
8. Marketing timeline
9. Results or relevant case studies
10. Testimonials
11. Communication expectations
12. Next steps

Use only sections supported by verified data. Omit results, testimonials, or numeric scenarios when evidence is unavailable.

## Video positioning

**Reel-E Listing Presentation Video Playbook**  
https://www.reel-e.ai/blog/listing-presentation-video

Useful principle: show the seller how the home will be marketed instead of merely promising “professional marketing.” A short pre-listing video should use actual property imagery and connect the visual proof to the later CMA and marketing discussion.

## Tavus background behavior

**Tavus Background Customizations**  
https://docs.tavus.io/sections/video/background-customizations

For a public website background:

- Set `background_url` to the public proposal page.
- Set `properties.background_scroll` to `true`.
- Choose `human` for pauses or `smooth` for continuous motion.
- Choose `middle` or `bottom` for scroll depth.
- Use `background_scroll_return` values `return` or `halt` when supported.

**Tavus Generate Video API**  
https://docs.tavus.io/api-reference/video-request/create-video

Important distinctions:

- `background_url`: Tavus records and scrolls a website.
- `background_source_url`: Tavus uses a public video file as the background.
- Neither field: full-screen face-only output.
- `transparent_background` requires `fast: true` and produces WebM; fast mode does not support background generation.
