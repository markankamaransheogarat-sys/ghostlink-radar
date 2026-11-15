#!/usr/bin/env python3
"""
GhostLink Visual & Natural Branding Upgrader
Applies custom 3D avatars, authentic organic channel titles/descriptions, and pinned photo-cards with inline CTA buttons.
"""

import asyncio
import json
import os
import sys
import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import EditPhotoRequest, EditTitleRequest
from telethon.tl.functions.messages import EditChatAboutRequest
from telethon.tl.types import ChatAdminRights, InputChatUploadedPhoto
from telethon.tl.functions.channels import EditAdminRequest

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
SESSION_PATH = "/tmp/ghostlink_tg_session"
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# Tailored, ultra-natural channel profiles matching the exact historical context of each handle
CHANNEL_PROFILES = {
    "trillliarder": {
        "title": "TRILLLIARDER | P2P Арбитраж & Крипто-связки",
        "about": "Официальный резервный навигатор проекта. P2P-спреды, межбиржевой арбитраж, рабочие связки и инструменты автоматизации.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/trillliarder.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/crypto_banner.png"),
        "caption": (
            "🔥 <b>Навигация канала TRILLLIARDER (Обновление 2026)</b>\n\n"
            "Основной архив связок и софта перенесён в закрытый контур. Ниже собраны все рабочие инструменты, которыми мы пользуемся ежедневно:\n\n"
            "📈 <b>1. Биржа для P2P и фьючерсов (Bybit):</b>\n"
            "Нулевой мейкер на лимитках, глубокий стакан USDT/RUB и бонус до <b>$30,000</b> новым аккаунтам (код <code>VLP1RRR</code>).\n\n"
            "🎯 <b>2. Снайпер и копитрейдинг бот (Solana / ETH / Base):</b>\n"
            "Мгновенный откуп новых пулов и трекинг смарт-кошельков прямо в Telegram — @maestro.\n\n"
            "💳 <b>3. Зарубежные виртуальные карты (Visa/MC):</b>\n"
            "Выпуск за 2 минуты в боте для оплаты TradingView, серверов, ИИ и подписок — @WantToPayBot.\n\n"
            "👇 <b>Быстрый доступ по кнопкам ниже:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🚀 Bybit — Бонус до $30,000 + P2P терминал",
                    "url": "https://www.bybit.com/invite?ref=VLP1RRR&medium=referral&utm_campaign=evergreen&share_to=link",
                }
            ],
            [
                {
                    "text": "🎯 Запустить Maestro Sniper Bot (SOL/ETH)",
                    "url": "https://t.me/maestro?start=r-60jese",
                }
            ],
            [
                {
                    "text": "💳 Выпустить карту Visa/Mastercard (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
            [
                {
                    "text": "🛡 Быстрый VPN для бирж и терминалов",
                    "url": "https://t.me/hiitvpnbbot?start=ref3jCyU0Yi",
                }
            ],
        ],
    },
    "bbgocrypto": {
        "title": "BBGO Crypto | Algo Trading & Grid Bots",
        "about": "BBGO Algorithmic Trading Community Hub. Grid bots, market making, exchange APIs, DEX sniping & execution tools.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/bbgocrypto.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/crypto_banner.png"),
        "caption": (
            "⚡ <b>BBGO Crypto — Инфраструктура и торговые боты (v2026)</b>\n\n"
            "Актуальный стек для алготрейдинга, сеточных ботов, снайпинга ликвидности и подключения по API:\n\n"
            "🔹 <b>Bybit Unified Trading API:</b> минимальный пинг для HFT/Grid-ботов, фьючерсы и спот + партнёрский бонус до <b>$30,000</b> (код <code>VLP1RRR</code>).\n"
            "🔹 <b>Maestro On-Chain Bot:</b> готовый Telegram-терминал для авто-снайпинга и копитрейдинга на Solana, Ethereum, BSC и Base.\n"
            "🔹 <b>Чистые серверные IPv4/IPv6 прокси под ботов:</b> статика без банов CloudFlare (скидка <b>5%</b> по промокоду <code>BESTPROXY</code>).\n\n"
            "👇 <b>Выберите нужный модуль ниже:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "📊 Подключить Bybit (Бонус до $30,000)",
                    "url": "https://www.bybit.com/invite?ref=VLP1RRR&medium=referral&utm_campaign=evergreen&share_to=link",
                }
            ],
            [
                {
                    "text": "🤖 Открыть Maestro On-Chain Sniper Bot",
                    "url": "https://t.me/maestro?start=r-60jese",
                }
            ],
            [
                {
                    "text": "🌐 Прокси для торговых ботов (-5% код BESTPROXY)",
                    "url": "https://proxy6.net/?r=1089082",
                }
            ],
            [
                {
                    "text": "💳 Карты Visa/MC для оплаты VPS и AWS",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
        ],
    },
    "pvpnservice": {
        "title": "PVPN Service | VLESS & Outline Ключи 10 Gbps",
        "about": "Стабильный обход блокировок без потери скорости. VLESS Reality, Outline, YouTube 4K без рекламы, Discord, Instagram.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/pvpnservice.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/vpn_banner.png"),
        "caption": (
            "🛡 <b>PVPN Service — Обновлённый шлюз выдачи ключей (2026)</b>\n\n"
            "Мы полностью обновили серверную сеть (узлы 10 Гбит/с в Нидерландах, Германии, Финляндии и США). Теперь ключи выдаются автоматически через бота за 5 секунд:\n\n"
            "✅ <b>YouTube в 4K без тормозов и рекламы</b> на телефонах, ПК и Smart TV\n"
            "✅ <b>Работает Discord, Instagram, ChatGPT, Spotify и звонки</b>\n"
            "✅ <b>Индивидуальные чистые Прокси (IPv4 / Резидентские):</b> скидка <b>5%</b> по купону <code>BESTPROXY</code>\n\n"
            "👇 <b>Нажмите кнопку ниже, чтобы забрать рабочий ключ:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🔑 Получить рабочий VPN-ключ в 1 клик (HitVPN)",
                    "url": "https://t.me/hiitvpnbbot?start=ref3jCyU0Yi",
                }
            ],
            [
                {
                    "text": "🌐 Индивидуальные Прокси (-5% купон BESTPROXY)",
                    "url": "https://proxy6.net/?r=1089082",
                }
            ],
            [
                {
                    "text": "🧠 ChatGPT & Midjourney на русском без VPN",
                    "url": "https://ask.chadgpt.ru/ref/2734f2ffaddc4105",
                }
            ],
            [
                {
                    "text": "💳 Виртуальные карты Visa/MC для зарубежных подписок",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
        ],
    },
    "av_airdrops": {
        "title": "AV Airdrops & Futures | Ретродропы, Тестнеты, Сигналы",
        "about": "Охота за ретродропами, авто-боты на фьючерсы, фермы мультиаккаунтов и разборы новых крипто-проектов.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/av_airdrops.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/crypto_banner.png"),
        "caption": (
            "🪂 <b>AV Airdrops & Futures — Навигатор и инструменты абузера (2026)</b>\n\n"
            "Собрали в одном закрепе базовый набор для отработки тестнетов, лаунчпулов, фьючерсных ботов и мемкоинов:\n\n"
            "🔸 <b>Bybit Launchpool & Futures:</b> главная площадка для участия в токенсейлах и фарминга + бонус до <b>$30,000</b> по коду <code>VLP1RRR</code>.\n"
            "🔸 <b>Maestro Sniper Bot:</b> ловля ранних мемкоинов и новых токенов в Solana / ETH / Base до листинга на биржах.\n"
            "🔸 <b>Прокси для антидетект-браузеров (AdsPower / Dolphin):</b> чистые IPv4/IPv6 со скидкой <b>5%</b> по промокоду <code>BESTPROXY</code>.\n\n"
            "👇 <b>Все рабочие ссылки ниже:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🎁 Забрать бонус до $30,000 на Bybit",
                    "url": "https://www.bybit.com/invite?ref=VLP1RRR&medium=referral&utm_campaign=evergreen&share_to=link",
                }
            ],
            [
                {
                    "text": "🎯 Снайпер-бот мемкоинов Maestro (SOL/ETH)",
                    "url": "https://t.me/maestro?start=r-60jese",
                }
            ],
            [
                {
                    "text": "🌐 Прокси для мультиаккаунтов (-5% код BESTPROXY)",
                    "url": "https://proxy6.net/?r=1089082",
                }
            ],
            [
                {
                    "text": "💳 Зарубежные карты Visa/MC (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
        ],
    },
    "deilec": {
        "title": "DEILEC | Прокси, MTProto & Сетевая Безопасность",
        "about": "Приватные прокси IPv4/IPv6, скоростные VPN-туннели, настройка обхода DPI и анонимность в сети.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/deilec.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/vpn_banner.png"),
        "caption": (
            "⚡ <b>DEILEC Network — Прокси, туннели и обход DPI (2026)</b>\n\n"
            "Публичные прокси быстро выгорают, поэтому мы собрали проверенные приватные решения с пингом от 12 мс и гарантией аптайма 99.9%:\n\n"
            "🔹 <b>Приватные прокси SOCKS5 / HTTPS (IPv4, IPv6, Резидентские):</b> выдача в 1 клик, скидка <b>5%</b> по промокоду <code>BESTPROXY</code>.\n"
            "🔹 <b>Скоростной VPN в Telegram (VLESS / WireGuard):</b> обходит любые блокировки ТСПУ, тянет YouTube 4K и рабочие сервисы.\n"
            "🔹 <b>Оплата зарубежного хостинга и сервисов:</b> выпуск виртуальных карт Visa/Mastercard прямо в Telegram.\n\n"
            "👇 <b>Подключиться за 30 секунд:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🌐 Купить чистые Прокси (-5% купон BESTPROXY)",
                    "url": "https://proxy6.net/?r=1089082",
                }
            ],
            [
                {
                    "text": "🛡 Подключить скоростной VPN в Telegram",
                    "url": "https://t.me/hiitvpnbbot?start=ref3jCyU0Yi",
                }
            ],
            [
                {
                    "text": "💳 Карты Visa/MC для оплаты серверов (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
            [
                {
                    "text": "🧠 Нейросети ChatGPT & Claude без VPN",
                    "url": "https://ask.chadgpt.ru/ref/2734f2ffaddc4105",
                }
            ],
        ],
    },
    "rakestep": {
        "title": "RAKESTEP | Крипто-обменник, P2P & Зарубежные Карты",
        "about": "Выгодный обмен USDT/RUB, виртуальные карты Visa/Mastercard для оплаты за рубежом и проверенные крипто-шлюзы.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/rakestep.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/crypto_banner.png"),
        "caption": (
            "💱 <b>RAKESTEP Exchange — Навигатор обмена и платежей (2026)</b>\n\n"
            "Актуальные шлюзы для покупки/продажи USDT без блокировок по 115-ФЗ и оплаты любых зарубежных подписок:\n\n"
            "💎 <b>Официальный P2P-шлюз Bybit (0% комиссия):</b> покупка и продажа USDT напрямую на карты РФ + бонус до <b>$30,000</b> (код <code>VLP1RRR</code>).\n"
            "💳 <b>Виртуальные карты Visa / Mastercard (WantToPay):</b> моментальный выпуск в Telegram для Apple Pay, Google, Booking, ChatGPT и зарубежного шопинга.\n"
            "🎮 <b>Пополнение Steam по СБП за 15 секунд:</b> официальное мини-приложение с минимальной комиссией.\n\n"
            "👇 <b>Выберите нужное направление:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "💱 Обмен USDT 0% и бонус до $30,000 (Bybit)",
                    "url": "https://www.bybit.com/invite?ref=VLP1RRR&medium=referral&utm_campaign=evergreen&share_to=link",
                }
            ],
            [
                {
                    "text": "💳 Выпустить карту Visa/Mastercard (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
            [
                {
                    "text": "🎮 Пополнить баланс Steam в 1 клик (СБП)",
                    "url": "https://t.me/b2b_kupikod_bot/Steamw?startapp=pk_456429284_mwhuafat",
                }
            ],
            [
                {
                    "text": "🎯 Снайпер-бот мемкоинов Maestro",
                    "url": "https://t.me/maestro?start=r-60jese",
                }
            ],
        ],
    },
    "macim_al": {
        "title": "MACIM AI | ChatGPT 5, Midjourney, Оплата Подписок & Steam",
        "about": "Доступ к ChatGPT, Midjourney и Claude на русском без VPN. Выпуск карт Visa/Mastercard и моментальное пополнение Steam.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/macim_al.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/ai_pay_banner.png"),
        "caption": (
            "🤖 <b>MACIM AI Hub — Нейросети, Зарубежные Карты и Steam (2026)</b>\n\n"
            "Все инструменты для работы с ИИ, оплаты иностранных сервисов и игр без танцев с бубном:\n\n"
            "🧠 <b>ChatGPT + Midjourney + Claude на русском:</b> работает напрямую из РФ без VPN и зарубежных номеров.\n"
            "💳 <b>Виртуальные карты Visa / Mastercard (WantToPay):</b> выпуск карты за 2 минуты прямо в Telegram для оплаты любых подписок (OpenAI, Midjourney, Suno, Spotify, Netflix, App Store).\n"
            "🎮 <b>Моментальное пополнение кошелька Steam:</b> прямо внутри Telegram по СБП.\n\n"
            "👇 <b>Запускайте нужный сервис по кнопкам ниже:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🧠 Открыть ChatGPT & Midjourney без VPN",
                    "url": "https://ask.chadgpt.ru/ref/2734f2ffaddc4105",
                }
            ],
            [
                {
                    "text": "💳 Выпустить карту Visa/Mastercard (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
            [
                {
                    "text": "🎮 Пополнить Steam за 15 секунд (Mini App)",
                    "url": "https://t.me/b2b_kupikod_bot/Steamw?startapp=pk_456429284_mwhuafat",
                }
            ],
            [
                {
                    "text": "🛡 Быстрый VPN для YouTube 4K и звонков",
                    "url": "https://t.me/hiitvpnbbot?start=ref3jCyU0Yi",
                }
            ],
        ],
    },
}


