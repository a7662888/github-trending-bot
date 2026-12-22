import tempfile
import unittest
import json
from pathlib import Path
from unittest.mock import patch
import github_trending_daily as bot

class GuardTests(unittest.TestCase):
    def test_skip_same_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"history.json"
            day = bot.datetime.datetime.now(bot.TAIPEI_TZ).date().isoformat()
            path.write_text(json.dumps({"records":{"sample":{"sent_date":day}}}))
            self.assertTrue(bot.sent_for_date(path,day))
            self.assertFalse(bot.sent_for_date(path,"2000-01-01"))
            with patch.object(bot, "load_config", return_value={"history_file":path}), patch.object(bot,"fetch_github_trending") as fetch, patch.object(bot,"DRY_RUN",False):
                bot.main()
                fetch.assert_not_called()

    def test_lost_response_stops(self):
        with patch.object(bot.smtplib,"SMTP_SSL") as smtp:
            smtp.return_value.docmd.return_value = (235,b"ok")
            smtp.return_value.sendmail.side_effect = TimeoutError()
            with self.assertRaises(SystemExit):
                bot.send_email({"sender_email":"test@example.org","smtp_password":"fixture"},"txt","html","2026-12-22")
            self.assertEqual(smtp.return_value.sendmail.call_count,1)
