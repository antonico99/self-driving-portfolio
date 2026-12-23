---
name: ips-compliance
description: How agents apply the Investment Policy Statement. NOT writable by the meta agent.
scripts: sdp/analytics.py (ips_check, repair_to_ips)
---
# IPS compliance
- **Hard constraints** — universe, long-only, max weight per asset, tracking error ≤ limit, fully invested. They are never breached in the final allocation. The CIO output contract rejects `hard_ok = false`.
- **Soft targets** — real-return target, volatility band, drawdown limit. Agents try to meet them, but may miss one when doing so better serves the IPS's overriding objective. Every miss must be flagged, with an explanation, in the board memo. The committee records a response to each flag.
- **Never "correct" a soft miss by adding risk** that the regime analysis argues against. Example: volatility below the band in a late-cycle regime is acceptable if it is explained.
