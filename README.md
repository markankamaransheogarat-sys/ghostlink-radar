# GhostLink Radar (`ghostlink-radar`)

High-precision dead-link, unclaimed `@username`, and expired domain discovery engine for high-traffic evergreen content (YouTube descriptions via Innertube JSON API & GitHub READMEs).

## Architecture & Pipeline

```mermaid
flowchart LR
    A["Harvester (YouTube Innertube + GitHub API)"] --> B["Link Unroller & Extractor"]
    B --> C["3-Stage Telegram Verifier (t.me DOM + noindex + Fragment)"]
    B --> D["2-Stage Domain Verifier (Cloudflare DoH NS + IANA RDAP)"]
    C --> E["EV Ranker & SQLite Cache"]
    D --> E
    E --> F["Funnel Hub (Auto-UTM + Telegram Bot API Inline Publisher)"]
```

### Key Engineering Features
- **YouTube Innertube JSON Harvester (`youtubei/v1/player`):** Fetches full video descriptions and exact view counts across relevance and view-sorted (`sp=CAMSAhAB`) search results without downloading multi-megabyte HTML shells.
- **Shortlink Unroller:** Automatically resolves `vk.cc`, `bit.ly`, `clck.ru`, `cutt.ly`, `tinyurl.com`, `goo.su`, and `youtube.com/redirect?q=...` wrappers to expose underlying target links.
- **Zero-False-Positive 3-Stage Telegram Verifier:**
  1. Verifies `<div class="tgme_page">` presence, absence of `tgme_page_title`, and presence of `<meta name="robots" content="noindex, nofollow">` on `t.me/<handle>`.
  2. Cross-checks `fragment.com/username/<handle>` to separate `FREE_CHANNEL_HANDLE` (0 RUB instant claim) from `FRAGMENT_LISTED` and `DEAD_BOT_HANDLE`.
  3. Double-verifies positive hits after a cooldown window and filters out mega link-dump directories (`>15` handles per document).
- **2-Stage DNS + RDAP Domain Verifier:** Queries Cloudflare DoH for `NS` records (`Status == 3` / `NXDOMAIN`) and confirms `HTTP 404` registration availability via IANA `rdap.org`.
- **Automated Funnel Hub (`funnel_hub.py`):** Generates niche-matched conversion posts with per-handle UTM tracking and publishes/pins native inline-keyboard CTA cards directly via Telegram Bot API.

## Quick Start

```bash
pip install -r requirements.txt

# 1. Run standard scan
python3 ghostlink_radar.py

# 2. Run deep evergreen scan (50+ queries, reuses SQLite cache)
python3 ghostlink_deep_scan.py

# 3. Generate conversion playbook & deploy pinned inline CTA post to a claimed channel
python3 funnel_hub.py
python3 funnel_hub.py --deploy @your_claimed_channel --token YOUR_BOT_TOKEN --niche crypto
```

## Running Tests

```bash
python3 -m unittest test_radar.py
```
