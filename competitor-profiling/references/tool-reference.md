# MCP Tool Reference for Competitor Profiling

Quick reference for the scraping tools (`web_search`, `read`, scraper MCP) and DataForSEO MCP tools used in competitor profiling.

## Contents
- Scraping Tools (search, fetch, blocked pages)
- DataForSEO Tools (SEO & market data)
- Recommended Execution Order
- Error Handling

---

## Scraping Tools

Default to `web_search` + `read`. Escalate a page to the scraper MCP only when `read` fails on it.

### web_search
**Purpose**: Find content about a competitor that isn't on their own site, and find pages on their site.
**When to use**: Review pages, press coverage, funding news, competitor mentions; locating a page `read` couldn't guess.
**Example queries**:
- `"[Competitor Name]" site:g2.com`
- `"[Competitor Name]" review`
- `"[Competitor Name]" funding OR raised`
- `site:[domain] pricing`

### read (URL)
**Purpose**: Fetch one public page as clean text/markdown. The default for every page.
**Site mapping**: `read https://[domain]/sitemap.xml` (or the sitemap listed in `/robots.txt`) to discover URLs. No sitemap? Read the homepage and follow its nav links, then probe common paths (see table under Alternative SEO Source).
**Tip**: Read the homepage first — it reveals positioning, audience, and social proof in one shot, and its nav gives the real paths for pricing, features, and about.

### Scraper MCP (`mcp__scraper_execute`) — blocked pages only
**Purpose**: Fetch a page through Bright Data Web Unlocker when a plain fetch is blocked.
**When to use**: `read` returns empty content, an error/"access denied"/CAPTCHA/bot-challenge page, or JavaScript placeholders (blank prices, "0" counters). Review sites (G2, Capterra, TrustRadius) usually block plain fetches; go straight to the scraper for them if `read` fails once.
**Call**:
```js
async () => {
  const r = await codemode.request({
    method: "POST",
    path: "/v1/scrape",
    body: { url: "https://[blocked-page]", format: "markdown" },
  });
  return r.data;
}
```
**Several blocked pages**: fetch them in one call with `Promise.all` and return `{ url: content }`.
**Structured data**: when markdown drops what you need (pricing tables, embedded JSON-LD), request `format: "html"` and parse it inside the same script; return only the extracted fields.
**Saving**: the script returns content to you; write it to the raw `scrapes/` or `reviews/` folder yourself.

---

## DataForSEO MCP Tools

### Domain-Level Intelligence

#### backlinks_summary
**Purpose**: Get domain authority, total backlinks, referring domains, spam score.
**Input**: Target domain (e.g., `competitor.com`)
**Key metrics**: `domain_rank`, `total_backlinks`, `referring_domains`, `backlinks_spam_score`

#### backlinks_referring_domains
**Purpose**: List top referring domains — shows where their link equity comes from.
**Input**: Target domain + limit
**Key metrics**: Per-domain: `rank`, `backlinks`, `domain` name

#### dataforseo_labs_google_domain_rank_overview
**Purpose**: Organic search overview — traffic, keywords, traffic value.
**Input**: Target domain
**Key metrics**: `organic_count` (keywords), `organic_traffic` (estimated monthly), `organic_cost` (traffic value in $)

#### dataforseo_labs_google_ranked_keywords
**Purpose**: What keywords a domain ranks for, with positions.
**Input**: Target domain
**Key metrics**: Per-keyword: `keyword`, `position`, `search_volume`, `url` (ranking page)
**Tip**: Sort by traffic to find their highest-value keywords.

#### dataforseo_labs_google_keywords_for_site
**Purpose**: Keywords relevant to a domain — broader than ranked keywords, includes opportunities.
**Input**: Target domain
**Key metrics**: `keyword`, `search_volume`, `competition`, `cpc`

### Competitive Analysis

#### dataforseo_labs_google_competitors_domain
**Purpose**: Find a domain's closest organic competitors by keyword overlap.
**Input**: Target domain
**Key metrics**: `domain`, `avg_position`, `intersections` (shared keywords), `full_domain_rank`
**Tip**: May reveal competitors the user hasn't considered.

#### dataforseo_labs_google_domain_intersection
**Purpose**: Find keywords where two domains both rank — shows direct competition.
**Input**: Two target domains
**Key metrics**: `keyword`, position for each domain, `search_volume`
**Tip**: Use this to compare the user's domain vs. each competitor.

