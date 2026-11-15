import unittest
from ghostlink_radar import extract_targets_from_text
from funnel_hub import (
    add_utm,
    map_niche_to_category,
    build_post_payload,
    DEFAULT_AFFILIATES,
)


class TestGhostLinkRadar(unittest.TestCase):
    def test_extract_targets_basic_and_youtube_redirect(self):
        sample = """
        Check out our trading bot: https://t.me/AlphaQuant_Bot and channel https://t.me/s/AlphaSignalChannel
        Redirect link: https://www.youtube.com/redirect?event=video_description&q=https%3A%2F%2Fmycustomdex.io%2Fapp
        Ignore official: https://youtube.com/watch?v=123 and https://t.me/joinchat/AAAA
        """
        tg, dom = extract_targets_from_text(sample)
        self.assertIn("alphaquant_bot", tg)
        self.assertIn("alphasignalchannel", tg)
        self.assertNotIn("joinchat", tg)
        self.assertIn("mycustomdex.io", dom)
        self.assertNotIn("youtube.com", dom)

    def test_directory_dump_skipped(self):
        # > 15 handles in a single text should be skipped as a link-dump directory
        many = "\n".join(f"https://t.me/channel_num_{i:02d}" for i in range(20))
        tg, dom = extract_targets_from_text(many, max_handles_per_source=15)
        self.assertEqual(len(tg), 0)

    def test_funnel_hub_utm_and_payload(self):
        self.assertEqual(map_niche_to_category("vpn_vless"), "vpn")
        self.assertEqual(map_niche_to_category("steam_topup"), "pay_steam")
        self.assertEqual(map_niche_to_category("crypto_p2p"), "crypto")

        u1 = add_utm("https://partner.bybit.com/b/TEST", "rakestep", "crypto_exchange")
        self.assertIn("utm_source=tg_rakestep", u1)
        self.assertIn("utm_campaign=crypto_exchange", u1)

        u2 = add_utm("https://t.me/MyBot?start=ref", "rakestep", "vpn_bot")
        self.assertEqual(u2, "https://t.me/MyBot?start=ref_rakestep")

        payload = build_post_payload(
            "rakestep", "crypto_exchange", "Test Video", DEFAULT_AFFILIATES
        )
        self.assertEqual(payload["parse_mode"], "HTML")
        self.assertEqual(len(payload["reply_markup"]["inline_keyboard"]), 2)


if __name__ == "__main__":
    unittest.main()
