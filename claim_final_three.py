#!/usr/bin/env python3
"""
Claims the final 3 high-view YouTube slots (@goydapc, @buyhumref, @mansongames),
automatically waiting out any remaining Telegram FloodWait, then applies custom 3D avatars,
wide Hero Banners, and inline affiliate CTA buttons, and cleans all service messages.
"""

import asyncio
import json
import os
import sys
import time
import requests
from telethon import TelegramClient
from telethon.errors import FloodWaitError, ChannelsAdminPublicTooMuchError
from telethon.tl.functions.channels import (
    CreateChannelRequest,
    EditAdminRequest,
    UpdateUsernameRequest,
)
from telethon.tl.types import ChatAdminRights
from upgrade_channel_visuals import send_photo_post_via_bot

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
SESSION_PATH = "/tmp/ghostlink_tg_session"
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

FINAL_THREE = {
    "goydapc": {
        "title": "GOYDA PC | Пополнение Steam & Обход блокировок игр",
        "about": "Как купить недоступные игры в Steam, сменить регион и пополнить баланс с минимальной комиссией за 15 секунд.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/goydapc.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/steam_banner.png"),
        "caption": (
            "🎮 <b>GOYDA PC — Пополнение Steam и покупка недоступных игр (2026)</b>\n\n"
            "Все актуальные инструменты из ролика, чтобы покупать любые игры и пополнять кошелёк Steam (РФ / Казахстан / Турция / СНГ) без переплат:\n\n"
            "⚡ <b>1. Официальный бот пополнения Steam по СБП (за 15 секунд):</b>\n"
            "Открывается прямо внутри Telegram, деньги приходят моментально на любой аккаунт.\n\n"
            "💳 <b>2. Зарубежная карта Visa / Mastercard (WantToPay):</b>\n"
            "Для смены региона Steam, покупки игр напрямую и оплаты PlayStation / Xbox / ChatGPT / Spotify.\n\n"
            "🛡 <b>3. Игровой VPN без потери пинга (YouTube 4K + Discord):</b>\n"
            "Работает обход блокировок Discord, голосовых чатов и лаунчеров в 1 клик.\n\n"
            "👇 <b>Выберите нужный инструмент по кнопкам ниже:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🎮 Пополнить баланс Steam за 15 сек (СБП)",
                    "url": "https://t.me/b2b_kupikod_bot/Steamw?startapp=pk_456429284_mwhuafat",
                }
            ],
            [
                {
                    "text": "💳 Карта Visa/MC для смены региона и игр",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
            [
                {
                    "text": "🛡 Быстрый VPN для Discord, Игр и YouTube 4K",
                    "url": "https://t.me/hiitvpnbbot?start=ref3jCyU0Yi",
                }
            ],
            [
                {
                    "text": "🧠 ChatGPT & Midjourney без VPN на русском",
                    "url": "https://ask.chadgpt.ru/ref/2734f2ffaddc4105",
                }
            ],
        ],
    },
    "buyhumref": {
        "title": "AIRDROP & COMBO HUB | Тапалки, Листинги и Бонусы Бирж",
        "about": "Свежие комбо, листинги токенов, вывод монет на карту и бонусы до $30,000 на Bybit.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/buyhumref.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/crypto_banner.png"),
        "caption": (
            "🐹 <b>Навигатор по аирдропам, листингам и выводу монет (2026)</b>\n\n"
            "Куда выводить токены из проектов, где ловить иксы на листингах и как забрать приветственные бонусы:\n\n"
            "🎁 <b>1. Биржа Bybit (Листинги всех топ-проектов + P2P вывод на карту):</b>\n"
            "Регистрация по партнёрской ссылке даёт бонус до <b>$30,000</b> и доступ к Launchpool (код <code>VLP1RRR</code>).\n\n"
            "🎯 <b>2. Снайпер-бот новых токенов и мемкоинов (Maestro):</b>\n"
            "Покупка монет в первые секунды старта торгов в сети TON / Solana / ETH прямо через Telegram.\n\n"
            "🌐 <b>3. Чистые прокси для ферм и мультиаккаунтов:</b>\n"
            "Индивидуальные IPv4/IPv6 прокси со скидкой <b>5%</b> по промокоду <code>BESTPROXY</code>.\n\n"
            "👇 <b>Забирайте бонусы и инструменты ниже:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "🚀 Забрать бонус до $30,000 на Bybit",
                    "url": "https://www.bybit.com/invite?ref=VLP1RRR&medium=referral&utm_campaign=evergreen&share_to=link",
                }
            ],
            [
                {
                    "text": "🎯 Снайпер-бот токенов и мемкоинов (Maestro)",
                    "url": "https://t.me/maestro?start=r-60jese",
                }
            ],
            [
                {
                    "text": "🌐 Прокси для ферм и аирдропов (-5% код BESTPROXY)",
                    "url": "https://proxy6.net/?r=1089082",
                }
            ],
            [
                {
                    "text": "💳 Виртуальные карты Visa/MC (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
        ],
    },
    "mansongames": {
        "title": "MANSON GAMES | Дешёвое пополнение Steam & Игры",
        "about": "Моментальное пополнение кошелька Steam по СБП с низкой комиссией, зарубежные карты и игровые сервисы.",
        "avatar": os.path.join(ASSETS_DIR, "avatars/mansongames.png"),
        "banner": os.path.join(ASSETS_DIR, "banners/steam_banner.png"),
        "caption": (
            "🔥 <b>MANSON GAMES — Как пополнить Steam с минимальной комиссией (2026)</b>\n\n"
            "Актуальный шлюз из видео для моментального пополнения баланса Steam (аккаунты РФ, Казахстан, Турция, Украина и СНГ):\n\n"
            "🎮 <b>1. Мини-приложение пополнения Steam в Telegram:</b>\n"
            "Оплата по СБП без ввода пароля (только логин Steam), зачисление за 10–15 секунд.\n\n"
            "💳 <b>2. Виртуальные карты Visa / Mastercard (WantToPay):</b>\n"
            "Моментальный выпуск в Telegram для прямой оплаты в Steam, PS Store, Xbox, Epic Games и зарубежных сервисах.\n\n"
            "🛡 <b>3. Скоростной VPN для Discord и YouTube 4K:</b>\n"
            "Стабильная работа голосовых каналов без лагов и высокого пинга.\n\n"
            "👇 <b>Пополнить баланс или забрать карту:</b>"
        ),
        "buttons": [
            [
                {
                    "text": "⚡ Пополнить баланс Steam по СБП (Mini App)",
                    "url": "https://t.me/b2b_kupikod_bot/Steamw?startapp=pk_456429284_mwhuafat",
                }
            ],
            [
                {
                    "text": "💳 Выпустить карту Visa/MC (WantToPay)",
                    "url": "https://telegram.me/WantToPayBot?start=w17851188--DF03B",
                }
            ],
            [
                {
                    "text": "🛡 Подключить быстрый VPN (Discord + YouTube 4K)",
                    "url": "https://t.me/hiitvpnbbot?start=ref3jCyU0Yi",
                }
            ],
            [
                {
                    "text": "🎁 Бонус до $30,000 на криптобирже Bybit",
                    "url": "https://www.bybit.com/invite?ref=VLP1RRR&medium=referral&utm_campaign=evergreen&share_to=link",
                }
            ],
        ],
    },
}