#### dataforseo_labs_google_relevant_pages
**Purpose**: Find a domain's most important pages by organic traffic.
**Input**: Target domain
**Key metrics**: `page`, `metrics` (traffic, keywords per page)
**Tip**: Reveals their content strategy — which pages drive the most value.

### Technology Detection

#### domain_analytics_technologies_domain_technologies
**Purpose**: Detect the technology stack a domain uses.
**Input**: Target domain
**Key metrics**: Technologies grouped by category (CMS, analytics, marketing, payments, etc.)

### Backlink Deep Dive

#### backlinks_backlinks
**Purpose**: List individual backlinks to a domain.
**Input**: Target domain + limit
**Key metrics**: `url_from`, `url_to`, `anchor`, `domain_from_rank`, `is_new`

#### backlinks_bulk_ranks
**Purpose**: Compare domain ranks across multiple domains at once.
**Input**: Array of target domains
**Key metrics**: `domain_rank` per domain
**Tip**: Use this for the summary comparison table.

---

## Recommended Execution Order

### Quick Scan (per competitor)

```
1. read sitemap.xml (or homepage nav) → get site URLs
2. In parallel:
   a. read → homepage
   b. read → pricing page
   c. dataforseo_labs_google_domain_rank_overview → organic metrics
   d. backlinks_summary → domain authority
3. Any page blocked → scraper MCP /v1/scrape
4. Synthesize into abbreviated profile
```

### Deep Profile (per competitor)

```
1. read sitemap.xml (or homepage nav) → get site URLs
2. In parallel (batch 1 — scraping, read; blocked pages → scraper MCP):
   a. homepage
   b. pricing page
   c. features page(s)
   d. about page
   e. customers/case studies page
   f. integrations page
3. In parallel (batch 2 — SEO data):
   a. dataforseo_labs_google_domain_rank_overview
   b. dataforseo_labs_google_ranked_keywords
   c. backlinks_summary
   d. backlinks_referring_domains
   e. dataforseo_labs_google_relevant_pages
   f. dataforseo_labs_google_competitors_domain
4. In parallel (batch 3 — optional extras):
   a. domain_analytics_technologies_domain_technologies
   b. web_search → G2/Capterra review URLs, then read (blocked → scraper MCP)
   c. dataforseo_labs_google_domain_intersection (vs. user's domain)
5. Synthesize into full profile
```

### Multi-Competitor (3+ competitors)

```
1. Read all competitor sitemaps / homepages in parallel
2. Scrape all homepages in parallel, then pricing pages in parallel
3. Pull domain_rank_overview for all in parallel
4. Pull backlinks_bulk_ranks for all at once
5. Build profiles in sequence (synthesis requires focus)
6. Build summary comparison last
```

---

## Error Handling

| Issue | Action |
|-------|--------|
| `read` returns empty/blocked/JS placeholders | Re-fetch through scraper MCP `/v1/scrape`; try `format: "html"` if markdown is still missing data |
| Pricing page not found in map | Search for `/pricing`, `/plans`, `/packages` — some sites use different paths |
| DataForSEO returns no data for domain | Domain may be too new or too small — note "insufficient data" in profile |
| Rate limits hit | Space out requests; prioritize highest-value data first |
| Review page blocked | Scraper MCP `/v1/scrape` on the review URL; still blocked → `web_search` for alternative review sources |

---

## Alternative SEO Source (no DataForSEO)

If DataForSEO is not connected, use whichever SEO data source is (Ahrefs or Semrush MCP, Ubersuggest MCP, or similar). Scraping is the same in both cases. The tool mapping below uses Ubersuggest MCP as the worked example; the same fields map onto the others. If no SEO source is connected, mark SEO metrics unavailable — never estimate them.

### When to use each source

| Capability | Primary (preferred) | Alternative |
|---|---|---|
| SEO metrics | DataForSEO MCP | Ubersuggest MCP |
| Backlink data | DataForSEO backlinks tools | Ubersuggest `backlinks_overview` + `linking_domains` |
| Technology detection | `domain_analytics_technologies_domain_technologies` | Not available |

Check which MCPs are available at the start of each session and select accordingly. If both are available, prefer DataForSEO.

---

### Finding pages without a sitemap

When the site has no sitemap, probe common paths with `read`:

