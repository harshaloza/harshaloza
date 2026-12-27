from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import re


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.counts = {}
        self.day = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs and "id" in attrs:
            self.dates[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        if tag == "tool-tip":
            self.day = self.dates.get(attrs.get("for"))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.day = None

    def handle_data(self, data):
        match = re.match(r"(No|[\d,]+) contributions? on ", data.strip())
        if self.day and match:
            value = match[1].replace(",", "")
            self.counts[self.day] = 0 if value == "No" else int(value)


today = datetime.now(timezone.utc).date()
joined = date(2019, 2, 25)
years = today.year - joined.year - (today < joined.replace(year=today.year))
calendar = Calendar()
request = Request(f"https://github.com/users/harshaloza/contributions?to={today}",
                  headers={"Accept-Language": "en", "User-Agent": "harshaloza-profile"})
with urlopen(request, timeout=30) as response:
    calendar.feed(response.read().decode())
# Require all seven days so a missing cell never silently counts as zero.
total = sum(calendar.counts[today - timedelta(days=i)] for i in range(7))
noun = "contribution" if total == 1 else "contributions"
line = f"Joined GitHub {years} years ago · {total:,} {noun} in the last 7 days"
path = Path("README.md")
before, rest = path.read_text(encoding="utf8").split("<!-- github:start -->")
_, after = rest.split("<!-- github:end -->")
path.write_text(f"{before}<!-- github:start -->\n  <sub>{line}</sub>\n  <!-- github:end -->{after}", encoding="utf8")
print(line)
