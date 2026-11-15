#!/usr/bin/env python3
"""
GhostLink Radar v3 — Deep High-View Evergreen Scanner (YouTube 50k+ Views & GitHub)
Reuses SQLite `target_cache` to skip already-checked handles/domains and scans 55+ high-monetization queries.
"""

import base64
import concurrent.futures
import json
import math
import os
import re
import sqlite3
import subprocess
import time
import urllib.parse
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple
import requests

from ghostlink_radar import (
    DB_PATH,
    REPORT_PATH,
    UA,
    RESERVED_TG_PATHS,
    IGNORED_ROOT_DOMAINS,
    SourceContext,
    init_db,
    extract_targets_from_text,
    verify_tg_handle,
    verify_domain,
    fetch_youtube_video_innertube,
)

PLACEHOLDER_HANDLES = {
    "bot_username",
    "your_bot",
    "yourbot",
    "username",
    "your_username",
    "channel_name",
    "my_channel",
    "example",
    "example_bot",
    "test_bot",
    "your_channel",
    "user_name",
    "botname",
    "telegram_username",
}

DEEP_YOUTUBE_QUERIES = [
    # Crypto Exchanges & Futures (40-50% RevShare)
    ("bybit фьючерсы обучение с нуля телеграм", "crypto_bybit", 2.5),
    ("bingx регистрация бонус копитрейдинг телеграм", "crypto_bingx", 2.5),
    ("mexc фьючерсы торговля телеграм", "crypto_mexc", 2.5),
    ("bitget копитрейдинг отзывы телеграм", "crypto_bitget", 2.5),
    ("okx криптобиржа обучение телеграм", "crypto_okx", 2.4),
    ("скальпинг криптовалют обучение телеграм", "crypto_scalp", 2.5),
    ("марафон трейдинг с 100 долларов телеграм", "crypto_signals", 2.5),
    ("лучший индикатор tradingview скрипты телеграм", "crypto_tv", 2.4),
    ("связка p2p арбитраж криптовалют телеграм", "crypto_p2p", 2.5),
    ("международный p2p арбитраж крипты телеграм", "crypto_p2p", 2.5),
    ("снайпер бот солана мемкоины телеграм", "crypto_solana", 2.5),
    ("как торговать мемкоины на солане бот телеграм", "crypto_solana", 2.5),
    ("дефи фарминг ликвидность крипта телеграм", "crypto_defi", 2.3),
    ("крипто портфель на бычий рынок телеграм", "crypto_signals", 2.3),
    ("обмен крипты на наличные телеграм бот", "crypto_exchange", 2.5),
    ("вывод usdt на карту без блокировки телеграм", "crypto_exchange", 2.5),
    # EN High-Value Crypto / Bots
    ("solana copy trading bot telegram tutorial", "crypto_solana", 2.5),
    ("dexscreener sniper bot telegram setup", "crypto_solana", 2.5),
    ("mev bot ethereum arbitrage telegram", "crypto_bot_en", 2.5),
    ("freqtrade binance bot telegram setup", "crypto_bot_en", 2.5),
    ("crypto whale tracker alert telegram bot", "crypto_signals", 2.4),
    ("bybit trading bot python telegram", "crypto_bot_en", 2.5),
    ("funding rate arbitrage crypto telegram", "crypto_p2p", 2.5),
    # VPN / Proxy / Anti-Detect / Bypass
    ("рабочий впн для пк ютуб дискорд телеграм", "vpn_bypass", 2.2),
    ("бесплатный vless vpn ключ телеграм бот", "vpn_vless", 2.2),
    ("outline vpn ключи бесплатно телеграм", "vpn_vless", 2.2),
    ("amnezia vpn настройка vps телеграм", "vpn_vless", 2.2),
    ("лучший впн для айфона в россии телеграм", "vpn_youtube", 2.2),
    ("впн для инстаграм и ютуб телеграм бот", "vpn_bot", 2.2),
    ("мобильные прокси для арбитража купить телеграм", "proxy_arb", 2.1),
    ("резидентские прокси для мультиаккинга телеграм", "proxy_arb", 2.1),
    ("антидетект браузер для аирдропов телеграм", "proxy_arb", 2.1),
    # Payments / Foreign Cards / Steam / AI
    ("виртуальная карта для оплаты зарубежных сервисов телеграм", "pay_service", 2.3),
    ("как оплатить chatgpt plus из россии телеграм", "pay_service", 2.3),
    ("как оплатить midjourney подписку телеграм бот", "pay_service", 2.2),
    ("пополнить баланс стим без комиссии телеграм бот", "steam_topup", 2.0),
    ("купить звезды телеграм дешевле бот", "pay_service", 2.1),
    ("купить телеграм премиум дешево бот", "pay_service", 2.1),
]

