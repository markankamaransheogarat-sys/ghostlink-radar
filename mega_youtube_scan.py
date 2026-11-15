#!/usr/bin/env python3
"""
GhostLink YouTube 50k+ Views Mega-Scanner (v4)
Scans high-view YouTube videos across 60+ viral queries and immediately verifies
discovered free Telegram handles via BOTH web check AND live MTProto CheckUsernameRequest!
"""

import asyncio
import concurrent.futures
import json
import os
import re
import sqlite3
import time
import urllib.parse
from typing import Dict, List, Set, Tuple
import requests
from telethon import TelegramClient
from telethon.tl.functions.account import CheckUsernameRequest
from telethon.errors import FloodWaitError

from ghostlink_radar import (
    DB_PATH,
    UA,
    SourceContext,
    init_db,
    extract_targets_from_text,
    verify_tg_handle,
    fetch_youtube_video_innertube,
)
from ghostlink_deep_scan import PLACEHOLDER_HANDLES

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
SESSION_PATH = "/tmp/ghostlink_tg_session"

MEGA_YOUTUBE_QUERIES = [
    # High-View Steam & Gaming Top-Up
    ("как пополнить стим в россии", "steam_topup", 2.3),
    ("как купить недоступные игры в стим", "steam_topup", 2.3),
    ("смена региона стим казахстан турция", "steam_topup", 2.3),
    ("пополнение steam с минимальной комиссией", "steam_topup", 2.3),
    ("как пополнить турецкий ps store из россии", "pay_service", 2.2),
    # High-View Foreign Cards & Subscriptions (ChatGPT, Midjourney, Spotify, Apple)
    ("зарубежная банковская карта для россиян", "pay_service", 2.5),
    ("как оплатить зарубежные сервисы из россии", "pay_service", 2.5),
    ("виртуальная карта visa mastercard в телеграм", "pay_service", 2.5),
    ("как пользоваться chatgpt в россии без впн", "pay_service", 2.4),
    ("как оплатить подписку chatgpt plus в россии", "pay_service", 2.5),
    ("бесплатный midjourney в телеграм", "pay_service", 2.3),
    ("нейросети в телеграм бесплатно", "pay_service", 2.3),
    ("как оплатить spotify и youtube premium в россии", "pay_service", 2.3),
    ("как оплатить app store и icloud в россии", "pay_service", 2.3),
    # High-View VPN / YouTube Bypass / Discord Bypass
    ("как смотреть ютуб без тормозов на пк", "vpn_youtube", 2.4),
    ("ютуб не работает что делать обход", "vpn_youtube", 2.4),
    ("как обойти блокировку дискорд и ютуб", "vpn_youtube", 2.4),
    ("лучший бесплатный впн для пк и телефона", "vpn_youtube", 2.4),
    ("быстрый впн в телеграм бот", "vpn_bot", 2.4),
    ("как настроить свой впн за 5 минут vless", "vpn_vless", 2.4),
    ("amnezia vpn инструкция настройка", "vpn_vless", 2.4),
    ("hiddify настройка бесплатные ключи", "vpn_vless", 2.4),
    ("v2raytun ключи бесплатно телеграм", "vpn_vless", 2.4),
    ("прокси для телеграм и ютуб бесплатно", "proxy_arb", 2.3),
    ("где купить дешевые прокси для арбитража", "proxy_arb", 2.3),
    # High-View Crypto / Bybit / P2P / Memecoins / Airdrops
    ("как заработать на криптовалюте с нуля", "crypto_bybit", 2.5),
    ("трейдинг с нуля обучение фьючерсы", "crypto_bybit", 2.5),
    ("bybit регистрация верификация пополнение p2p", "crypto_bybit", 2.5),
    ("p2p арбитраж с чего начать связки", "crypto_p2p", 2.5),
    ("как покупать мемкоины на солане", "crypto_solana", 2.5),
    ("торговля мемкоинами через телеграм бота", "crypto_solana", 2.5),
    ("pump fun как торговать мемкоины", "crypto_solana", 2.5),
    ("лучшие крипто боты в телеграм", "crypto_signals", 2.5),
    ("копитрейдинг криптовалют как выбрать трейдера", "crypto_bybit", 2.5),
    ("аирдропы криптовалют как заработать без вложений", "crypto_defi", 2.4),
    ("ретродропы ферма мультиаккаунтов гайд", "crypto_defi", 2.5),
    ("торговый робот для криптобиржи бесплатно", "crypto_bot_en", 2.5),
    ("индикаторы tradingview которые дают 90 точности", "crypto_tv", 2.4),
    ("смарт мани трейдинг обучение с нуля", "crypto_signals", 2.5),
    ("обмен usdt на рубли без блокировки карты 115 фз", "crypto_exchange", 2.5),
    # High-View EN Crypto & Trading Bots
    ("best solana sniper bot telegram", "crypto_solana", 2.5),
    ("how to trade memecoins on solana telegram bot", "crypto_solana", 2.5),
    ("crypto arbitrage bot tutorial python", "crypto_bot_en", 2.5),
    ("automated crypto trading bot bybit", "crypto_bot_en", 2.5),
    ("copy insider wallets solana telegram", "crypto_solana", 2.5),
]