async def claim_and_style_final_three(bot_token: str):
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
    bot_info = requests.get(
        f"https://api.telegram.org/bot{bot_token}/getMe", timeout=8
    ).json()
    bot_entity = await client.get_entity(bot_info["result"]["username"])

    for handle, prof in FINAL_THREE.items():
        while True:
            try:
                print(
                    f"\n[*] Attempting to create & claim @{handle} ({prof['title']})..."
                )
                created = await client(
                    CreateChannelRequest(
                        title=prof["title"],
                        about=prof["about"],
                        megagroup=False,
                        broadcast=True,
                    )
                )
                channel_entity = created.chats[0]
                await client(
                    UpdateUsernameRequest(channel=channel_entity, username=handle)
                )
                print(f"  [✓] CLAIMED @{handle}!")

                # Promote bot with full rights including change_info so Bot API can set photo without user FloodWait
                rights = ChatAdminRights(
                    change_info=True,
                    post_messages=True,
                    edit_messages=True,
                    delete_messages=True,
                    pin_messages=True,
                    invite_users=True,
                )
                await client(
                    EditAdminRequest(
                        channel=channel_entity,
                        user_id=bot_entity,
                        admin_rights=rights,
                        rank="Admin",
                    )
                )
                await asyncio.sleep(2.0)

                # Set custom 3D Avatar via Bot API
                if os.path.exists(prof["avatar"]):
                    with open(prof["avatar"], "rb") as af:
                        r_photo = requests.post(
                            f"https://api.telegram.org/bot{bot_token}/setChatPhoto",
                            data={"chat_id": f"@{handle}"},
                            files={"photo": af},
                            timeout=20,
                        ).json()
                        print(
                            f"  [+] Set custom 3D Avatar via Bot API: ok={r_photo.get('ok')}"
                        )

                # Delete initial service messages
                old_msgs = await client.get_messages(channel_entity, limit=15)
                if old_msgs:
                    await client.delete_messages(
                        channel_entity, [m.id for m in old_msgs]
                    )

                await asyncio.sleep(1.0)

                # Publish & pin Hero Banner + CTA buttons
                ok = send_photo_post_via_bot(
                    bot_token,
                    handle,
                    prof["banner"],
                    prof["caption"],
                    prof["buttons"],
                )
                if ok:
                    print(
                        f"  [★] Published & pinned Hero Banner Post on https://t.me/{handle}"
                    )

                # Clean 'Message pinned' service message
                await asyncio.sleep(1.0)
                recent_msgs = await client.get_messages(channel_entity, limit=5)
                svc = [m.id for m in recent_msgs if m.action is not None]
                if svc:
                    await client.delete_messages(channel_entity, svc)
                    print(
                        f"  [+] Cleaned {len(svc)} service notifications on @{handle}"
                    )

                await asyncio.sleep(10.0)
                break

            except FloodWaitError as e:
                print(
                    f"  [⏳] Telegram FloodWait active: {e.seconds}s remaining (~{e.seconds // 60}m {e.seconds % 60}s). Waiting automatically..."
                )
                await asyncio.sleep(e.seconds + 5)
            except ChannelsAdminPublicTooMuchError:
                print("  [!] Reached maximum 10 public channels limit on this account!")
                await client.disconnect()
                return

    print(
        "\n[★★★] ALL 10 SLOTS CLAIMED, BRANDED WITH 3D AVATARS & HERO BANNERS, AND LIVE!"
    )
    await client.disconnect()


if __name__ == "__main__":
    token = sys.argv[sys.argv.index("--token") + 1]
    asyncio.run(claim_and_style_final_three(token))