DEEP_GITHUB_QUERIES = [
    ("t.me crypto sniper in:readme stars:5..3000", "gh_solana_bot", 2.5),
    ("t.me tradingview bot in:readme stars:5..3000", "gh_crypto_bot", 2.4),
    ("t.me binance bot in:readme stars:10..3000", "gh_crypto_bot", 2.4),
    ("t.me freqtrade in:readme stars:5..3000", "gh_crypto_bot", 2.4),
    ("t.me copytrade in:readme stars:5..3000", "gh_solana_bot", 2.5),
    ("t.me mev bot in:readme stars:5..3000", "gh_arb_bot", 2.5),
    ("t.me পাম্প pumpfun in:readme stars:3..3000", "gh_solana_bot", 2.5),
    ("t.me shadowrocket v2ray in:readme stars:10..2000", "gh_vpn", 2.2),
    ("t.me outline vpn in:readme stars:5..2000", "gh_vpn", 2.2),
    ("t.me p2p crypto in:readme stars:5..2000", "gh_crypto_bot", 2.5),
]


def harvest_youtube_deep(
    query: str, niche: str, weight: float, max_videos: int = 22
) -> List[Tuple[SourceContext, str]]:
    results: List[Tuple[SourceContext, str]] = []
    session = requests.Session()
    session.headers.update(
        {"User-Agent": UA, "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8"}
    )
    vids: List[str] = []
    try:
        q_enc = urllib.parse.quote_plus(query)
        # View count sorted (sp=CAMSAhAB) + Relevance
        for suffix in ("&sp=CAMSAhAB", ""):
            r = session.get(
                f"https://www.youtube.com/results?search_query={q_enc}{suffix}",
                timeout=8,
            )
            vids.extend(re.findall(r"\"videoId\":\"([a-zA-Z0-9_-]{11})\"", r.text))
        vids = list(dict.fromkeys(vids))[:max_videos]
    except Exception:
        return results

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [
            ex.submit(fetch_youtube_video_innertube, session, v, niche, weight)
            for v in vids
        ]
        for f in concurrent.futures.as_completed(futs):
            item = f.result()
            if item:
                results.append(item)
    return results


def harvest_github_deep() -> List[Tuple[SourceContext, str]]:
    results: List[Tuple[SourceContext, str]] = []
    for q, niche, weight in DEEP_GITHUB_QUERIES:
        try:
            cmd = [
                "gh",
                "api",
                "-X",
                "GET",
                "search/repositories",
                "-f",
                f"q={q}",
                "-f",
                "per_page=15",
                "-f",
                "sort=stars",
            ]
            out = subprocess.check_output(cmd, text=True, timeout=12)
            data = json.loads(out)
            for repo in data.get("items", []):
                full_name = repo["full_name"]
                stars = int(repo.get("stargazers_count", 0))
                html_url = repo["html_url"]
                title = f"{full_name} ({(repo.get('description') or '')[:55]})"
                try:
                    rm_out = subprocess.check_output(
                        ["gh", "api", f"repos/{full_name}/readme", "--jq", ".content"],
                        text=True,
                        timeout=8,
                    )
                    readme_text = base64.b64decode(rm_out).decode(
                        "utf-8", errors="ignore"
                    )
                    ctx = SourceContext(
                        source_type="github",
                        source_id=full_name,
                        source_url=html_url,
                        source_title=title,
                        views_or_stars=stars * 100,
                        niche=niche,
                        niche_weight=weight,
                    )
                    results.append((ctx, readme_text))
                except Exception:
                    continue
        except Exception:
            continue
    return results