def harvest_query(
    query: str, niche: str, weight: float
) -> List[Tuple[SourceContext, str]]:
    results: List[Tuple[SourceContext, str]] = []
    session = requests.Session()
    session.headers.update(
        {"User-Agent": UA, "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8"}
    )
    vids: List[str] = []
    try:
        q_enc = urllib.parse.quote_plus(query)
        # Sort by view count (CAMSAhAB) first to get the biggest videos!
        for suffix in ("&sp=CAMSAhAB", ""):
            r = session.get(
                f"https://www.youtube.com/results?search_query={q_enc}{suffix}",
                timeout=8,
            )
            vids.extend(re.findall(r"\"videoId\":\"([a-zA-Z0-9_-]{11})\"", r.text))
        vids = list(dict.fromkeys(vids))[:26]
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


async def main():
    conn = init_db()
    cur = conn.cursor()
    cur.execute("SELECT target_key FROM target_cache")
    already_cached: Set[str] = {r[0] for r in cur.fetchall()}
    print(f"[*] Loaded {len(already_cached)} previously scanned targets from cache.")

    print(f"[*] Harvesting {len(MEGA_YOUTUBE_QUERIES)} high-view YouTube queries...")
    all_sources: List[Tuple[SourceContext, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(harvest_query, q, n, w) for q, n, w in MEGA_YOUTUBE_QUERIES]
        for f in concurrent.futures.as_completed(futs):
            all_sources.extend(f.result())

    # Deduplicate by source URL
    unique_sources: Dict[str, Tuple[SourceContext, str]] = {}
    for ctx, body in all_sources:
        if ctx.source_url not in unique_sources:
            unique_sources[ctx.source_url] = (ctx, body)

    print(
        f"[+] Harvested {len(unique_sources)} unique YouTube videos. Extracting candidate Telegram handles..."
    )

    # Map handle -> best SourceContext (highest views)
    handle_map: Dict[str, SourceContext] = {}
    for ctx, body in unique_sources.values():
        tg_handles, _ = extract_targets_from_text(body)
        for h in tg_handles:
            if h in PLACEHOLDER_HANDLES or h.endswith("bot"):
                continue
            if f"tg:{h}" in already_cached:
                continue
            if h not in handle_map or ctx.views_or_stars > handle_map[h].views_or_stars:
                handle_map[h] = ctx

    print(
        f"[+] Found {len(handle_map)} NEW uncached Telegram channel handles. Running Stage-1 HTTP filter..."
    )

    stage1_free: List[Tuple[str, SourceContext]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=14) as ex:
        fut_to_h = {
            ex.submit(verify_tg_handle, h): (h, ctx) for h, ctx in handle_map.items()
        }
        for fut in concurrent.futures.as_completed(fut_to_h):
            h, ctx = fut_to_h[fut]
            status, details = fut.result()
            now_ts = int(time.time())
            cur.execute(
                "INSERT OR REPLACE INTO target_cache VALUES (?, ?, ?, ?, ?)",
                (f"tg:{h}", "telegram", status, details, now_ts),
            )
            if status == "FREE_CHANNEL_HANDLE":
                stage1_free.append((h, ctx))
    conn.commit()

    # Sort Stage-1 free handles by video views descending
    stage1_free.sort(key=lambda x: x[1].views_or_stars, reverse=True)
    print(
        f"[+] Stage-1 HTTP filter passed {len(stage1_free)} free handles! Running Stage-2 Live MTProto CheckUsernameRequest..."
    )

    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()

    verified_gold = []
    for h, ctx in stage1_free:
        try:
            ok = await client(CheckUsernameRequest(username=h))
            if ok:
                verified_gold.append((h, ctx))
                print(
                    f"  [★ 100% REGISTERABLE] @{h:20s} | {ctx.views_or_stars:9,d} views | {ctx.niche:14s} | {ctx.source_title[:52]} -> {ctx.source_url}"
                )
                cur.execute(
                    """
                    INSERT INTO findings (target_key, target_type, status, details, source_type, source_url, source_title, views_or_stars, niche, ev_score, discovered_at)
                    VALUES (?, 'telegram', 'FREE_CHANNEL_HANDLE', 'MTProto CheckUsername=True', ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        h,
                        ctx.source_type,
                        ctx.source_url,
                        ctx.source_title,
                        ctx.views_or_stars,
                        ctx.niche,
                        ctx.views_or_stars * ctx.niche_weight,
                        int(time.time()),
                    ),
                )
                conn.commit()
            else:
                print(
                    f"  [- reserved]          @{h:20s} ({ctx.views_or_stars:,} views)"
                )
        except FloodWaitError as e:
            print(f"  [!] FloodWait on CheckUsername ({e.seconds}s)")
            break
        except Exception as e:
            print(
                f"  [- {type(e).__name__[:14]:14s}] @{h:20s} ({ctx.views_or_stars:,} views)"
            )
        await asyncio.sleep(0.35)

    await client.disconnect()
    conn.close()

    print(
        f"\n[=== MEGA-SCAN COMPLETE: Found {len(verified_gold)} new 100% registerable channels ===]"
    )
    for i, (h, ctx) in enumerate(verified_gold[:15], 1):
        print(
            f"{i:2d}. @{h:20s} | {ctx.views_or_stars:9,d} views | {ctx.niche:14s} | {ctx.source_title[:55]} ({ctx.source_url})"
        )


if __name__ == "__main__":
    asyncio.run(main())
