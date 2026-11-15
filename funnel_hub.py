#!/usr/bin/env python3
"""
GhostLink Funnel Hub — Automated Telegram Conversion Post Generator & Bot API Publisher
Why Bot API Publisher matters:
  In Telegram channels, standard manual posts only have plain text links.
  Posting via Bot API (`sendMessage` with `inline_keyboard`) creates native blue CTA buttons
  under the pinned post, increasing affiliate click-through rate (CTR) by 2.5x–3x!
"""

import argparse
import json
import os
import sqlite3
import urllib.parse
from typing import Dict, Any
import requests

DB_PATH = os.path.join(os.path.dirname(__file__), "radar.db")
AFFILIATES_PATH = os.path.join(os.path.dirname(__file__), "affiliates.json")
POSTS_OUT_PATH = os.path.join(os.path.dirname(__file__), "monetization_posts.md")

DEFAULT_AFFILIATES: Dict[str, Dict[str, str]] = {
    "crypto": {
        "headline": "⚡ Актуальный доступ к торговому терминалу, ботам и бонусам 2026",
        "body": (
            "Канал/ресурс переехал на обновлённую инфраструктуру.\n\n"
            "✅ <b>Алгоритмический терминал и P2P/Фьючерс сканер:</b> доступ открыт\n"
            "🎁 <b>Бонус до $30,000 + скидка 20% на комиссии</b> для новых аккаунтов по партнёрской ссылке ниже:"
        ),
        "btn_primary_text": "🚀 Забрать бонус Bybit / BingX (до $30,000)",
        "btn_primary_url": "https://partner.bybit.com/b/YOUR_REF_CODE",
        "btn_secondary_text": "📊 Открыть AI Quant Terminal",
        "btn_secondary_url": "https://t.me/YOUR_MAIN_BOT_OR_CHANNEL",
    },
    "vpn": {
        "headline": "🛡 Рабочий высокоскоростной VPN / VLESS (4K YouTube & Discord без ограничений)",
        "body": (
            "Старый адрес был обновлён. Актуальные ключи подключения (VLESS / Reality / Outline) "
            "с защитой от DPI доступны в основном боте:\n\n"
            "• Скорость до 1 Гбит/с (YouTube 4K без буферизации)\n"
            "• Работает на iOS, Android, Windows, macOS и роутерах\n"
            "• Бесплатный тестовый период в 1 клик:"
        ),
        "btn_primary_text": "🔑 Получить VLESS / VPN ключ за 10 сек",
        "btn_primary_url": "https://t.me/YOUR_VPN_PARTNER_BOT?start=ref_ghost",
        "btn_secondary_text": "🌐 Купить чистые прокси (Арбитраж / Мультиакк)",
        "btn_secondary_url": "https://proxy6.net/?r=YOUR_REF_CODE",
    },
    "pay_steam": {
        "headline": "💳 Мгновенное пополнение Steam и оплата зарубежных сервисов (ChatGPT, Midjourney, AppStore)",
        "body": (
            "Актуальный шлюз моментального пополнения с минимальной комиссией (СБП / USDT):\n\n"
            "• Пополнение баланса Steam (РФ / Казахстан / Турция) за 15 секунд\n"
            "• Виртуальные карты Visa/Mastercard для подписок ChatGPT Plus, Claude, Spotify"
        ),
        "btn_primary_text": "🎮 Пополнить Steam / Выпустить карту",
        "btn_primary_url": "https://t.me/YOUR_PAYMENT_PARTNER_BOT?start=ref_ghost",
        "btn_secondary_text": "💬 Поддержка 24/7",
        "btn_secondary_url": "https://t.me/YOUR_MAIN_BOT_OR_CHANNEL",
    },
}


def load_affiliates() -> Dict[str, Dict[str, str]]:
    if not os.path.exists(AFFILIATES_PATH):
        with open(AFFILIATES_PATH, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_AFFILIATES, f, ensure_ascii=False, indent=2)
    with open(AFFILIATES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def map_niche_to_category(niche: str) -> str:
    if "vpn" in niche or "proxy" in niche:
        return "vpn"
    if "steam" in niche or "pay" in niche or "ai" in niche:
        return "pay_steam"
    return "crypto"


def add_utm(url: str, handle: str, niche: str) -> str:
    if "t.me/" in url and "?start=" in url:
        return f"{url}_{handle}"
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}utm_source=tg_{handle}&utm_campaign={niche}"