| Page type | Paths to try |
|---|---|
| Homepage | `https://[domain]/` |
| Pricing | `/pricing`, `/plans`, `/packages`, `/pricing-plans` |
| About | `/about`, `/about-us`, `/company`, `/team` |
| Features / Product | `/features`, `/product`, `/platform`, `/solutions` |
| Customers | `/customers`, `/case-studies`, `/clients`, `/success-stories` |
| Integrations | `/integrations`, `/apps`, `/connect` |
| Blog | `/blog`, `/resources`, `/insights` |

Read the homepage first. Its nav links often reveal the actual paths for pricing, features, and about pages — use those instead of guessing.

---

### Ubersuggest MCP Tools (alternative to DataForSEO)

Mapping from DataForSEO equivalents:

#### domain_overview
**DataForSEO equivalent**: `dataforseo_labs_google_domain_rank_overview`
**Purpose**: Domain-level organic traffic estimate, keyword count, domain score, and backlink summary in one call.
**Input**: `root_domain` (e.g. `competitor.com`), `country` (default: `us`)
**Key metrics**: `domain_score`, `organic_monthly_traffic`, `organic_keywords`, `paid_keywords`

#### backlinks_overview
**DataForSEO equivalent**: `backlinks_summary`
**Purpose**: Domain authority, total backlinks, referring domains count.
**Input**: `root_domain`
**Key metrics**: `domain_authority`, `total_backlinks`, `referring_domains`

#### linking_domains
**DataForSEO equivalent**: `backlinks_referring_domains`
**Purpose**: List of top domains linking to the target — shows where link equity comes from.
**Input**: `root_domain`

#### domain_keywords
**DataForSEO equivalent**: `dataforseo_labs_google_ranked_keywords`
**Purpose**: Keywords the domain ranks for, with position and estimated search volume.
**Input**: `root_domain`, `country`
**Tip**: Sort by traffic to find their highest-value keywords.

#### domain_top_pages
**DataForSEO equivalent**: `dataforseo_labs_google_relevant_pages`
**Purpose**: Pages driving the most organic traffic — reveals content strategy.
**Input**: `root_domain`, `country`

#### competitors (Ubersuggest)
**DataForSEO equivalent**: `dataforseo_labs_google_competitors_domain`
**Purpose**: Find organic competitors by keyword overlap — may surface rivals the user hasn't considered.
**Input**: `root_domain`, `country`

---

### Recommended Execution Order (Ubersuggest)

#### Quick Scan (per competitor)

```
1. read competitor homepage → extract nav links to find real page paths
2. In parallel:
   a. read pricing page (from nav or probe /pricing)
   b. domain_overview → traffic + keyword count + domain score
   c. backlinks_overview → domain authority
3. Synthesize into abbreviated profile
```

#### Deep Profile (per competitor)

```
1. read homepage → extract nav links
2. In parallel (scraping, read; blocked pages → scraper MCP):
   a. pricing page
   b. features/product page
   c. about page
   d. customers/case studies page
   e. blog index (content strategy signals)
3. In parallel (SEO data):
   a. domain_overview
   b. backlinks_overview
   c. domain_keywords
   d. domain_top_pages
   e. linking_domains
   f. competitors
4. Synthesize into full profile
```

#### Multi-Competitor (3+ competitors, alternative stack)

```
1. read all homepages in parallel
2. read pricing pages in parallel (use paths from homepage navs)
3. Pull domain_overview for all in parallel
4. Pull backlinks_overview for all in parallel
5. Build profiles in sequence; build summary last
```

### Error Handling (alternative SEO source)

| Issue | Action |
|---|---|
| `read` returns empty or an error page | Try the `https://www.[domain]/` variant; still failing → scraper MCP `/v1/scrape` |
| Pricing page not found at common paths | Check homepage nav for a pricing link, then `web_search` `site:[domain] pricing` before giving up |
| Dynamic content shows as "0" or blank | JavaScript-rendered counters (headcount, client counts, live stats) return placeholders via `read` — re-fetch through the scraper MCP; if still blank, flag as "JS-rendered, value unconfirmed" in the profile |
| Ubersuggest returns no data for domain | Domain may be too new or too small — note "insufficient data" in profile |
| Ubersuggest tool not available | Check MCP connection; fall back to `read` of competitor's SEO/press pages for qualitative signals only |
