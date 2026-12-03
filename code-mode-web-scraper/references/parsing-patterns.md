# Code Mode Parsing Patterns

Load this reference only when implementing the final deterministic parser.

## Parse Repeated Markdown Blocks

Split on the most stable record boundary, then extract fields independently:

```js
const rows = markdown
  .split(RECORD_BOUNDARY)
  .map(block => {
    const title = block.match(TITLE_PATTERN);
    const price = block.match(PRICE_PATTERN);
    const url = block.match(URL_PATTERN);
    if (!title || !price || !url) return null;
    return {
      title: title[1].trim(),
      price: Number(price[1].replaceAll(",", "")),
      url: new URL(url[1], origin).href,
    };
  })
  .filter(Boolean);
```

Prefer a heading plus direct link as the record boundary. Avoid splitting on generic words such as `Price` that also occur in navigation and filters.

## Extract Embedded JSON Arrays

When HTML contains an assignment such as `const products = [...]`, scan brackets while respecting quoted strings:

```js
function extractJsonArray(html, marker) {
  const start = html.indexOf("[", html.indexOf(marker));
  if (start < 0) throw new Error(`Missing ${marker}`);

  let depth = 0;
  let inString = false;
  let escaped = false;

  for (let i = start; i < html.length; i++) {
    const char = html[i];
    if (inString) {
      if (escaped) escaped = false;
      else if (char === "\\") escaped = true;
      else if (char === '"') inString = false;
    } else if (char === '"') inString = true;
    else if (char === "[") depth++;
    else if (char === "]" && --depth === 0)
      return JSON.parse(html.slice(start, i + 1));
  }

  throw new Error(`Unterminated ${marker}`);
}
```

Use the same pattern with braces for an embedded object. Prefer `JSON.parse` over evaluating page JavaScript.

## Parse JSON-LD

```js
const objects = [...html.matchAll(
  /<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi
)].flatMap(match => {
  try {
    const value = JSON.parse(match[1]);
    return Array.isArray(value) ? value : [value];
  } catch {
    return [];
  }
});
```

Flatten `@graph` arrays before selecting products, offers, vehicles, articles, or other entities.

## Normalize Numbers

```js
function numberFromText(value) {
  if (value == null) return null;
  const text = String(value).trim().toLowerCase();
  const match = text.match(/-?[\d,.]+/);
  if (!match) return null;
  const number = Number(match[0].replaceAll(",", ""));
  if (!Number.isFinite(number)) return null;
  if (text.includes("k")) return Math.round(number * 1000);
  if (text.includes("m")) return Math.round(number * 1000000);
  return number;
}
```

Do not apply suffix multiplication to currency abbreviations unless the source explicitly uses them.

## Normalize Shipping

```js
function shippingFromText(text) {
  if (!text) return { shipping_fee: null, delivery_location: null };
  if (/free shipping|free delivery/i.test(text))
    return { shipping_fee: 0, delivery_location: null };

  const match = text.match(/\$([\d,]+)\s+(?:shipping|delivery)(?:\s+to\s+(.+))?/i);
  return match
    ? {
        shipping_fee: Number(match[1].replaceAll(",", "")),
        delivery_location: match[2]?.trim() || null,
      }
    : { shipping_fee: null, delivery_location: null };
}
```

Keep shipping metadata separate from city, state, product price, and seller location.

## Validate Records

```js
function isValidListing(row) {
  return Boolean(
    row.url &&
    row.title &&
    Number.isFinite(row.price) &&
    row.price > 0
  );
}
```

Add domain-specific invariants only when required. Examples:

```js
const validVehicle =
  /^\d{4}$/.test(String(row.year)) &&
  row.make && row.model &&
  Number.isFinite(row.price) &&
  row.price >= 1000 && row.price <= 500000 &&
  row.price !== row.year &&
  /^https:\/\//.test(row.listing_url);
```

## Deduplicate and Sort

```js
const unique = [...new Map(rows.map(row => [row.url, row])).values()];
unique.sort((a, b) => a.price - b.price || a.mileage - b.mileage);
```

Canonicalize URLs first when tracking parameters create duplicates:

```js
function canonicalUrl(value) {
  const url = new URL(value);
  url.search = "";
  url.hash = "";
  return url.href;
}
```

Preserve query parameters only when they identify a distinct record.

## Follow Pagination with a Bound

```js
const rows = [];
for (let page = 1; page <= maxPages && rows.length < limit; page++) {
  const content = await brightdata.scrape(buildPageUrl(page), {
    format: "markdown",
  });
  const parsed = parsePage(content);
  if (!parsed.length) break;
  rows.push(...parsed);
}
return dedupe(rows).slice(0, limit);
```

Use parallel requests only when page URLs are independent and the combined request can remain inside the MCP timeout. Prefer sequential cursor traversal when each response supplies the next cursor.

## Return Compact Diagnostics

When the parser yields zero records, return evidence rather than the entire document:

```js
return {
  content_length: content.length,
  boundary_count: content.split(RECORD_BOUNDARY).length - 1,
  relevant_lines: content
    .split("\n")
    .filter(line => /price|mileage|product|listing/i.test(line))
    .slice(0, 80),
};
```

Use the diagnostic once, fix the parser, then return final structured records.