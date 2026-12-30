"""Summarize a recipient's headers locally. No network or email sending."""
import argparse
import re
from email import policy
from email.parser import BytesHeaderParser
from itertools import takewhile


def summarize(stream, expected):
    lines = takewhile(lambda line: line not in (b"\n", b"\r\n"), stream)
    msg = BytesHeaderParser(policy=policy.default).parsebytes(b"".join(lines))

    def compare(field):
        values = msg.get_all(field, [])
        if not values:
            return "absent"
        if len(values) != 1 or values[0].defects or len(values[0].addresses) != 1:
            return "review"
        return "match" if values[0].addresses[0].addr_spec == expected else "different"

    results = {"From": compare("From"), "Reply-To": compare("Reply-To")}
    auth = str(msg.get("Authentication-Results", "")).lower()
    for method in ("spf", "dkim", "dmarc"):
        matches = re.findall(
            rf";\s*{method}\s*=\s*(pass|fail|softfail|neutral|none|temperror|permerror|policy)\b",
            auth,
        )
        results[method] = ", ".join(matches) or "unknown"
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message")
    parser.add_argument("expected_alias")
    args = parser.parse_args()
    with open(args.message, "rb") as source:
        for label, value in summarize(source, args.expected_alias).items():
            print(label, value)
