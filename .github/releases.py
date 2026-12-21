import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

repos = {
    "HARSHAL-OZA-LICENSE-MANAGER": "NEXORA",
    "NXL-TOOLS-RELEASES": "NXL Tools",
    "NEXORA-AI-RELEASES": "NEXORA AI",
    "NexoraPrinterLAN": "NexoraPrinterLAN",
    "VMC-Mitsubishi-M80-NC-Uploader": "M80 NC Uploader",
    "lan-doorbell": "LAN Doorbell",
}
rows = []
headers = {"User-Agent": "harshaloza-profile"}
if token := os.getenv("GITHUB_TOKEN"):
    headers["Authorization"] = f"Bearer {token}"
for repo, name in repos.items():
    url = f"https://api.github.com/repos/harshaloza/{repo}/releases/latest"
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        release = json.load(response)
    date = release["published_at"][:10]
    rows.append((release["published_at"], f"| {name} | [{release['tag_name']}]({release['html_url']}) | {date} |"))
table = ["| Project | Latest version | Released (UTC) |", "| --- | --- | --- |"]
table.extend(row for _, row in sorted(rows, reverse=True))
path = Path("README.md")
before, rest = path.read_text(encoding="utf8").split("<!-- releases:start -->")
_, after = rest.split("<!-- releases:end -->")
path.write_text(before + "<!-- releases:start -->\n\n" + "\n".join(table) + "\n\n<!-- releases:end -->" + after, encoding="utf8")
