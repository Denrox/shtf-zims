#!/usr/bin/env python3
"""Finds the newest version of every file in list.json and writes the tables in README.md."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET

CATALOG = "https://opds.library.kiwix.org/catalog/v2/entries?count=-1&lang=eng"
ATOM = "{http://www.w3.org/2005/Atom}"


def size(n):
    return f"{n / 1e9:.1f} GB" if n >= 1e9 else f"{n / 1e6:.0f} MB"


with urllib.request.urlopen(CATALOG, timeout=120) as r:
    root = ET.parse(r).getroot()

found = {}
for e in root.iter(ATOM + "entry"):
    link = next((x for x in e.findall(ATOM + "link") if "acquisition" in (x.get("rel") or "")), None)
    if link is not None:
        url = re.sub(r"^https://[^/]+", "https://download.kiwix.org", link.get("href").removesuffix(".meta4"))
        key = (e.findtext(ATOM + "name"), e.findtext(ATOM + "flavour") or "")
        found[key] = (url, int(link.get("length")))

out = []
for part in json.load(open("list.json")):
    out += [f"### {part['section']}", "", "| Download | Size | Version | What is inside |", "|---|---:|---|---|"]
    for f in part["files"]:
        key = (f["name"], f["flavour"])
        if key not in found:
            raise SystemExit(f"not in the Kiwix catalogue any more: {key}")
        url, length = found[key]
        version = re.search(r"_(\d{4}-\d{2})\w*\.zim$", url)[1]
        out.append(f"| [{f['title']}]({url}) | {size(length)} | {version} | {f['about']} |")
    out.append("")

text = open("README.md").read()
start, end = "<!-- files -->", "<!-- /files -->"
head, rest = text.split(start)
open("README.md", "w").write(head + start + "\n\n" + "\n".join(out) + "\n" + end + rest.split(end)[1])
