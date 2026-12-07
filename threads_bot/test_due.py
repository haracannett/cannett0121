"""見張り用の due コマンド（出すものがあるかを調べるだけ）のテスト。"""

import contextlib
import io
import unittest
from unittest import mock

import bot


def run_due(posts, state):
    out = io.StringIO()
    def fake_load(path, default):
        return {"posts": posts} if path == bot.POSTS_FILE else state

    with mock.patch.object(bot, "load_json", side_effect=fake_load), \
         mock.patch.object(bot, "validate_all", return_value=[]), \
         contextlib.redirect_stdout(out):
        code = bot.main(["due"])
    return code, out.getvalue().strip()


class DueTest(unittest.TestCase):
    # 現在時刻は本物を使うので、予定は十分に過去／未来にしておく。
    PAST = "2020-01-01T12:00:00+09:00"
    FUTURE = "2999-01-01T12:00:00+09:00"

    def test_nothing_due_before_time(self):
        posts = [{"id": "a", "scheduled_at": self.FUTURE, "text": "x"}]
        self.assertEqual(run_due(posts, {"posted": {}}), (0, "NONE"))

    def test_post_due_after_time(self):
        posts = [{"id": "a", "scheduled_at": self.PAST, "text": "x"}]
        self.assertEqual(run_due(posts, {"posted": {}}), (0, "post a"))

    def test_already_posted_is_not_due(self):
        posts = [{"id": "a", "scheduled_at": self.PAST, "text": "x"}]
        state = {"posted": {"a": {"media_id": "1"}}}
        self.assertEqual(run_due(posts, state), (0, "NONE"))

    def test_reply_missing_is_due(self):
        posts = [{"id": "a", "scheduled_at": self.PAST, "text": "x", "affiliate": {"url": "u"}}]
        state = {"posted": {"a": {"media_id": "1"}}}
        self.assertEqual(run_due(posts, state), (0, "reply a"))


if __name__ == "__main__":
    unittest.main()
