# agent-readiness-scanner

[![tests](https://github.com/aidankaras/agent-readiness-scanner/actions/workflows/test.yml/badge.svg)](https://github.com/aidankaras/agent-readiness-scanner/actions/workflows/test.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue) ![deps](https://img.shields.io/badge/dependencies-none-brightgreen) ![license](https://img.shields.io/badge/license-MIT-lightgrey)

**Status: archived November 2026.** No longer maintained; issues and pull requests are closed.

Scores how ready an online store is for AI shopping agents (Google Universal Cart / AI Mode, ChatGPT shopping, agents using the Universal Commerce Protocol), 0-100, with evidence and a fix for every failed check.

**Why:** AI agents started browsing and checking out on shoppers' behalf in 2026. Store owners had no external way to see what those agents can read. Most checks are grounded in vendor documentation (Google, Shopify, OpenAI, ucp.dev), with sources and confidence labels in [docs/CHECKS.md](docs/CHECKS.md). Two parts are assumptions: check 1 (no vendor doc says agents read on-page JSON-LD) and the 150-character minimum description length.

**Store study, re-run November 2026 (scanner v0.4.0, corrected with v0.5.0 in December):** the same store list as October, 74 stores still reachable and in scope. Shopify median 85, Wix/Squarespace/WooCommerce median 45; image alt text missing on 47% of product pages, no GTIN or MPN on 61%. All 59 declared UCP MCP endpoints in the sample (52 Shopify, 6 Wix, 1 WooCommerce) answer a JSON-RPC `initialize` request; none was "not found" or inconclusive. [Read the re-run](docs/FINDINGS-2026-11-rerun.md).

**Correction to the re-run (December 2026):** it first reported a Shopify median of ~~80~~. That came from a v0.4.0 rule that sent a GET to each store's MCP endpoint and counted a 404 as "not found"; MCP endpoints take POST, and probed with POST every one of them answers. Fixed in v0.5.0 (see [CHANGELOG.md](CHANGELOG.md)); the re-run page keeps the old figures, struck through, next to the corrected ones.

**Correction to the first study (October 2026, scanner v0.3.0):** its alt-text figure (missing on 66% of pages) came from a scanner bug: v0.3.0 could only read alt text on Shopify, so every non-Shopify page counted as missing. Fixed in v0.4.0. The re-run above measures it properly and separates scanner fixes from store changes over the month. The [original findings](docs/FINDINGS-2026-10.md) stay as published, with a correction note at the top.

## Quick start

Python 3.10+, no third-party dependencies.

```bash
git clone https://github.com/aidankaras/agent-readiness-scanner
cd agent-readiness-scanner
pip install -e ".[dev]"

ars example.com --md                  # markdown report (use a store you own or may scan)
ars a.com b.com --csv out.csv         # JSON per store + summary CSV
pytest                                # offline fixture tests
```

## Example output

Report for the bundled test store (`tests/fixtures/good`), abridged. Full reports for a good and a bad fixture store, as markdown and JSON, are in [examples/](examples/) (a test keeps them in sync with the code):

```text
# Agent-readiness report: https://good.test
**Score: 100.0/100** (scanner v0.5.0, 2026-10-27T00:00:00Z; weights are provisional)
## PASS Page data quality (JSON-LD, crawler fallback) (weight 15)
- https://good.test/products/wool-runner: Product JSON-LD, missing none
## PASS Catalog / endpoint access (weight 10)
- sitemap.xml: 1 product URLs
- UCP MCP endpoint https://good.test/api/ucp/mcp: found; POST initialize: HTTP 200, JSON-RPC result
## PASS Content completeness (weight 30)
- https://good.test/products/wool-runner: missing none
## PASS Policy clarity (weight 20)
- returns: /pages/returns
- shipping: /pages/shipping
- contact: /pages/contact
- return window stated: yes
## PASS Agent access (weight 10)
- robots.txt HTTP 200; shopping/search agents blocked on product page: none
- info: training crawlers blocked (not scored): none
- info: agent discovery files (not scored): ['/llms.txt']
## PASS Checkout signals (UCP profile) (weight 15)
- ucp.version 2026-08-25
- services ['dev.ucp.shopping']
- capabilities ['dev.ucp.shopping.checkout']
## INFO Checkout-ineligible flags (informational)
- none detected
```

## Design

```text
src/ars/
  fetch.py      polite HTTP client (robots.txt, rate limit, per-run cache) + fixture fetcher for tests
  context.py    per-scan state: product URL discovery (sitemap, Shopify, WooCommerce Store API, links), JSON-LD parsing
  checks/       one module per check, each returns {status, evidence, fix}
  score.py      weighted score; a crashing check is recorded as a failure, never kills the scan
  report.py     markdown and CSV output
```

Decisions worth noting:
- **Evidence over verdicts.** Every status carries the URLs and fields that produced it, so a score can be audited by hand.
- **Deterministic and offline-testable.** Network access sits behind one interface; tests run against fixture stores with no network.
- **Weights changed with data.** v0.2 weights were set from the docs; after the first sample showed every Shopify store passing platform-level checks by default, v0.3 shifted weight to the content merchants actually control.

## What it checks

| # | Check | Weight |
|---|-------|-------:|
| 1 | Product structured data on the page (schema.org JSON-LD) | 15 |
| 2 | Catalog discoverable (sitemap product URLs, declared UCP endpoint) | 10 |
| 3 | Product content: title, description, images + alt text, brand, price, availability, GTIN/MPN, variants | 30 |
| 4 | Return, shipping and contact policies; return window stated | 20 |
| 5 | AI search/shopping bots allowed (robots.txt, bot walls); training-bot blocks shown but not scored | 10 |
| 6 | UCP profile at `/.well-known/ucp` with checkout/cart capability | 15 |
| - | Checkout-ineligible items (final sale, pre-order, subscribe & save), informational | - |

Weights are provisional; see [docs/SPEC.md](docs/SPEC.md).

## Tests

`pytest` runs offline against fixture stores in `tests/fixtures` (good, bad, Shopify, bot-wall, training-bot-block) and small stores built inside the tests. It covers scoring weights, determinism, report output, the pass, partial and fail result of each scored check, the Shopify, WooCommerce and home-page-link product discovery paths, the UCP endpoint probe's found / not found / inconclusive outcomes, and the HTTP client's robots.txt, error, cache, rate-limit and POST handling (with the network faked). Nothing hits the network. The Shopify fixture follows the fields the scanner reads; it has not been compared with a live store's JSON.

## How it crawls

- Identifies itself (`agent-readiness-scanner/0.5`) and obeys robots.txt for its own user agent.
- One request per second, at most 3 product pages per store, no login-gated pages, no checkout actions.
- The declared UCP MCP endpoint gets one POST with an MCP `initialize` request (the opening handshake, no tool calls), and one GET only if the POST shows no JSON-RPC server. The result is "found", "not found" (404/405/410 on both) or "inconclusive" (anything else; no credit, labeled in the report). Details in [CHANGELOG.md](CHANGELOG.md).

## Limits

- Product and policy page discovery is heuristic; a "not found" can be a scanner miss. Product URLs are matched by path pattern (for example `/products/<slug>` or `/p/<slug>`), and home-page links with `?` or `#` are skipped.
- Alt text off Shopify is read from `<img>` tags in the page HTML. Images added by JavaScript after load are not seen, so their alt text counts as missing.
- On Shopify, availability comes from JSON-LD, with a fallback to an `available` field on product-JSON variants. Whether `/products/<handle>.json` includes that field has not been checked against a live store.
- robots.txt is checked for the requested URL, not again after a redirect. Python's `robotparser` ignores `*` and `$` wildcards in paths, so wildcard rules can be missed (in check 5 too). Response bodies are cut at 3 MB, which can make a very large JSON response look invalid.
- The endpoint probe shows that a JSON-RPC server answers at the declared MCP endpoint, not that its catalog or checkout tools work. An "inconclusive" endpoint (server error, timeout, auth wall, robots.txt block) earns no credit, so a store whose endpoint is briefly down scores lower than it would on a good day. v0.4.0 used a GET-only probe and rated a 404 as "path not found", which was a false negative for every Shopify store in the November re-run (fixed in v0.5.0).
- A single scan is a snapshot.
- The store study's store list and raw data are not included in this repo; both findings docs report aggregates only and can't be reproduced from here. The October study used v0.3.0 (see its correction note); the November re-run used v0.4.0, with its catalog check re-scored by v0.5.0 (one POST per declared MCP endpoint, sent 1 December 2026).
- Weights are hand-set, not fitted.
- It measures documented signals, not whether agents actually recommend or sell a store's products.

## Roadmap

- Publish the study's store list and per-store results so the findings are reproducible.
- Fit weights against an outcome measure once any public data on agent behavior exists.
- Exercise the UCP protocol beyond the `initialize` handshake (catalog tools) behind an explicit flag.
- Better policy-page discovery; fewer false "not found".

MIT licensed.
