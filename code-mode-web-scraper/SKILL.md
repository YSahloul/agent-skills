---
name: code-mode-web-scraper
description: This skill should be used when extracting, filtering, comparing, or structuring live web data through the scraper MCP, especially when the user asks to use Code Mode, write a parser dynamically, scrape a filtered URL, return structured JSON, compare prices, handle pagination, or determine whether markdown, HTML, embedded JSON, or browser rendering is needed.
---

# Code Mode Web Scraper

## Purpose

Use the scraper MCP to fetch live data and return the requested structure in as few tool calls as possible. Prefer direct Web Unlocker scraping and deterministic JavaScript parsing over permanent Scraper Studio collectors, background jobs, or browser rendering.

## Core Workflow

1. Define the requested records, filters, output fields, sort order, and result limit.
2. Build the most specific source URL possible. Encode filters such as query, category, location, year, price, mileage, radius, shipping, or sort order in the URL.
3. Call the scraper MCP `scrape` tool with `format: "markdown"` when the page structure is unknown.
4. Inspect the returned sample for repeated record boundaries, field labels, URLs, totals, and pagination. Do not treat an inspection sample as the final answer.
5. If markdown contains the required fields, call `execute` with one async JavaScript function that fetches, parses, normalizes, validates, deduplicates, sorts, limits, and returns final JSON.
6. If markdown omits required records or relationships, repeat the inspection with `format: "html"`. Prefer embedded JSON, JSON-LD, hydration state, or inline arrays over HTML selectors and text regexes.
7. Use browser rendering only when Web Unlocker markdown and HTML both lack the required data or when a real interaction is unavoidable.
8. Return the final structured result from the MCP tool call. Avoid exposing trigger IDs, polling mechanics, raw page dumps, or intermediate diagnostics unless explicitly requested.

## Tool Selection

Use the mounted scraper tools directly:

- Use `mcp__scraper_scrape` for a single page returned as markdown or HTML.
- Use `mcp__scraper_execute` for dynamic JavaScript, multi-page fetches, parsing, filtering, joining, validation, sorting, and compact structured output.
- Use `mcp__scraper_search` only to discover Scraper Studio `c_...` collectors or Bright Data `gd_...` datasets. Do not use it as web search.
- Use `mcp__scraper_browser_html`, `browser_inspect`, or `browser_shot` only after direct scraping fails for a browser-specific reason.

## Bright Data Dataset Modes

Distinguish collection from discovery before calling a `gd_...` dataset:

- Use collection for known entity URLs such as an individual product, profile, post, or listing.
- Use discovery for search, category, seller, location, or results-page URLs that must yield multiple entities.

Do not send a search/category URL through ordinary collection mode. Discovery is asynchronous and requires:

```js
const trigger = await api.request({
  method: "POST",
  path: "/datasets/v3/trigger",
  query: {
    dataset_id,
    type: "discover_new",
    discover_by: "url",
    include_errors: "true",
    limit_per_input: limit,
  },
  body: [{ url: searchOrCategoryUrl }],
});
```

Poll `GET /datasets/v3/progress/<snapshot_id>` until `status` is `ready`, then fetch `GET /datasets/v3/snapshot/<snapshot_id>?format=json`.

Treat `discover_by` as dataset-specific. Check current official documentation or use the API's validation error to identify supported values; common values include `url` and `keyword`. After discovery, remove error rows, sold/dead records when inappropriate, unrelated results, and duplicate entity URLs.

For Facebook Marketplace dataset `gd_lvt9iwuh6fbcwmx1a`, use `type: "discover_new"` and `discover_by: "url"` with a Marketplace search/category URL. Ordinary collection mode accepts direct `/marketplace/item/<id>` URLs only.

Keep `custom_output_fields` narrow to prevent oversized snapshots.


## Inspection Rules

Start with a bounded inspection:

```js
async () => {
  const content = await brightdata.scrape(url, { format: "markdown" });
  return content.slice(0, 12000);
}
```

Inspect only enough content to identify structure. If the relevant section occurs later, return matching lines or bounded snippets instead of the full page.

Switch to HTML when scripts or field relationships matter:

```js
async () => {
  const html = await brightdata.scrape(url, { format: "html" });
  const terms = ["price", "listing", "product", "vehicle"];
  return Object.fromEntries(terms.map(term => {
    const index = html.toLowerCase().indexOf(term);
    return [term, index < 0 ? null : html.slice(Math.max(0, index - 400), index + 1200)];
  }));
}
```

## Final Code Mode Contract

Write one deterministic program after identifying the structure:

```js
async () => {
  const source = await brightdata.scrape(url, { format: "markdown" });
  const rows = parseRecords(source)
    .map(normalizeRecord)
    .filter(isValidRecord);

  return [...new Map(rows.map(row => [row.url, row])).values()]
    .sort((a, b) => a.price - b.price)
    .slice(0, limit);
}
```

Keep parsing deterministic. Use string operations, regular expressions, URL parsing, and `JSON.parse`; do not ask an LLM to interpret each row.

## Output Requirements

Return only requested and useful fields. Normalize common representations:

- Convert currency strings to numeric values.
- Convert abbreviated quantities such as `9.4k` to `9400`.
- Separate shipping fee from delivery destination.
- Resolve relative URLs against the source origin.
- Represent absent optional fields as `null` or omit them; never shift adjacent values into the wrong field.
- Deduplicate by a stable identifier or canonical URL.
- Sort with numeric comparison, not formatted strings.

Validate trust-boundary data before returning it:

- Require identifiers and direct URLs when records represent listings or products.
- Require numeric price when price comparison is requested.
- Reject impossible or obviously mis-mapped values.
- Preserve source attribution.

## Pagination and Scope

Treat the initial page as a fast default, not a hard limit. Inspect the response for page numbers, offsets, cursors, next links, total counts, or embedded load-more endpoints.

Fetch more pages only to satisfy the requested limit:

```text
specific filters → first page → enough records? return
                              → otherwise fetch next pages → stop at limit
```

Do not crawl an entire catalog unless explicitly requested. For live comparison, prefer the source's sort order and retrieve a bounded set such as 20–50 results.

## Browser Escalation

Escalate to browser rendering only when direct scraping proves insufficient. Name the missing capability before escalating: JavaScript-only network payload, interaction-dependent data, session cookie, CAPTCHA, or lazy content unavailable through direct requests.

If browser rendering is blocked but Web Unlocker succeeds, keep Web Unlocker. Browser rendering is not automatically more capable.

## Failure Handling

On timeout, retry one identical direct request when caching or transient latency can make the second call succeed. After one retry, change the approach or report the exact blocker.

On malformed parsing, return a compact diagnostic showing unmatched boundaries or field snippets, fix the parser, and rerun. Never present partial inspection output as a completed structured result.

Load `references/parsing-patterns.md` when implementing markdown parsers, embedded JSON extraction, pagination, shipping normalization, or validation.