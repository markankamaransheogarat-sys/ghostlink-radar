#!/usr/bin/env python3
"""
Upgrades remaining channels via Bot API (which is NOT subject to user MTProto FloodWait!),
grants the bot `change_info=True` where possible, or sets photos/titles/banners directly via Bot API.
"""

import asyncio
import json
import os
import sys
import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import EditAdminRequest
from telethon.tl.types import ChatAdminRights
from upgrade_channel_visuals import CHANNEL_PROFILES, send_photo_post_via_bot

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
SESSION_PATH = "/tmp/ghostlink_tg_session"

REMAINING = ["av_airdrops", "deilec", "rakestep", "macim_al"]


async def finish_remaining(bot_token: str):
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

    for handle in REMAINING:
        prof = CHANNEL_PROFILES[handle]
        print(f"\n[*] Finishing @{handle} via Bot API + MTProto cleanup...")
        entity = await client.get_entity(f"@{handle}")

        # 1. Give bot `change_info=True` so Bot API can setChatPhoto, setChatTitle, setChatDescription!
        try:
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
                    channel=entity,
                    user_id=bot_entity,
                    admin_rights=rights,
                    rank="Admin",
                )
            )
            print(f"  [+] Granted change_info admin right to bot on @{handle}")
        except Exception as e:
            print(f"  [~] EditAdminRequest note: {e}")

        # 2. Set Title, Description, and Avatar via Bot API (bypasses user FloodWait!)
        r_title = requests.post(
            f"https://api.telegram.org/bot{bot_token}/setChatTitle",
            json={"chat_id": f"@{handle}", "title": prof["title"]},
            timeout=10,
        ).json()
        print(f"  [+] Bot setChatTitle: ok={r_title.get('ok')}")

        r_desc = requests.post(
            f"https://api.telegram.org/bot{bot_token}/setChatDescription",
            json={"chat_id": f"@{handle}", "description": prof["about"]},
            timeout=10,
        ).json()
        print(f"  [+] Bot setChatDescription: ok={r_desc.get('ok')}")

        with open(prof["avatar"], "rb") as af:
            r_photo = requests.post(
                f"https://api.telegram.org/bot{bot_token}/setChatPhoto",
                data={"chat_id": f"@{handle}"},
                files={"photo": af},
                timeout=20,
            ).json()
            print(f"  [+] Bot setChatPhoto: ok={r_photo.get('ok')}")

        # 3. Delete all old messages & service notifications
        old_msgs = await client.get_messages(entity, limit=25)
        if old_msgs:
            await client.delete_messages(entity, [m.id for m in old_msgs])
            print(f"  [+] Deleted {len(old_msgs)} old/service messages")

        await asyncio.sleep(1.0)

        # 4. Publish & pin wide Hero Banner Post with Inline Buttons
        ok = send_photo_post_via_bot(
            bot_token,
            handle,
            prof["banner"],
            prof["caption"],
            prof["buttons"],
        )
        if ok:
            print(f"  [✓] Published & pinned Hero Banner Post on https://t.me/{handle}")

        # 5. Clean service messages ('Message pinned' / 'Channel photo updated')
        await asyncio.sleep(1.0)
        recent_msgs = await client.get_messages(entity, limit=5)
        service_ids = [m.id for m in recent_msgs if m.action is not None]
        if service_ids:
            await client.delete_messages(entity, service_ids)
            print(
                f"  [+] Removed {len(service_ids)} service notifications (clean feed!)"
            )

        await asyncio.sleep(2.0)

    await client.disconnect()


if __name__ == "__main__":
    token = sys.argv[sys.argv.index("--token") + 1]
    asyncio.run(finish_remaining(token))
