# Changelog

## 0.5.0 (December 2026)

**Catalog check (check 2): the UCP endpoint is now probed the way MCP clients talk to it.**

- v0.4.0 sent a GET to the first endpoint declared in `/.well-known/ucp` and rated HTTP 404/410 as "path not found". MCP endpoints take JSON-RPC over POST, and an endpoint that only routes POST can answer a GET with 404. In the November 2026 re-run that rule marked all 52 Shopify stores' endpoints as missing; probed with POST, all 52 answer. The rule was a false negative. See [docs/FINDINGS-2026-11-rerun.md](docs/FINDINGS-2026-11-rerun.md) for the corrected figures.
- v0.5.0 picks the first binding with `transport: "mcp"` (v0.4.0 took the first binding of any transport, which on Wix and WooCommerce was the REST one) and sends one POST with a minimal MCP `initialize` request (`protocolVersion` 2025-11-25, empty capabilities, `clientInfo`), with `Accept: application/json, text/event-stream`. If that shows no JSON-RPC server, it falls back to one GET.
- Three outcomes, shown in the evidence:
  - **found**: a valid JSON-RPC 2.0 response (result or error, JSON or SSE) to the POST, or a JSON-RPC body on the GET. A JSON-RPC error counts: a JSON-RPC server answered. This also covers servers on the stateless MCP revision 2026-07-28, which dropped `initialize` and answer it with a "method not found" error.
  - **not found**: HTTP 404, 405 or 410 on both the POST and the GET, with no JSON-RPC body.
  - **inconclusive**: anything else (5xx, timeouts, a robots.txt block, 401/403 without a JSON-RPC body, a 2xx that is not JSON-RPC, a profile with only non-MCP bindings). It earns no endpoint credit and says so ("not credited: could not be verified"), so it is never counted silently as found.
- v0.4.0 also credited any non-404 answer, so a storefront serving its HTML home page at the endpoint URL passed. v0.5.0 does not.
- The HTTP client has a `post_json` method (same robots.txt, rate-limit and per-run cache rules as GET). User agent now `agent-readiness-scanner/0.5`.
- Tests: found / not found / inconclusive outcomes, the request shape, SSE and JSON-RPC parsing, and the POST path of the HTTP client, all with HTTP mocked.

## 0.4.0 (November 2026)

Fixes found in the October 2026 study (alt text off Shopify, soft-404 policy pages, catalog endpoint rule); see the correction note in [docs/FINDINGS-2026-10.md](docs/FINDINGS-2026-10.md). Earlier versions: see the git history.
