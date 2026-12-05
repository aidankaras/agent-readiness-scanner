import json
from ._result import result
from .. import __version__
from ..context import walk

NAME = "Catalog / endpoint access"

# MCP endpoints take JSON-RPC over HTTP POST. The probe sends one `initialize` request, the first message of an MCP
# session in protocol versions 2024-11-05 through 2025-11-25. Servers on the stateless 2026-07-28 revision dropped
# `initialize` and answer an unknown method with a JSON-RPC error (-32601), which still shows a live MCP endpoint.
MCP_PROTOCOL_VERSION = "2025-11-25"
INIT_ID = 1
INIT_REQUEST = {"jsonrpc": "2.0", "id": INIT_ID, "method": "initialize",
                "params": {"protocolVersion": MCP_PROTOCOL_VERSION, "capabilities": {},
                           "clientInfo": {"name": "agent-readiness-scanner", "version": __version__}}}
# Streamable HTTP: the client MUST accept both JSON and SSE. No MCP-Protocol-Version header: before 2026-07-28
# it is sent only after initialization.
INIT_HEADERS = {"Accept": "application/json, text/event-stream"}
NOT_FOUND = (404, 405, 410)  # 410 Gone is grouped with 404


def ucp_bindings(ctx):
    """(transport, endpoint) for every service binding with an endpoint in /.well-known/ucp, in profile order."""
    r = ctx.get("/.well-known/ucp")
    if not r.ok:
        return []
    try:
        u = json.loads(r.text).get("ucp")
    except Exception:
        return []
    if not isinstance(u, dict):
        return []
    # services may be a map of name -> [bindings] or a list of entries; take every binding with an endpoint
    return [(str(b.get("transport") or "").lower(), b["endpoint"]) for b in walk(u.get("services"))
            if isinstance(b.get("endpoint"), str) and b["endpoint"]]


def jsonrpc_response(resp, expect_id=None):
    """The JSON-RPC 2.0 response object in an HTTP body (plain JSON or an SSE stream), or None.
    Valid = an object with jsonrpc "2.0" and exactly one of result / error (error: an object with an integer code).
    With expect_id, the id must match it; an error may also carry a null or missing id (JSON-RPC 2.0, section 5)."""
    text = (resp.text or "").strip()
    if not text:
        return None
    if "event-stream" in (resp.ctype or "").lower() or text.startswith(("event:", "data:")):
        msgs, data = [], []
        for line in text.splitlines() + [""]:
            if line.startswith("data:"):
                data.append(line[5:].lstrip(" "))
            elif not line.strip() and data:
                msgs.append("\n".join(data)); data = []
    else:
        msgs = [text]
    for m in msgs:
        try:
            d = json.loads(m)
        except Exception:
            continue
        if not isinstance(d, dict) or d.get("jsonrpc") != "2.0" or ("result" in d) == ("error" in d):
            continue
        if "error" in d and not (isinstance(d["error"], dict) and isinstance(d["error"].get("code"), int)
                                 and not isinstance(d["error"].get("code"), bool)):
            continue
        if expect_id is not None and d.get("id") != expect_id and not ("error" in d and d.get("id") is None):
            continue
        return d
    return None


def _describe(resp, msg):
    if resp.status == -2:
        return "blocked by robots.txt"
    if resp.status == -1:
        return f"no response ({resp.text[:80]})"
    if msg is None:
        return f"HTTP {resp.status}, not a JSON-RPC response"
    if "result" in msg:
        return f"HTTP {resp.status}, JSON-RPC result"
    return f"HTTP {resp.status}, JSON-RPC error {msg['error']['code']}"


def probe_mcp(ctx, ep):
    """Classify an MCP endpoint: ('found' | 'not found' | 'inconclusive', evidence text).
    found: a valid JSON-RPC response to POST initialize (a JSON-RPC error counts: a JSON-RPC server answered),
           or, failing that, a JSON-RPC response body on a plain GET.
    not found: HTTP 404/405/410 without a JSON-RPC body on both POST and GET.
    inconclusive: anything else (5xx, timeouts, robots.txt block, 401/403, non-JSON-RPC 2xx, ...)."""
    post = ctx.f.post_json(ep, INIT_REQUEST, INIT_HEADERS)
    pm = jsonrpc_response(post, expect_id=INIT_ID)
    detail = f"POST initialize: {_describe(post, pm)}"
    if pm is not None:
        return "found", detail
    get = ctx.f.get(ep)  # fallback: some servers answer GET with a JSON-RPC error ("POST required")
    gm = jsonrpc_response(get)
    detail += f"; GET: {_describe(get, gm)}"
    if gm is not None:
        return "found", detail
    if post.status in NOT_FOUND and get.status in NOT_FOUND:
        return "not found", detail
    return "inconclusive", detail


def check(ctx):
    ev = []
    prod, sm = ctx.sitemap_product_urls()
    has_sitemap = bool(prod)
    if prod:
        ev.append(f"sitemap.xml: {len(prod)} product URLs")
    elif sm.ok:
        ev.append(f"sitemap.xml: HTTP {sm.status}, no product URLs")
    else:
        ev.append(f"sitemap.xml: HTTP {sm.status} (not available)")
    binds = ucp_bindings(ctx)
    mcp = [ep for t, ep in binds if t == "mcp"]
    state = None
    if mcp:
        state, detail = probe_mcp(ctx, mcp[0])
        note = " (not credited: could not be verified)" if state == "inconclusive" else ""
        ev.append(f"UCP MCP endpoint {mcp[0]}: {state}{note}; {detail}")
    elif binds:
        state = "inconclusive"
        ts = sorted({t or "unspecified" for t, _ in binds})
        ev.append(f"UCP endpoint {binds[0][1]}: inconclusive (not credited: could not be verified); "
                  f"no MCP binding declared (transport {', '.join(ts)}), which this scanner does not probe")
    else:
        ev.append("no UCP endpoint declared")
    reachable = state == "found"
    if ctx.is_shopify():
        ev.append("info: /products.json public (Shopify; not what agents consume)")
    if has_sitemap and reachable:
        st = "pass"
    elif has_sitemap or reachable:
        st = "partial"
    else:
        st = "fail"
    return result("c2", NAME, st, ev, "Publish product URLs in sitemap.xml and expose a UCP MCP endpoint that answers JSON-RPC over POST (Shopify does this automatically for eligible stores).")
