#!/usr/bin/env python3
"""
GhostLink Auto-Deployer — MTProto Channel Creator + Bot API Inline Post Publisher
SECURITY NOTE: Never commit session files or bot tokens to git!
"""

import asyncio
import json
import os
import sys
import time
import requests
from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError,
    SessionPasswordNeededError,
    UsernameInvalidError,
    UsernameOccupiedError,
    ChannelsAdminPublicTooMuchError,
)
from telethon.tl.functions.channels import (
    CheckUsernameRequest,
    CreateChannelRequest,
    EditAdminRequest,
    UpdateUsernameRequest,
)
from telethon.tl.functions.account import (
    CheckUsernameRequest as AccountCheckUsernameRequest,
)
from telethon.tl.types import ChatAdminRights, InputChannelEmpty

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
SESSION_PATH = "/tmp/ghostlink_tg_session"
STATE_PATH = "/tmp/ghostlink_auth_state.json"
AFFILIATES_PATH = os.path.join(os.path.dirname(__file__), "affiliates.json")

# Prioritized list of highest-value verified free handles from our deep scan + their niche category
TARGET_CANDIDATES = [
    (
        "trillliarder",
        "crypto",
        "P2P Арбитраж и Крипто-связки (33,316 просмотров YouTube)",
    ),
    (
        "rekbmax",
        "pay_steam",
        "Оплата ChatGPT и зарубежных подписок (29,886 просмотров YouTube)",
    ),
    ("bbgocrypto", "crypto", "BBGO Crypto Trading Bot Framework (1,677 ★ GitHub)"),
    (
        "blockchaineng",
        "crypto",
        "Python Crypto Trading & Arbitrage Bots (1,445 ★ GitHub)",
    ),
    ("pvpnservice", "vpn", "Outline & VLESS VPN Ключи (6,682 просмотра YouTube)"),
    ("raydikalx", "vpn", "Free V2Ray & VLESS Configs (882 ★ GitHub)"),
    (
        "av_airdrops",
        "crypto",
        "Bybit Futures Bot & Airdrops (2,969 просмотров YouTube)",
    ),
    (
        "gotrade_manager",
        "crypto",
        "Бонусы криптобирж и трейдинг (2,340 просмотров YouTube)",
    ),
    ("deilec", "vpn", "MTProto & Прокси обход блокировок (3,151 просмотр YouTube)"),
    ("nicevpn123", "vpn", "NiceVPN Nodes & VLESS (634 ★ GitHub)"),
    ("shkeeper_updates", "crypto", "SHKeeper Crypto Payment Gateway (649 ★ GitHub)"),
    ("rakestep", "crypto", "Крипто-обменник и P2P шлюз (1,631 просмотр YouTube)"),
    (
        "macim_al",
        "pay_steam",
        "ChatGPT + Midjourney в Telegram (1,202 просмотра YouTube)",
    ),
    ("reesmoney", "crypto", "Копитрейдинг и фьючерсы с нуля (974 просмотра YouTube)"),
    ("a_overpay", "pay_steam", "Оплата зарубежных подписок (1,193 ★ GitHub)"),
    ("donut_payment", "pay_steam", "Платёжный шлюз подписок (1,193 ★ GitHub)"),
    ("mevsolutions", "crypto", "MEV Arbitrage Trading Bots (4,917 просмотров YouTube)"),
    (
        "sgtrader2020",
        "crypto",
        "TradingView Webhook Alerts & Bots (15,971 просмотр YouTube)",
    ),
    (
        "hypeaisol",
        "crypto",
        "Solana Memecoin Sniper & Dexscreener (1,691 просмотр YouTube)",
    ),
    ("proxmars", "vpn", "Прокси и MTProto шлюз (3,151 просмотр YouTube)"),
]


def get_client() -> TelegramClient:
    return TelegramClient(
        SESSION_PATH,
        API_ID,
        API_HASH,
        device_model="Desktop",
        system_version="Windows 10",
        app_version="4.16.8 x64",
        lang_code="ru",
        system_lang_code="ru-RU",
    )


async def send_code(phone: str):
    client = get_client()
    await client.connect()
    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"[+] Already authorized as {me.first_name} (@{me.username}, id={me.id})")
        await client.disconnect()
        return

    sent = await client.send_code_request(phone)
    with open(STATE_PATH, "w") as f:
        json.dump({"phone": phone, "phone_code_hash": sent.phone_code_hash}, f)
    print(f"[+] Login code sent to {phone}! Type={type(sent.type).__name__}")
    await client.disconnect()


def build_channel_post(cat: str, affiliates: dict) -> dict:
    tpl = affiliates[cat]
    buttons = [
        [{"text": tpl["btn_primary_text"], "url": tpl["btn_primary_url"]}],
        [{"text": tpl["btn_secondary_text"], "url": tpl["btn_secondary_url"]}],
    ]
    if tpl.get("btn_tertiary_text") and tpl.get("btn_tertiary_url"):
        buttons.append(
            [{"text": tpl["btn_tertiary_text"], "url": tpl["btn_tertiary_url"]}]
        )

    # Also add Maestro sniper bot button for crypto channels!
    if cat == "crypto":
        buttons.insert(
            1,
            [
                {
                    "text": "🎯 Solana / ETH Снайпер-Бот (Maestro)",
                    "url": "https://t.me/maestro?start=r-60jese",
                }
            ],
        )

    return {
        "text": f"<b>{tpl['headline']}</b>\n\n{tpl['body']}",
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": buttons},
        "channel_title": tpl["channel_title"],
        "channel_about": tpl["channel_about"],
    }


