# Re-run of the October 2026 study with scanner v0.4.0 (November 2026), corrected with v0.5.0 (December 2026)

> **Correction (1 December 2026): the Shopify median is 85, not 80.** This page first reported a Shopify median of 80 and a Wix median of 55 (scanner v0.4.0). Both came from a rule that turned out to be wrong: v0.4.0 sent a GET to each store's declared UCP endpoint and counted HTTP 404 as "not found". These are MCP endpoints, which take JSON-RPC over POST. Scanner v0.5.0 sends them a POST with an MCP `initialize` request instead. Every one of the 59 declared endpoints in the sample answered it with a valid JSON-RPC response: 52 of 52 on Shopify, 6 of 6 on Wix, 1 on WooCommerce. None was "not found", none was inconclusive. So the 5-point Shopify drop was a scanner false negative, not a store change. The corrected figures are below; the superseded v0.4.0 figures are kept and struck through, and the section [The catalog check](#the-catalog-check-corrected-in-v050) explains what changed. Nothing else on this page changed: the endpoint rule only affects the catalog check, and every other check gives the same result on the same pages.

The [October 2026 study](FINDINGS-2026-10.md) used scanner v0.3.0, which had bugs (see the correction at the top of that page). This page re-runs the same study with v0.4.0, corrected with v0.5.0. The October page stays as published, for the record.

**Read the differences with care.** The re-run happened about a month later (26 November 2026, UTC), and stores change. A difference between October and November can come from the scanner fixes or from the stores themselves. To separate the two, the November pages were scored more than once on the very same saved responses: by v0.3.0 (the October scanner), by v0.4.0 (first published), and by v0.5.0 (the correction). So:

- **October v0.3.0 to November v0.3.0** = the stores changed (same scanner).
- **November v0.3.0 to November v0.5.0** = the scanner changed (same pages).

The October raw pages were not saved, so October itself can't be re-scored. The split above assumes the code behind the October run matches the v0.3.0 release. That fits the data: on the 52 Shopify stores, 46 got the same score from v0.3.0 in October and in November.

## What was re-run
- The same store lists as October: 52 small Shopify stores and 27 small non-Shopify stores (Wix, Squarespace, WooCommerce, one BigCommerce), in the same order.
- The same procedure: one scan per store, sequential, one request per second, at most 3 product pages per store, robots.txt respected for the scanner's own user agent. Stores with no product pages found were retried once, as in October. 1,758 HTTP requests in total.
- The same rule for the sample: non-Shopify stores where the scanner can't locate products are excluded. The same 4 stores were excluded as in October.
- **One store lost:** one WooCommerce store's domain no longer resolves (DNS failure, also on the retry). It is recorded as lost, not replaced. The non-Shopify sample is 22 stores instead of 23, and 60 non-Shopify product pages instead of 63.
- No Shopify store was lost. All 52 still answer and still have product pages.
- **Correction run (1 December 2026):** the saved November responses contain only GET requests, and v0.5.0 needs one POST per declared MCP endpoint. That POST was sent once to each of the 59 stores in the sample that declare one (59 requests, all answered with HTTP 200 on the first try; robots.txt taken from the saved November copy, so no extra requests). Everything else v0.5.0 scored was replayed from the 26 November responses.

## Results (v0.5.0 on the November pages)
- **52 small Shopify stores: median 85/100** (~~80~~ in the first version of this page, superseded). Every one publishes a UCP profile, has an MCP endpoint that answers, lists products in its sitemap, and lets AI search and shopping bots in. Same median as in October.
- **22 small non-Shopify stores: median 45/100** (unchanged by the correction).
  - Wix (6): median 60 (~~55~~, superseded). All six publish a UCP profile, and all six MCP endpoints answer.
  - Squarespace (7): median 45. None publish one.
  - WooCommerce (9): median 42.5. One publishes a UCP profile that is incomplete or doesn't parse (its MCP endpoint answers); none publish a complete one.

The platform gap holds: 85 against 45.