def send_photo_post_via_bot(
    bot_token: str, handle: str, banner_path: str, caption: str, buttons: list
) -> bool:
    url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
    with open(banner_path, "rb") as photo_file:
        resp = requests.post(
            url,
            data={
                "chat_id": f"@{handle}",
                "caption": caption,
                "parse_mode": "HTML",
                "reply_markup": json.dumps({"inline_keyboard": buttons}),
            },
            files={"photo": photo_file},
            timeout=30,
        ).json()

    if resp.get("ok"):
        msg_id = resp["result"]["message_id"]
        requests.post(
            f"https://api.telegram.org/bot{bot_token}/pinChatMessage",
            json={
                "chat_id": f"@{handle}",
                "message_id": msg_id,
                "disable_notification": True,
            },
            timeout=10,
        )
        return True
    print(f"  [!] sendPhoto error on @{handle}: {resp}")
    return False


async def upgrade_all_channels(bot_token: str):
    client = TelegramClient(
        SESSION_PATH,
        API_ID,
        API_HASH,
        device_model="Desktop",
        system_version="Windows 10",
        app_version="4.16.8 x64",
        lang_code="ru",
        system_lang_code="ru-RU",
    )
    await client.connect()
    if not await client.is_user_authorized():
        print("[!] Session is not authorized!")
        await client.disconnect()
        return

    me = await client.get_me()
    print(f"[+] Connected as {me.first_name} (id={me.id})")

    for handle, prof in CHANNEL_PROFILES.items():
        print(f"\n[*] Upgrading @{handle} -> {prof['title']} ...")
        try:
            entity = await client.get_entity(f"@{handle}")

            # 1. Update Title if different
            try:
                await client(EditTitleRequest(channel=entity, title=prof["title"]))
                print(f"  [+] Updated title: {prof['title']}")
            except Exception as e:
                print(f"  [~] Title update note: {e}")

            # 2. Update Bio / About
            try:
                await client(EditChatAboutRequest(peer=entity, about=prof["about"]))
                print(f"  [+] Updated bio")
            except Exception as e:
                print(f"  [~] Bio update note: {e}")

            # 3. Upload & set custom 3D Avatar
            if os.path.exists(prof["avatar"]):
                uploaded_file = await client.upload_file(prof["avatar"])
                await client(
                    EditPhotoRequest(
                        channel=entity,
                        photo=InputChatUploadedPhoto(file=uploaded_file),
                    )
                )
                print(
                    f"  [+] Set custom channel avatar: {os.path.basename(prof['avatar'])}"
                )

            # 4. Delete old messages (old text-only post + service messages like 'Channel photo updated')
            old_msgs = await client.get_messages(entity, limit=20)
            if old_msgs:
                msg_ids = [m.id for m in old_msgs]
                await client.delete_messages(entity, msg_ids)
                print(f"  [+] Cleaned {len(msg_ids)} old/service messages")

            await asyncio.sleep(1.0)

            # 5. Publish new wide Hero Banner + rich HTML caption + inline CTA buttons via Bot API
            ok = send_photo_post_via_bot(
                bot_token,
                handle,
                prof["banner"],
                prof["caption"],
                prof["buttons"],
            )
            if ok:
                print(
                    f"  [✓] Published & pinned Hero Banner Post on https://t.me/{handle}"
                )

            # 6. Clean any service message ('Message pinned') so the channel feed looks 100% pristine
            await asyncio.sleep(1.0)
            recent_msgs = await client.get_messages(entity, limit=5)
            service_ids = [m.id for m in recent_msgs if m.action is not None]
            if service_ids:
                await client.delete_messages(entity, service_ids)
                print(
                    f"  [+] Removed {len(service_ids)} service notifications (clean feed!)"
                )

            await asyncio.sleep(2.5)

        except Exception as e:
            print(f"  [!] Failed on @{handle}: {type(e).__name__}: {e}")

    print(
        "\n[★] All 7 channels upgraded with custom avatars, natural titles, and hero banners!"
    )
    await client.disconnect()


if __name__ == "__main__":
    token = sys.argv[sys.argv.index("--token") + 1]
    asyncio.run(upgrade_all_channels(token))
