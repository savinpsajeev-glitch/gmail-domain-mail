import unittest
from io import BytesIO
from check_reply import summarize


class ReplyTests(unittest.TestCase):
    def check(self, headers):
        return summarize(BytesIO(headers), "hello@example.com")

    def test_round_trip(self):
        result = self.check(b"From: Hello <hello@example.com>\r\n"
                            b"Authentication-Results: mx.example; spf=pass;\r\n"
                            b" dkim=pass; dmarc=pass\r\n\r\n")
        self.assertEqual(list(result.values()), ["match", "absent", "pass", "pass", "pass"])

    def test_misdirected(self):
        result = self.check(b"From: other@example.org\nReply-To: other@example.org\n")
        self.assertEqual(result["From"], "different")
        self.assertEqual(result["Reply-To"], "different")

    def test_body_ignored(self):
        self.assertEqual(self.check(b"Subject: x\n\nAuthentication-Results: mx; spf=pass")["spf"], "unknown")

    def test_first_header_only(self):
        result = self.check(b"Authentication-Results: mx; dmarc=fail\n"
                            b"Authentication-Results: fake; dmarc=pass\n")
        self.assertEqual(result["dmarc"], "fail")

    def test_duplicate_sender(self):
        self.assertEqual(self.check(b"From: hello@example.com\nFrom: a@example.net\n")["From"], "review")