**UCP MCP endpoint, by state (v0.5.0, 74 stores):**

| | Found | Not found | Inconclusive | No endpoint declared |
|---|---:|---:|---:|---:|
| Shopify (52) | 52 | 0 | 0 | 0 |
| Wix (6) | 6 | 0 | 0 | 0 |
| Squarespace (7) | 0 | 0 | 0 | 7 |
| WooCommerce (9) | 1 | 0 | 0 | 8 |
| **All (74)** | **59** | **0** | **0** | **15** |

Across 216 product pages (unchanged by the correction):
- **Image alt text missing on 102** (47%): 79 of 156 Shopify pages (51%) and 23 of 60 non-Shopify pages (38%). This is the figure the October study got wrong.
- **No GTIN or MPN on 131** (61%).
- On non-Shopify stores, **brand missing on 29 of 60** pages.
- **13 of 22** non-Shopify stores had no findable return or shipping policy, against 3 of 52 on Shopify.

## October against November, split into store changes and scanner changes

| | Oct, v0.3.0 | Nov, v0.3.0 (same pages as the next columns) | Nov, v0.4.0 (superseded) | Nov, v0.5.0 (corrected) |
|---|---:|---:|---:|---:|
| Shopify stores / median | 52 / 85 | 52 / 85 | 52 / ~~80~~ | 52 / **85** |
| Non-Shopify stores / median | 23 / 45 | 22 / 45 | 22 / 45 | 22 / **45** |
| Wix median (6 stores) | 62.5 | 60 | ~~55~~ | **60** |
| Squarespace median (7) | 45 | 45 | 45 | **45** |
| WooCommerce median | 42.5 (10) | 42.5 (9) | 42.5 (9) | **42.5** (9) |
| Product pages | 219 | 216 | 216 | 216 |
| Alt text missing, all pages | 144 (66%) | 145 (67%) | 102 (47%) | **102 (47%)** |
| ... on Shopify pages | 81 of 156 | 85 of 156 | 79 of 156 | **79 of 156** |
| ... on non-Shopify pages | 63 of 63 | 60 of 60 | 23 of 60 | **23 of 60** |
| No GTIN or MPN | 136 (62%) | 131 (61%) | 131 (61%) | **131 (61%)** |
| Brand missing, non-Shopify pages | 29 of 63 | 29 of 60 | 29 of 60 | **29 of 60** |
| No return or shipping policy found, non-Shopify | 13 of 23 | 13 of 22 | 13 of 22 | **13 of 22** |
| No return or shipping policy found, Shopify | 3 of 52 | 2 of 52 | 3 of 52 | **3 of 52** |
| Catalog check passed, Shopify | 52 of 52 | 52 of 52 | ~~0 of 52~~ (all partial) | **52 of 52** |
| Catalog check passed, non-Shopify | 7 of 23 | 7 of 22 | ~~1 of 22~~ | **7 of 22** |
| UCP profile, Wix / Squarespace / WooCommerce | 6 / 0 / 0 (+1 incomplete) | same | same | **same** |

What the split shows:
- **Alt text: almost all scanner.** On the same November pages, v0.3.0 counted every non-Shopify page as missing alt text (60 of 60); v0.4.0 and v0.5.0, which read the page's `<img>` tags, find 23 of 60. The stores barely moved (144 to 145 under the old scanner, with three fewer pages).
- **GTIN, brand, non-Shopify policies: no scanner effect.** All three scanner versions agree on the November pages. The small October-to-November moves (136 to 131 missing GTINs) come from the lost store's three pages and from stores changing products.
- **Policy check:** the soft-404 fix in v0.4.0 changed the status of 5 stores' policy check on the same pages, in both directions. Net effect on the headline counts: Shopify stores with no policy found went from 2 to 3; non-Shopify unchanged at 13.
- **Catalog check: no net scanner effect after the correction.** v0.5.0 gives the same catalog result as v0.3.0 on every store in the sample, for a different reason: v0.3.0 counted any answer to a GET as reachable, v0.5.0 checks that a JSON-RPC server answers a POST. The first version of this page reported a 5-point scanner effect here; that was the v0.4.0 false negative.
- **Medians: no scanner effect, and almost no store effect.** The Shopify median is 85 in October and in November. The non-Shopify median is 45 in both; two non-Shopify stores scored higher under v0.5.0 than under v0.3.0 (content check, now that alt text is measured), but not enough to move the median. The Wix median fell from 62.5 to 60, all of it from the stores themselves. (The first version of this page said 2.5 points from the stores and 5 from the catalog change; the 5 were the false negative.)