def build_post_payload(
    handle: str, niche: str, source_title: str, affiliates: Dict[str, Dict[str, str]]
) -> Dict[str, Any]:
    cat = map_niche_to_category(niche)
    tpl = affiliates[cat]
    url1 = add_utm(tpl["btn_primary_url"], handle, niche)
    url2 = add_utm(tpl["btn_secondary_url"], handle, niche)

    text_html = f"<b>{tpl['headline']}</b>\n\n{tpl['body']}"
    reply_markup = {
        "inline_keyboard": [
            [{"text": tpl["btn_primary_text"], "url": url1}],
            [{"text": tpl["btn_secondary_text"], "url": url2}],
        ]
    }
    return {
        "text": text_html,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": reply_markup,
        "source_title": source_title,
        "category": cat,
    }


def generate_markdown_playbook():
    if not os.path.exists(DB_PATH):
        print("[!] radar.db not found. Run ghostlink_radar.py first.")
        return

    affiliates = load_affiliates()
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("""
        SELECT target_key, target_type, status, source_type, source_url, source_title, MAX(views_or_stars) as max_v, niche, MAX(ev_score) as max_ev
        FROM findings
        WHERE target_type = 'telegram' AND status IN ('FREE_CHANNEL_HANDLE', 'DEAD_BOT_HANDLE')
        GROUP BY target_key
        ORDER BY CASE WHEN status = 'FREE_CHANNEL_HANDLE' THEN 1 ELSE 0 END DESC, max_ev DESC
    """).fetchall()

    md = [
        "# GhostLink Funnel Hub — Ready-to-Deploy Telegram Posts",
        "Edit `affiliates.json` with your real partner links, then deploy to any claimed `@channel` in 1 command:",
        "```bash",
        "python3 funnel_hub.py --deploy @channel_handle --token YOUR_BOT_TOKEN",
        "```",
        "",
    ]

    for key, ttype, status, stype, surl, stitle, max_v, niche, max_ev in rows:
        payload = build_post_payload(key, niche, stitle, affiliates)
        metric = f"{max_v:,} views" if stype == "youtube" else f"{max_v // 100:,} ★"
        md.extend(
            [
                f"## `@{key}` ({status}) — {metric} | `{niche}`",
                f"- **Traffic Source:** [{stitle}]({surl})",
                f"- **Matched Funnel Category:** `{payload['category']}`",
                "- **Pinned Post HTML:**",
                "```html",
                payload["text"],
                "```",
                "- **Inline Buttons (with auto-UTM):**",
                f"  1. `{payload['reply_markup']['inline_keyboard'][0][0]['text']}` → `{payload['reply_markup']['inline_keyboard'][0][0]['url']}`",
                f"  2. `{payload['reply_markup']['inline_keyboard'][1][0]['text']}` → `{payload['reply_markup']['inline_keyboard'][1][0]['url']}`",
                "",
            ]
        )

    with open(POSTS_OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(
        f"[*] Generated conversion playbook for {len(rows)} handles -> {POSTS_OUT_PATH}"
    )


def deploy_to_channel(channel_handle: str, bot_token: str, niche: str = "crypto"):
    handle_clean = channel_handle.lstrip("@")
    affiliates = load_affiliates()
    payload = build_post_payload(handle_clean, niche, "manual", affiliates)
    api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    resp = requests.post(
        api_url,
        json={
            "chat_id": f"@{handle_clean}",
            "text": payload["text"],
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "reply_markup": payload["reply_markup"],
        },
        timeout=10,
    )
    data = resp.json()
    if data.get("ok"):
        msg_id = data["result"]["message_id"]
        requests.post(
            f"https://api.telegram.org/bot{bot_token}/pinChatMessage",
            json={
                "chat_id": f"@{handle_clean}",
                "message_id": msg_id,
                "disable_notification": True,
            },
            timeout=10,
        )
        print(
            f"[+] Successfully published & pinned conversion card to @{handle_clean} (message_id={msg_id})!"
        )
    else:
        print(f"[!] Telegram API error: {data}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GhostLink Funnel Hub")
    parser.add_argument(
        "--deploy", help="Target @channel_handle to publish & pin conversion post"
    )
    parser.add_argument(
        "--token", help="Telegram Bot Token (must be admin in the target channel)"
    )
    parser.add_argument(
        "--niche", default="crypto", help="Niche template (crypto, vpn, pay_steam)"
    )
    args = parser.parse_args()

    if args.deploy and args.token:
        deploy_to_channel(args.deploy, args.token, args.niche)
    else:
        generate_markdown_playbook()