def publish_via_bot_api(bot_token: str, channel_username: str, post_data: dict) -> bool:
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    resp = requests.post(
        url,
        json={
            "chat_id": f"@{channel_username}",
            "text": post_data["text"],
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "reply_markup": post_data["reply_markup"],
        },
        timeout=10,
    ).json()
    if resp.get("ok"):
        msg_id = resp["result"]["message_id"]
        requests.post(
            f"https://api.telegram.org/bot{bot_token}/pinChatMessage",
            json={
                "chat_id": f"@{channel_username}",
                "message_id": msg_id,
                "disable_notification": True,
            },
            timeout=10,
        )
        return True
    print(f"  [!] Bot API sendMessage warning for @{channel_username}: {resp}")
    return False


async def sign_in_and_deploy(code: str, bot_token: str, password: str = ""):
    client = get_client()
    await client.connect()

    if not await client.is_user_authorized():
        with open(STATE_PATH, "r") as f:
            st = json.load(f)
        try:
            await client.sign_in(
                phone=st["phone"], code=code, phone_code_hash=st["phone_code_hash"]
            )
        except SessionPasswordNeededError:
            if not password:
                print(
                    "[!] 2FA Password Required! Re-run with --password <2FA_PASSWORD>"
                )
                await client.disconnect()
                return
            await client.sign_in(password=password)

    me = await client.get_me()
    print(f"[+] Authorized as: {me.first_name} (id={me.id})")

    # Resolve bot entity so we can promote it to channel admin
    bot_info = requests.get(
        f"https://api.telegram.org/bot{bot_token}/getMe", timeout=8
    ).json()
    if not bot_info.get("ok"):
        print(f"[!] Invalid bot token: {bot_info}")
        await client.disconnect()
        return
    bot_username = bot_info["result"]["username"]
    print(f"[+] Publisher Bot verified: @{bot_username}")
    bot_entity = await client.get_entity(bot_username)

    with open(AFFILIATES_PATH, "r", encoding="utf-8") as f:
        affiliates = json.load(f)

    claimed = []
    for handle, cat, note in TARGET_CANDIDATES:
        if len(claimed) >= 10:
            print("[*] Reached 10 public channels limit for this account.")
            break

        try:
            # 1. Pre-check if Telegram allows registering this username
            avail = await client(AccountCheckUsernameRequest(username=handle))
            if not avail:
                print(
                    f"  [-] @{handle} rejected by AccountCheckUsernameRequest (reserved/taken)"
                )
                continue
        except (UsernameInvalidError, UsernameOccupiedError) as e:
            print(f"  [-] @{handle} unavailable ({type(e).__name__})")
            continue
        except FloodWaitError as e:
            print(
                f"  [!] FloodWait on checkUsername ({e.seconds}s). Proceeding to create channel directly..."
            )

        post_data = build_channel_post(cat, affiliates)
        try:
            # 2. Create broadcast channel
            created = await client(
                CreateChannelRequest(
                    title=post_data["channel_title"],
                    about=post_data["channel_about"],
                    megagroup=False,
                    broadcast=True,
                )
            )
            channel_entity = created.chats[0]

            # 3. Assign public @username
            await client(UpdateUsernameRequest(channel=channel_entity, username=handle))
            print(f"  [✓] CLAIMED @{handle} ({note})!")

            # 4. Promote our bot to admin so it can post inline keyboard buttons
            rights = ChatAdminRights(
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
                    rank="Bot",
                )
            )
            await asyncio.sleep(1.5)

            # 5. Publish & pin rich post with inline buttons via Bot API
            ok = publish_via_bot_api(bot_token, handle, post_data)
            if not ok:
                # Fallback: send directly from user account if Bot API failed
                msg = await client.send_message(
                    channel_entity,
                    post_data["text"],
                    parse_mode="html",
                    link_preview=False,
                )
                await client.pin_message(channel_entity, msg.id, notify=False)
                print(f"  [+] Published & pinned fallback post on @{handle}")
            else:
                print(
                    f"  [+] Published & pinned Bot API inline-button card on https://t.me/{handle}"
                )

            claimed.append((handle, cat, note))
            # Respectful cooldown between channel creations
            await asyncio.sleep(12)

        except ChannelsAdminPublicTooMuchError:
            print(
                "[!] Account reached Telegram's maximum public channels limit (ChannelsAdminPublicTooMuchError)!"
            )
            break
        except FloodWaitError as e:
            print(
                f"[!] FloodWaitError ({e.seconds}s) during channel creation. Stopping batch safely."
            )
            break
        except Exception as e:
            print(f"  [!] Error on @{handle}: {type(e).__name__}: {e}")
            await asyncio.sleep(4)

    print(f"\n[*] DONE! Total claimed & deployed channels: {len(claimed)}")
    for h, c, n in claimed:
        print(f"  -> https://t.me/{h} [{c}] ({n})")

    await client.disconnect()


if __name__ == "__main__":
    if "--send-code" in sys.argv:
        phone = sys.argv[sys.argv.index("--send-code") + 1]
        asyncio.run(send_code(phone))
    elif "--sign-in" in sys.argv:
        code = sys.argv[sys.argv.index("--sign-in") + 1]
        token = sys.argv[sys.argv.index("--token") + 1]
        pwd = ""
        if "--password" in sys.argv:
            pwd = sys.argv[sys.argv.index("--password") + 1]
        asyncio.run(sign_in_and_deploy(code, token, pwd))