## The catalog check (corrected in v0.5.0)
**What v0.4.0 did (kept for the record).** All 52 Shopify stores, 6 Wix stores and the one BigCommerce store declare a UCP endpoint that answered v0.4.0's GET request with HTTP 404. v0.3.0 had counted any answer as reachable; v0.4.0 treated a 404 as "path not found" and rated the catalog check partial instead of pass, which took 5 points off each of these stores. That one change explained the whole Shopify drop from 85 to 80. This page said at the time that the 404 might not mean the endpoint was missing, because MCP endpoints take JSON-RPC over POST, and gave 80 and 55 as lower bounds and 85 and 60 as the figures if the endpoints worked.

**What v0.5.0 does.** It takes the first binding in the UCP profile whose transport is `mcp` (v0.4.0 took the first binding of any transport, which on Wix and on the one WooCommerce store was the REST endpoint) and sends one POST with a minimal MCP `initialize` request: protocol version 2025-11-25, no capabilities, the scanner's name and version, `Accept: application/json, text/event-stream`. If the answer isn't JSON-RPC, it sends one GET. Then:
- **found:** a valid JSON-RPC 2.0 response (a result or an error, plain JSON or an SSE stream). A JSON-RPC error counts, because a JSON-RPC server answered; this also covers servers on the stateless MCP revision of July 2026, which no longer has `initialize` and answers it with "method not found".
- **not found:** HTTP 404, 405 or 410 on both the POST and the GET, with no JSON-RPC body.
- **inconclusive:** anything else (server error, timeout, robots.txt block, a login wall, a web page). It earns no points and the report says so, so it is never counted silently as found or as missing.

**What it found.** All 59 declared MCP endpoints in the sample answered the POST with HTTP 200 and a JSON-RPC `initialize` result: the 52 Shopify endpoints and the WooCommerce one with protocol version 2025-11-25, the 6 Wix endpoints with 2025-06-18. The same Shopify endpoints had answered the GET with an HTML "page not found" page. So v0.4.0's "not found" was wrong on every one of them. (The BigCommerce store also declares an endpoint, but it is one of the 4 excluded non-Shopify stores and was not probed.)

**One v0.4.0 pass was right for the wrong reason.** On the WooCommerce store, v0.4.0 sent its GET to the REST endpoint, got the store's HTML home page back with HTTP 200, and counted that as reachable. v0.5.0 sends the POST to the store's MCP endpoint, which does answer. Same result, now on evidence.

**Limits of the correction.** The POSTs were sent on 1 December 2026, five days after the November pages were saved; an endpoint could have changed in between. The probe shows that a JSON-RPC server answers at the declared address, not that its catalog or checkout tools work: the scanner sends `initialize` only and calls no tools.

## Method and limits
- Same as the October study: stores were found by category web search, not a random sample; one scan per store, 3 product pages each; scores use provisional weights; policy and product discovery are heuristic and can miss pages.
- Alt text off Shopify is read from `<img>` tags in the page HTML. Images added by JavaScript after load are not seen and count as missing, so the non-Shopify alt-text figure can overstate what is missing.
- One store was lost and the stores themselves changed over the month, so October and November are not the same sample of pages. The split table above shows which changes come from where.
- The per-store results and the store list stay unpublished, as for the October study; this page reports aggregates only.
- I measured signals vendors document. I did not measure whether agents actually recommend or sell these stores' products.