def main():
    t0 = time.time()
    conn = init_db()
    # Remove any placeholder handles from previous findings
    for ph in PLACEHOLDER_HANDLES:
        conn.execute("DELETE FROM findings WHERE target_key = ?", (ph,))
    conn.commit()

    # Load existing target cache so we don't re-verify already-checked handles/domains
    cached_tg: Dict[str, Tuple[str, str]] = {}
    cached_dom: Dict[str, Tuple[str, str]] = {}
    for key, ttype, st, det in conn.execute(
        "SELECT target_key, target_type, status, details FROM target_cache"
    ):
        if st not in ("ERROR", "RATE_LIMITED"):
            if ttype == "telegram":
                cached_tg[key] = (st, det)
            else:
                cached_dom[key] = (st, det)

    print(
        f"[*] Loaded {len(cached_tg)} cached TG handles & {len(cached_dom)} cached domains."
    )
    print(
        f"[*] Running Deep Harvest across {len(DEEP_YOUTUBE_QUERIES)} YouTube queries + {len(DEEP_GITHUB_QUERIES)} GitHub queries..."
    )

    all_sources: List[Tuple[SourceContext, str]] = []
    seen_source_ids: Set[str] = set()

    for idx, (query, niche, weight) in enumerate(DEEP_YOUTUBE_QUERIES, 1):
        items = harvest_youtube_deep(query, niche, weight, max_videos=20)
        new_items = [it for it in items if it[0].source_id not in seen_source_ids]
        for it in new_items:
            seen_source_ids.add(it[0].source_id)
        all_sources.extend(new_items)
        if idx % 5 == 0 or idx == len(DEEP_YOUTUBE_QUERIES):
            print(
                f"  [+] Progress {idx}/{len(DEEP_YOUTUBE_QUERIES)} queries -> {len(all_sources)} unique videos collected"
            )

    gh_items = harvest_github_deep()
    for it in gh_items:
        if it[0].source_id not in seen_source_ids:
            seen_source_ids.add(it[0].source_id)
            all_sources.append(it)
    print(
        f"  [+] Added GitHub repos -> {len(all_sources)} total new sources in this batch"
    )

    tg_map: Dict[str, List[SourceContext]] = {}
    dom_map: Dict[str, List[SourceContext]] = {}

    for ctx, text in all_sources:
        tg_handles, domains = extract_targets_from_text(text, max_handles_per_source=15)
        for h in tg_handles:
            if h not in PLACEHOLDER_HANDLES:
                tg_map.setdefault(h, []).append(ctx)
        for d in domains:
            dom_map.setdefault(d, []).append(ctx)

    unchecked_tg = [h for h in tg_map if h not in cached_tg]
    unchecked_dom = [d for d in dom_map if d not in cached_dom]
    print(
        f"[*] Verifying {len(unchecked_tg)} NEW Telegram handles and {len(unchecked_dom)} NEW domains..."
    )

    tg_results = dict(cached_tg)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        fut_to_h = {ex.submit(verify_tg_handle, h): h for h in unchecked_tg}
        for fut in concurrent.futures.as_completed(fut_to_h):
            h = fut_to_h[fut]
            tg_results[h] = fut.result()

    dom_results = dict(cached_dom)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        fut_to_d = {ex.submit(verify_domain, d): d for d in unchecked_dom}
        for fut in concurrent.futures.as_completed(fut_to_d):
            d = fut_to_d[fut]
            dom_results[d] = fut.result()

    now_ts = int(time.time())
    interesting_tg = {"FREE_CHANNEL_HANDLE", "DEAD_BOT_HANDLE", "FRAGMENT_LISTED"}
    interesting_dom = {"AVAILABLE_DOMAIN", "AVAILABLE_DOMAIN_NX", "EXPIRED_PENDING"}

    for h in unchecked_tg:
        status, details = tg_results[h]
        conn.execute(
            "INSERT OR REPLACE INTO target_cache VALUES (?, 'telegram', ?, ?, ?)",
            (h, status, details, now_ts),
        )

    for d in unchecked_dom:
        status, details = dom_results[d]
        conn.execute(
            "INSERT OR REPLACE INTO target_cache VALUES (?, 'domain', ?, ?, ?)",
            (d, status, details, now_ts),
        )

    for h, ctxs in tg_map.items():
        status, details = tg_results.get(h, ("ERROR", ""))
        if status in interesting_tg and h not in PLACEHOLDER_HANDLES:
            best_ctx = max(ctxs, key=lambda c: c.views_or_stars)
            total_views = sum(c.views_or_stars for c in ctxs)
            ev = round(math.log10(max(total_views, 10)) * best_ctx.niche_weight, 2)
            conn.execute(
                """INSERT OR REPLACE INTO findings
                   (target_key, target_type, status, details, source_type, source_url, source_title, views_or_stars, niche, ev_score, discovered_at)
                   VALUES (?, 'telegram', ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    h,
                    status,
                    details,
                    best_ctx.source_type,
                    best_ctx.source_url,
                    best_ctx.source_title,
                    total_views,
                    best_ctx.niche,
                    ev,
                    now_ts,
                ),
            )

    for d, ctxs in dom_map.items():
        status, details = dom_results.get(d, ("ERROR", ""))
        if status in interesting_dom:
            best_ctx = max(ctxs, key=lambda c: c.views_or_stars)
            total_views = sum(c.views_or_stars for c in ctxs)
            ev = round(math.log10(max(total_views, 10)) * best_ctx.niche_weight, 2)
            conn.execute(
                """INSERT OR REPLACE INTO findings
                   (target_key, target_type, status, details, source_type, source_url, source_title, views_or_stars, niche, ev_score, discovered_at)
                   VALUES (?, 'domain', ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    d,
                    status,
                    details,
                    best_ctx.source_type,
                    best_ctx.source_url,
                    best_ctx.source_title,
                    total_views,
                    best_ctx.niche,
                    ev,
                    now_ts,
                ),
            )

    conn.commit()

    # Export all cumulative verified findings from DB sorted by actionability & EV score
    rows = conn.execute("""
        SELECT target_key, target_type, status, details, source_type, source_url, source_title, MAX(views_or_stars) as max_v, niche, MAX(ev_score) as max_ev, COUNT(*) as cnt
        FROM findings
        GROUP BY target_key
        ORDER BY
            CASE WHEN status IN ('FREE_CHANNEL_HANDLE', 'AVAILABLE_DOMAIN') THEN 1 ELSE 0 END DESC,
            max_ev DESC,
            max_v DESC
    """).fetchall()

    total_checked_tg = conn.execute(
        "SELECT COUNT(*) FROM target_cache WHERE target_type='telegram'"
    ).fetchone()[0]
    total_checked_dom = conn.execute(
        "SELECT COUNT(*) FROM target_cache WHERE target_type='domain'"
    ).fetchone()[0]

    lines = [
        "# GhostLink Radar v3 — Cumulative Deep Scan Findings",
        f"- **Total Unique `@usernames` Verified:** {total_checked_tg}",
        f"- **Total Unique External Domains Verified:** {total_checked_dom}",
        f"- **Total Actionable Unclaimed Assets:** {len(rows)}",
        "",
        "| Target | Type | Status | Traffic / Weight | Niche | Source Video / Repo |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for (
        key,
        ttype,
        status,
        details,
        stype,
        surl,
        stitle,
        max_v,
        niche,
        max_ev,
        cnt,
    ) in rows:
        disp_key = f"@{key}" if ttype == "telegram" else key
        metric = f"{max_v:,} views" if stype == "youtube" else f"{max_v // 100:,} ★"
        lines.append(
            f"| `{disp_key}` | {ttype} | **{status}** | **{metric}** (EV `{max_ev}`) | `{niche}` | [{stitle}]({surl}) |"
        )

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    elapsed = round(time.time() - t0, 1)
    print(
        f"[*] Deep scan completed in {elapsed}s. Total cumulative actionable assets: {len(rows)}."
    )


if __name__ == "__main__":
    main()
