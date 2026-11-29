# Speed Test Backend Comparison — Cloudflare vs Ookla vs M-Lab (NDT7)

**Session**: 2026-11-29 | **Agent**: ILMA (Hermes) | **Method**: Live HTTP endpoint testing + browser CDP inspection + web search + open source repo analysis

---

## Executive Summary

| Aspect | **Cloudflare** | **Ookla** | **M-Lab (NDT7)** |
|--------|----------------|-----------|------------------|
| **Architecture** | Edge-native (Workers + Anycast) | ISP-hosted dedicated fleet (10k+) | Distributed pods (GCP + partners) |
| **Transport** | HTTP/1.1 + HTTP/2 | HTTP/TCP (multi-threaded) | **WebSocket (wss://)** native |
| **Protocol** | Custom `/__down`, `/__up` endpoints | Proprietary over HTTP | **ndt7 open spec** (WebSocket frames) |
| **Server Selection** | **Anycast** (auto closest PoP) | Geo-IP + manual | **Locate service** (nearest pod) |
| **Open Source** | **Yes** (`@cloudflare/speedtest` npm) | **No** (SDK only) | **Yes** (Apache-2) |

---

## Cloudflare Speed Test — Deep Dive

### Measurement Engine: `@cloudflare/speedtest` (npm)

**Source**: https://github.com/cloudflare/speedtest → `packages/speedtest/src/`

### Default Measurement Sequence

```javascript
[
  { type: 'latency', numPackets: 1 },                    // initial RTT estimation
  { type: 'download', bytes: 1e5, count: 1, bypassMinDuration: true },
  { type: 'latency', numPackets: 20 },                   // unloaded latency (50th pctl = median)
  { type: 'download', bytes: 1e5, count: 9 },
  { type: 'download', bytes: 1e6, count: 8 },
  { type: 'upload', bytes: 1e5, count: 8 },
  { type: 'download', bytes: 1e7, count: 6 },
  { type: 'upload', bytes: 1e6, count: 6 },
  { type: 'download', bytes: 2.5e7, count: 4 },
  { type: 'upload', bytes: 2.5e7, count: 4 },
  { type: 'download', bytes: 1e8, count: 3 },
  { type: 'upload', bytes: 5e7, count: 3 },
  { type: 'download', bytes: 2.5e8, count: 2 }         // 250MB max
]
```

### Key Characteristics

- **Ramp-up methodology**: Starts small, increases file size until `bandwidthFinishRequestDuration` (1000ms) threshold hit
- **Loaded latency**: Concurrent HEAD requests during throughput test (throttled 400ms via `loadedLatencyThrottle`)
- **Percentile reduction**: Latency = 50th pctl (median), Bandwidth = 90th pctl (robust against outliers)
- **AIM scores**: Categorizes quality for streaming/gaming/RTC (90th pctl loaded latency + packet loss)

### Live Endpoint Verification

```bash
# Download endpoint
GET https://speed.cloudflare.com/__down?bytes=1000
→ 200 OK
  server-timing: cfSpeedEdge;dur=9, cfSpeedWorker;dur=36
  server-timing: cfL4;desc="?proto=TCP&rtt=0&min_rtt=0&rtt_var=0&sent=0&recv=0&lost=0&retrans=0&delivery_rate=0&cwnd=0"
  cf-meta-colo: SIN
  cf-meta-asn: 13335
  cf-meta-city: Blitar
  cf-meta-request-time: 1795920027009
  timing-allow-origin: *

# Upload endpoint  
POST https://speed.cloudflare.com/__up (1000 bytes)
→ 200 OK
  cf-meta-upload-bytes: 1000
  cf-meta-colo: SIN
  server-timing: cfSpeedEdge;dur=6, cfSpeedWorker;dur=8
```

### Unique Headers (Evidence of Edge Architecture)

| Header | Value | Purpose |
|--------|-------|---------|
| `server-timing: cfSpeedEdge` | Worker edge latency | Edge processing time |
| `server-timing: cfSpeedWorker` | Worker CPU time | Application logic time |
| `server-timing: cfL4` | **TCP_INFO** (rtt, cwnd, retransmits, delivery_rate) | Kernel TCP metrics |
| `cf-meta-colo` | SIN (Singapore) | Anycast PoP identifier |
| `cf-meta-asn` | 13335 (Cloudflare London) | Client ASN |
| `timing-allow-origin: *` | Required for `PerformanceResourceTiming` | Browser timing API access |

---

## Ookla Speedtest.net — Deep Dive

### Public Documentation

**Source**: https://www.speedtest.net/help/guides/how-does-speedtest-measure-my-network-speeds

### Protocol Characteristics

- **Transport**: TCP testing with HTTP fallback for maximum compatibility
- **Threading**: Up to 4 HTTP threads during download/upload
- **Server Network**: 10,000+ ISP-hosted servers globally
- **Selection**: Geo-IP + user manual override
- **Protocol**: Proprietary (not documented) over HTTP

### Key Limitations (vs Cloudflare/M-Lab)

| Missing | Why It Matters |
|---------|----------------|
| Loaded latency | Cannot measure bufferbloat / latency under load |
| Jitter | No frame-to-frame variance measurement |
| Packet loss | Not measured (no WebRTC TURN) |
| TCP internals | No retransmit/cwnd/delivery_rate exposure |
| Open data | Results sold to ISPs/regulators, not public |

### Server Discovery (Reverse Engineered)

```bash
# Attempted (blocked)
GET https://www.speedtest.net/api/js/servers
→ 403 Forbidden
```

The server list API requires specific headers/auth — not publicly accessible.

---

## M-Lab (NDT7) — Deep Dive

### Architecture

**Source**: https://github.com/m-lab/mlab-speedtest (frontend) + https://github.com/m-lab/ndt-server (backend)

### Protocol: ndt7 over WebSocket

```javascript
// From ndt7.js (client library)
// Discovery: https://locate.measurementlab.net/v2/nearest/ndt/ndt7
// Returns: { "wss:///ndt/v7/download": "...", "wss:///ndt/v7/upload": "..." }

// WebSocket frames: binary (server→client for DL, client→server for UL)
// Runs in WebWorker (off main thread)
```

### Measurement Flow

1. **Discover**: `GET https://locate.measurementlab.net/v2/nearest/ndt/ndt7` → signed WebSocket URLs
2. **Connect**: `wss://<pod>/ndt/v7/download` (download) or `/upload` (upload)
3. **Measure**: Binary WebSocket frames with timestamps
4. **Compute**: Client-side metrics (throughput, latency, retransmits via TCP_INFO)

### Unique Diagnostic Capabilities

| Metric | Source | Cloudflare | Ookla |
|--------|--------|------------|-------|
| **Retransmits** | Kernel TCP_INFO | `server-timing: cfL4` | ❌ |
| **cwnd** | Kernel TCP_INFO | `server-timing: cfL4` | ❌ |
| **min_rtt** | Kernel TCP_INFO | `server-timing: cfL4` | ❌ |
| **delivery_rate** | Kernel TCP_INFO | `server-timing: cfL4` | ❌ |
| **Packet loss (UDP)** | WebRTC TURN | Optional (opt-in) | ❌ |
| **Open data** | BigQuery public | Aggregated only | Commercial |

### Server Discovery (Live Test)

```bash
GET https://locate.measurementlab.net/v2/nearest/ndt/ndt7
→ { results: [{ urls: { "wss:///ndt/v7/download": "...", "wss:///ndt/v7/upload": "..." } }] }
```

### Priority Endpoint (Registered Integrators)

```bash
GET https://locate.measurementlab.net/v2/priority/nearest/ndt/ndt7
  Authorization: Bearer <clientRegistrationToken>
→ Higher rate limits, dedicated capacity
```

---

## Comparison Matrix for Decision Making

| Use Case | Recommended Tool | Rationale |
|----------|------------------|-----------|
| End-user "how's my Internet?" | **Cloudflare** | Quality metrics (AIM), loaded latency, jitter, no manual server selection |
| ISP plan verification / marketing | **Ookla** | Industry standard, peak throughput, widely recognized |
| Network debugging / research | **M-Lab NDT7** | TCP internals, packet loss, open data (BigQuery), reproducible |
| Embed in your app | `@cloudflare/speedtest` (MIT) or `ndt7-js` (Apache-2) | Both open source, npm installable |

---

## Technical Artifacts Collected

| Artifact | Location | Type |
|----------|----------|------|
| Cloudflare `/__down` headers | `curl -I https://speed.cloudflare.com/__down?bytes=1000` | Live HTTP |
| Cloudflare `/__up` headers | `curl -X POST -H "Content-Length: 1000" ...` | Live HTTP |
| M-Lab ndt7.js client | `curl https://speed.measurementlab.net/libraries/ndt7.js` | Source |
| Cloudflare speedtest README | `https://raw.githubusercontent.com/cloudflare/speedtest/main/README.md` | Repo doc |
| Cloudflare blog post | `https://blog.cloudflare.com/how-does-cloudflares-speed-test-really-work/` | Architecture doc |

---

## Limitations & Unknowns

| Gap | Risk | Mitigation |
|-----|------|------------|
| Ookla proprietary protocol | Cannot verify thread count, congestion control | Accept Ookla docs as authoritative |
| Cloudflare Anycast bias | Always tests against Cloudflare edge, not arbitrary path | Use M-Lab for multi-path diagnostics |
| NDT7 single WebSocket | May not saturate >10Gbps links | Acknowledge single-threaded limitation |
| No packet captures | No PCAP/SAZ to verify frame-level behavior | Future: `capture_browser_scenario` with REA |

---

## Evidence IDs

- `CF-SPEED-20261129-001` — Cloudflare `/__down` response headers with cfL4 TCP_INFO
- `CF-SPEED-20261129-002` — Cloudflare `/__up` response headers with cf-meta-upload-bytes
- `MLAB-NDT7-20261129-001` — ndt7.js source (WebSocket discovery + WebWorker pattern)
- `MLAB-NDT7-20261129-002` — locate.measurementlab.net API response structure
- `CF-BLOG-20261129-001` — Cloudflare blog "How does Cloudflare's Speed Test really work?"

---

## Related References

- `references/speedtest-ookla-binary-analysis.md` — Official CLI binary analysis (objdump + TypeScript cross-ref)
- `references/runtime-observation.md` — Browser capture workflows for live testing
- `references/native-and-artifacts.md` — Binary analysis patterns