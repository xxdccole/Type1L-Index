#!/usr/bin/env python3
"""Build the static site from data/site-data.json and data/site-config.json.

Standard library only. Writes:
  index.html, topics/<id>/index.html, sitemap.xml, llms.txt,
  feed.xml (newest resources), feed-daily.xml, feed-weekly.xml (digests)

Usage:
  python3 scripts/build.py                  validate, then build
  python3 scripts/build.py --validate       validate only (exit 1 on errors)
  python3 scripts/build.py --today YYYY-MM-DD   build as if run on that UTC date
  python3 scripts/build.py --indexnow       after a build, ping IndexNow with the site URLs

Digest feeds only contain COMPLETED days and ISO weeks (strictly before today, UTC), so an entry
is never edited after an email service has picked it up. Because of that the build depends on the
date; the workflow in .github/workflows/build.yml rebuilds daily.
"""
import argparse
import collections
import datetime as dt
import html
import json
import re
import shutil
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as xesc

ROOT = Path(__file__).resolve().parent.parent
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
PARTIAL_DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
FULL_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NOTES_PATH = ROOT / "data" / "resource-notes.json"
REVIEW_PATH = ROOT / "research" / "review-retry.jsonl"
REACTIONS_PATH = ROOT / "data" / "reactions.json"
PRICES_PATH = ROOT / "data" / "prices.json"
QPL_PATH = ROOT / "data" / "dot-qpl.json"
GRADATION_JS = ROOT / "js" / "gradation.js"
PRICE_KINDS = {"unit value", "bid price", "list price", "index"}
PRICE_LEVELS = {"national", "state", "region", "district", "city"}
PRICE_PERIOD = re.compile(r"^(\d{4}|\d{4}-\d{2}|\d{4}-\d{2}-\d{2}|\d{4}-Q[1-4]|\d{4}-\d{2}/\d{4}-\d{2})$")
QPL_CATEGORIES = {
    "main", "cement", "fly-ash", "slag-scm", "scm", "aggregates",
    "admixtures", "curing", "ready-mix", "other", "none",
}
QPL_JURISDICTIONS = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO",
    "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA",
    "PR", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
    "FHWA",
}
# Original topic ids. Their takeaways describe Type IL practice and stay labeled that way.
TYPE_IL_TOPICS = frozenset({
    "standards", "dot", "carbon", "fresh", "strength", "durability", "scm",
    "pavement", "apps", "mix", "field", "supply", "intl", "news", "gaps",
    "guides", "microcracking", "mass",
})
TOPIC_AXES = (
    ("type-il", "Type IL collection",
     "Takeaways in this group stay limited to Type IL portland-limestone cement. They are not general rules for every binder or concrete."),
    ("binder", "Cement and binder families",
     "Foundational seeds for binder chemistry. Not a complete catalogue of cements."),
    ("scm", "SCMs and additions",
     "A topic with no sources is a documented coverage gap, not a claim that no literature exists."),
    ("concrete", "Concrete families and applications",
     "Seeded families. Practice for one family does not transfer to the others."),
    ("cross", "Cross-cutting engineering topics",
     "Partial coverage. Catalogue scopes, previews, and project claims are labeled in the source notes."),
)
SCOPE_NOTE = (
    "Type IL collection. These points describe portland-limestone (Type IL) mixtures and exposures already indexed. "
    "They are not general rules for every cement or concrete."
)
SCOPE_NOTE_SHORT = "Type IL collection. These points are not general rules for every cement or concrete."
EVIDENCE_NOTE = (
    "Undated entries have no publication date in the source. A year in a file URL is not used as the date. "
    "Abstracts, previews, catalogue scopes, and manufacturer or project claims are not full-text standards or independent performance proof. "
    "Empty topics are documented gaps. This index is foundational coverage, not an exhaustive catalogue."
)
ISSUES_NOTE = (
    "Points that name Type IL, PLC, or a specific cement type describe that collection. "
    "They are not findings about every cement or concrete."
)


def axis_key(tid):
    if tid in TYPE_IL_TOPICS:
        return "type-il"
    if tid.startswith("binder-"):
        return "binder"
    if tid.startswith("scm-"):
        return "scm"
    if tid.startswith("concrete-"):
        return "concrete"
    if tid.startswith("cross-"):
        return "cross"
    return "other"


def e(value):
    return html.escape("" if value is None else str(value), quote=True)


# ----------------------------------------------------------------------------- load + validate
ADDED_CACHE = ROOT / "added-dates.json"


def recover_added_dates():
    """Days a resource was already indexed, keyed by resource id.

    Digest entries are grouped by that day. `feed.xml` keeps only the 100
    newest, so the full set is stored in added-dates.json once known. The feed
    fills any id the cache does not have yet (the first build after a data
    file that omits `added`).
    """
    found = {}
    if ADDED_CACHE.exists():
        try:
            raw = json.loads(ADDED_CACHE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            raw = None
        if isinstance(raw, dict):
            found.update({k: v for k, v in raw.items() if isinstance(v, str) and FULL_DATE.match(v)})
    path = ROOT / "feed.xml"
    if path.exists():
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            root = None
        if root is not None:
            ns = {"a": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("a:entry", ns):
                eid = entry.findtext("a:id", default="", namespaces=ns)
                updated = entry.findtext("a:updated", default="", namespaces=ns)
                match = re.search(r"#r-(R\d+)$", eid or "")
                day = (updated or "")[:10]
                if match and FULL_DATE.match(day) and match.group(1) not in found:
                    found[match.group(1)] = day
    return found


def save_added_dates(resources):
    data = {r["id"]: r["added"] for r in resources if FULL_DATE.match(str(r.get("added") or ""))}
    ADDED_CACHE.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def prepare(d):
    """Fill gaps that would stop the page rendering. Does not rewrite the JSON file.

    `added` drives the digest feeds. "-" and "" are not publication dates, so they
    render as undated. A lowercase type label would split the type filter.

    Topic membership is the union of `resource.topics` and `topic.resourceIds`.
    Preserved records can sit on a newer topic only through `resourceIds`. The join
    is in memory, so those resource objects are not rewritten in the JSON file, and
    both the topic page and the topic filter still find them.
    """
    prior = recover_added_dates()
    by_id = {r.get("id"): r for r in d["resources"]}
    n_date = n_type = n_added = n_tags = 0
    for r in d["resources"]:
        if r.get("date") in ("-", ""):
            r["date"] = None
            n_date += 1
        typ = r.get("type")
        if isinstance(typ, str) and typ[:1].islower():
            r["type"] = typ[:1].upper() + typ[1:]
            n_type += 1
        if not r.get("added"):
            r["added"] = prior.get(r.get("id")) or d.get("lastUpdated")
            n_added += 1
    topics = {t.get("id"): t for t in d["topics"]}
    for t in d["topics"]:
        for rid in list(t.get("resourceIds") or []):
            r = by_id.get(rid)
            if r is not None and t.get("id") not in (r.get("topics") or []):
                r.setdefault("topics", []).append(t["id"])
                n_tags += 1
    for r in d["resources"]:
        for tid in list(r.get("topics") or []):
            t = topics.get(tid)
            if t is not None and r.get("id") not in (t.get("resourceIds") or []):
                t.setdefault("resourceIds", []).append(r["id"])
                n_tags += 1
    if n_date or n_type or n_added or n_tags:
        print(f"render normalize: {n_date} placeholder dates, {n_type} type labels, "
              f"{n_added} missing added dates, {n_tags} topic links")
    return d


def load():
    data = json.loads((ROOT / "data/site-data.json").read_text(encoding="utf-8"))
    cfg = json.loads((ROOT / "data/site-config.json").read_text(encoding="utf-8"))
    prepare(data)
    return data, cfg


def load_notes():
    """Optional per-resource evidence notes. Missing file means there are none."""
    if not NOTES_PATH.exists():
        return {}
    raw = json.loads(NOTES_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return None
    return raw


def validate(d, cfg, notes=None):
    errs = []
    need = ["title", "summary", "summaryText", "lastUpdated", "whatsNew", "topics",
            "keyIssues", "resources", "gaps", "changeLog"]
    for k in need:
        if k not in d:
            errs.append(f"missing top-level field: {k}")
    if errs:
        return errs
    if not FULL_DATE.match(d["lastUpdated"]):
        errs.append(f"lastUpdated is not YYYY-MM-DD: {d['lastUpdated']!r}")
    topics = {}
    for t in d["topics"]:
        if not SLUG.match(t.get("id", "")):
            errs.append(f"topic id is not a lowercase slug: {t.get('id')!r}")
        if t["id"] in topics:
            errs.append(f"duplicate topic id: {t['id']}")
        topics[t["id"]] = t
        if not t.get("name"):
            errs.append(f"topic {t['id']}: empty name")
        ids = t.get("resourceIds")
        if not isinstance(ids, list):
            errs.append(f"topic {t['id']}: resourceIds must be a list")
        elif len(set(ids)) != len(ids):
            errs.append(f"topic {t['id']}: duplicate resourceIds")
        elif not ids and not t.get("takeaways"):
            errs.append(f"topic {t['id']}: an empty topic needs a takeaway stating the coverage gap")
    res = {}
    seen_url, seen_title, types = {}, {}, collections.defaultdict(set)
    for r in d["resources"]:
        rid = r.get("id", "?")
        if rid in res:
            errs.append(f"duplicate resource id: {rid}")
        res[rid] = r
        for k in ("id", "title", "publisher", "type", "url", "topics", "added"):
            if r.get(k) in (None, "", []):
                errs.append(f"{rid}: missing {k}")
        if "date" not in r:
            errs.append(f"{rid}: missing date (use null for undated)")
        elif r["date"] is not None and not PARTIAL_DATE.match(str(r["date"])):
            errs.append(f"{rid}: date must be YYYY, YYYY-MM, YYYY-MM-DD or null, got {r['date']!r}")
        if r.get("added") and (not FULL_DATE.match(r["added"]) or r["added"] > d["lastUpdated"]):
            errs.append(f"{rid}: 'added' must be YYYY-MM-DD and not after lastUpdated, got {r.get('added')!r}")
        if not re.match(r"^https?://[^\s]+$", r.get("url", "")):
            errs.append(f"{rid}: url must be absolute http(s)")
        seen_url.setdefault(r.get("url", "").rstrip("/").lower(), []).append(rid)
        seen_title.setdefault(re.sub(r"\W+", " ", r.get("title", "").lower()).strip(), []).append(rid)
        if r.get("type"):
            types[r["type"].lower()].add(r["type"])
            if r["type"][0] != r["type"][0].upper():
                errs.append(f"{rid}: type should start with a capital letter: {r['type']!r}")
        for tid in r.get("topics", []):
            if tid not in topics:
                errs.append(f"{rid}: unknown topic {tid!r}")
            elif rid not in topics[tid]["resourceIds"]:
                errs.append(f"{rid}: tagged {tid!r} but missing from that topic's resourceIds")
    for t in d["topics"]:
        for rid in t.get("resourceIds", []):
            if rid not in res:
                errs.append(f"topic {t['id']}: unknown resource {rid}")
            elif t["id"] not in res[rid]["topics"]:
                errs.append(f"topic {t['id']} lists {rid}, but {rid} is not tagged {t['id']!r}")
    for k, v in seen_url.items():
        if len(v) > 1:
            errs.append(f"duplicate url in {v}")
    for k, v in seen_title.items():
        if len(v) > 1:
            errs.append(f"duplicate title in {v}")
    for k, v in types.items():
        if len(v) > 1:
            errs.append(f"type labels differ only by case: {sorted(v)}")
    last = None
    for c in d["changeLog"]:
        if not FULL_DATE.match(c.get("date", "")) or not c.get("entry"):
            errs.append(f"bad changeLog entry: {c!r}")
        elif last and c["date"] < last:
            errs.append("changeLog is not in date order")
        last = c.get("date", last)
    if d["changeLog"] and d["changeLog"][-1]["date"] != d["lastUpdated"]:
        errs.append("lastUpdated differs from the last changeLog date")
    for w in d["whatsNew"]:
        if not (w.get("title") and w.get("date")):
            errs.append(f"whatsNew item needs date and title: {w!r}")
    if not cfg["baseUrl"].endswith("/") or not cfg["baseUrl"].startswith("https://"):
        errs.append("config baseUrl must be an https URL ending in /")
    if notes is None:
        errs.append("data/resource-notes.json must be an object of resource id to note")
    else:
        for rid, note in notes.items():
            if rid not in res:
                errs.append(f"resource note for unknown id {rid}")
            elif not isinstance(note, str) or not note.strip():
                errs.append(f"resource note {rid} is empty")
    errs.extend(validate_prices())
    errs.extend(validate_qpl())
    return errs


def validate_prices():
    errs = []
    if not PRICES_PATH.exists():
        return ["data/prices.json is missing"]
    try:
        rows = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        return [f"data/prices.json does not parse: {ex}"]
    if not isinstance(rows, list) or not rows:
        return ["data/prices.json must be a non-empty list of observations"]
    seen = set()
    need = ("id", "material", "subcategory", "description", "value", "unit",
            "currencyOrBase", "kind", "period", "geography", "geographyLevel",
            "sourceTitle", "publisher", "url", "accessed", "accessLevel")
    for row in rows:
        rid = row.get("id") or "?"
        if rid in seen:
            errs.append(f"prices: duplicate id {rid}")
        seen.add(rid)
        if not re.fullmatch(r"P[1-9]\d*", str(rid)):
            errs.append(f"prices: id {rid!r} is not P1, P2, ...")
        for k in need:
            if row.get(k) in (None, ""):
                errs.append(f"{rid}: missing {k}")
        if not isinstance(row.get("value"), (int, float)) or isinstance(row.get("value"), bool):
            errs.append(f"{rid}: value must be a number")
        if row.get("kind") not in PRICE_KINDS:
            errs.append(f"{rid}: kind {row.get('kind')!r} is not a unit value, bid price, list price, or index")
        if row.get("geographyLevel") not in PRICE_LEVELS:
            errs.append(f"{rid}: geographyLevel {row.get('geographyLevel')!r} is not allowed")
        if row.get("period") and not PRICE_PERIOD.match(str(row["period"])):
            errs.append(f"{rid}: period {row.get('period')!r} is not a year, month, day, quarter, or range")
        if row.get("accessed") and not FULL_DATE.match(str(row["accessed"])):
            errs.append(f"{rid}: accessed must be YYYY-MM-DD")
        if not re.match(r"^https?://[^\s]+$", row.get("url") or ""):
            errs.append(f"{rid}: url must be absolute http(s)")
    return errs


def validate_qpl():
    errs = []
    if not QPL_PATH.exists():
        return ["data/dot-qpl.json is missing"]
    try:
        rows = json.loads(QPL_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        return [f"data/dot-qpl.json does not parse: {ex}"]
    if not isinstance(rows, list) or not rows:
        return ["data/dot-qpl.json must be a non-empty list"]
    seen = set()
    for row in rows:
        label = f"{row.get('state')} {row.get('listName')}"
        for k in ("state", "stateName", "agency", "listName", "category", "url", "lastChecked"):
            if row.get(k) in (None, ""):
                errs.append(f"dot-qpl: {label}: missing {k}")
        if row.get("state") not in QPL_JURISDICTIONS:
            errs.append(f"dot-qpl: unknown jurisdiction {row.get('state')!r}")
        if row.get("category") not in QPL_CATEGORIES:
            errs.append(f"dot-qpl: {label}: category {row.get('category')!r} is not allowed")
        if not re.match(r"^https?://[^\s]+$", row.get("url") or ""):
            errs.append(f"dot-qpl: {label}: url must be absolute http(s)")
        if row.get("lastChecked") and not FULL_DATE.match(str(row["lastChecked"])):
            errs.append(f"dot-qpl: {label}: lastChecked must be YYYY-MM-DD")
        status = row.get("httpStatus")
        if status is not None and not isinstance(status, int):
            errs.append(f"dot-qpl: {label}: httpStatus must be an integer or null")
        if not str(row.get("accessNote") or "").strip() and status not in (200, 206):
            errs.append(f"dot-qpl: {label}: a non-200 response needs an access note")
        key = (row.get("state"), row.get("url"), row.get("category"), row.get("listName"))
        if key in seen:
            errs.append(f"dot-qpl: duplicate list {label}")
        seen.add(key)
    have = {row.get("state") for row in rows}
    missing = sorted(QPL_JURISDICTIONS - have)
    if missing:
        errs.append(f"dot-qpl: missing jurisdictions {missing}")
    return errs


# ----------------------------------------------------------------------------- helpers
def long_date(v):
    if not FULL_DATE.match(v):
        return v
    y, m, dd = (int(x) for x in v.split("-"))
    return f"{MONTHS[m - 1]} {dd}, {y}"


def dkey(v):
    if not v or not PARTIAL_DATE.match(str(v)):
        return None
    p = str(v).split("-") + ["0", "0"]
    return int(p[0]) * 10000 + int(p[1]) * 100 + int(p[2])


def rid_num(r):
    return int(re.sub(r"\D", "", r["id"]) or 0)


def sorted_resources(resources):
    """Default order: date, newest first; undated last; ties by title."""
    return sorted(resources, key=lambda r: (dkey(r["date"]) is None, -(dkey(r["date"]) or 0), r["title"].lower()))


def time_el(v, long=False):
    if not v:
        return '<span class="muted">Undated</span>'
    attr = f' datetime="{e(v)}"' if PARTIAL_DATE.match(str(v)) else ""
    return f"<time{attr}>{e(long_date(v) if long else v)}</time>"


def ext_link(r):
    return (f'<a class="res-title" href="{e(r["url"])}" target="_blank" rel="noopener">{e(r["title"])}'
            f'<span class="sr-only"> (opens in a new tab)</span></a>')


def short(text, n=158):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


# ----------------------------------------------------------------------------- page shell
class Site:
    def __init__(self, d, cfg, today, notes=None):
        self.d, self.cfg, self.today = d, cfg, today
        self.notes = notes or {}
        self.base = cfg["baseUrl"]
        self.topics = {t["id"]: t for t in d["topics"]}
        self.res = {r["id"]: r for r in d["resources"]}
        self.name = d["title"]
        self.has_og = (ROOT / "assets/og.png").exists()
        self.first_date = d["changeLog"][0]["date"] if d["changeLog"] else d["lastUpdated"]

    def doc_title(self, specific=None):
        if not specific:
            return self.name
        full = f"{specific} | {self.name}"
        if len(full) <= 90:
            return full
        if len(specific) <= 90:
            return specific
        return short(specific, 89)

    def iter_groups(self):
        buckets = {key: [] for key, _, _ in TOPIC_AXES}
        other = []
        for t in self.d["topics"]:
            key = axis_key(t["id"])
            if key in buckets:
                buckets[key].append(t)
            else:
                other.append(t)
        out = [(key, label, note, buckets[key]) for key, label, note in TOPIC_AXES if buckets[key]]
        if other:
            out.append(("other", "Additional topics", "Topics outside the four axes.", other))
        return out

    def topic_desc(self, t, cnt):
        if t.get("takeaways"):
            return short(t["takeaways"][0])
        if cnt == 0:
            return (
                f"Coverage gap: no dedicated source is indexed yet for {t['name']}. "
                "This records a limit of the index, not a finding that the literature is empty."
            )
        return (
            f"{cnt} sources filed under {t['name']} in the {self.name}. "
            "Foundational coverage, not an exhaustive catalogue."
        )

    def scope_html(self, t, brief=False):
        if t["id"] not in TYPE_IL_TOPICS or not t.get("takeaways"):
            return ""
        return f'<p class="scope-note">{e(SCOPE_NOTE_SHORT if brief else SCOPE_NOTE)}</p>'

    def caveat(self, r):
        note = self.notes.get(r["id"])
        if not note:
            return ""
        return f'<details class="caveat"><summary>Source note</summary><p>{e(note)}</p></details>'

    def topic_options(self):
        parts = []
        for _, label, _, topics in self.iter_groups():
            opts = []
            for t in topics:
                gap = ' data-gap="1"' if not t.get("resourceIds") else ""
                opts.append(f'<option value="{e(t["id"])}"{gap}>{e(t["name"])}</option>')
            parts.append(f'<optgroup label="{e(label)}">{"".join(opts)}</optgroup>')
        return "".join(parts)

    def tlink(self, tid, prefix):
        return f'{prefix}topics/{tid}/'

    def chips(self, tids, prefix):
        out = "".join(f'<a class="chip" href="{e(self.tlink(t, prefix))}">{e(self.topics[t]["name"])}</a>' for t in tids)
        return f'<div class="chips">{out}</div>'

    def head(self, *, title, description, canonical, prefix, jsonld, og_type="website"):
        c = self.cfg
        v = c.get("verification", {})
        metas = []
        if v.get("google"):
            metas.append(f'<meta name="google-site-verification" content="{e(v["google"])}">')
        if v.get("bing"):
            metas.append(f'<meta name="msvalidate.01" content="{e(v["bing"])}">')
        img = ""
        if self.has_og:
            img = (f'<meta property="og:image" content="{e(self.base)}assets/og.png">'
                   '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                   f'<meta property="og:image:alt" content="{e(self.name)}">'
                   f'<meta name="twitter:image" content="{e(self.base)}assets/og.png">')
        ld = json.dumps(jsonld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        return f"""<!DOCTYPE html>
<html lang="{e(c.get('language', 'en'))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
{chr(10).join(metas)}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(self.name)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="{'summary_large_image' if self.has_og else 'summary'}">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
{img}
<link rel="alternate" type="application/atom+xml" title="Daily digest" href="{e(self.base)}feed-daily.xml">
<link rel="alternate" type="application/atom+xml" title="Weekly digest" href="{e(self.base)}feed-weekly.xml">
<link rel="alternate" type="application/atom+xml" title="Newest resources" href="{e(self.base)}feed.xml">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='3' fill='%235c564c'/%3E%3C/svg%3E">
<link rel="stylesheet" href="{prefix}css/styles.css">
<script type="application/ld+json">{ld}</script>
</head>
"""

    def site_nav(self, prefix):
        """Top bar on every page. Section targets live on the home page.

        `prefix` is the same relative prefix other header and footer links use
        ("" at the root, "../" one level down, "../../" on topic pages).
        The existing bar does not mark the current item, so these links do not either.
        """
        items = [
            ("#whats-new", "What's new"),
            ("#topics", "Topics"),
            ("#issues", "Key issues"),
            ("#resources", "Resources"),
            ("#gaps", "Research gaps"),
            ("#changelog", "Change log"),
            ("#subscribe", "Get updates"),
        ]
        if PRICES_PATH.exists():
            items.append(("prices/", "Prices"))
        if QPL_PATH.exists():
            items.append(("dot-qpl/", "DOT QPLs"))
        if REACTIONS_PATH.exists():
            items.extend((("reactions/", "Reactions"), ("calculator/", "Calculator")))
        if GRADATION_JS.exists():
            items.append(("gradation/", "Gradation"))
        links = "\n".join(f'<a href="{prefix}{href}">{label}</a>' for href, label in items)
        return (
            '<nav class="site-nav" id="section-nav" aria-label="Sections">\n'
            '<div class="wrap">\n'
            f"{links}\n"
            "</div>\n"
            "</nav>\n"
        )

    def footer(self, prefix):
        d = self.d
        review = f' · <a href="{prefix}review/">Leads to review</a>' if REVIEW_PATH.exists() else ""
        if PRICES_PATH.exists():
            review += f' · <a href="{prefix}prices/">Material prices</a>'
        if QPL_PATH.exists():
            review += f' · <a href="{prefix}dot-qpl/">DOT qualified products</a>'
        if REACTIONS_PATH.exists():
            review += f' · <a href="{prefix}reactions/">Reaction stoichiometry</a> · <a href="{prefix}calculator/">Batch calculator</a>'
        if GRADATION_JS.exists():
            review += f' · <a href="{prefix}gradation/">Gradation simulator</a>'
        return f"""<footer class="site-footer">
<div class="wrap">
<p>{e(d['title'])}. Last updated {time_el(d['lastUpdated'], True)}.</p>
<p><a href="{prefix}feed-daily.xml">Daily digest feed</a> · <a href="{prefix}feed-weekly.xml">Weekly digest feed</a> · <a href="{prefix}feed.xml">Newest resources feed</a> · <a href="{prefix}data/site-data.json">Data (JSON)</a> · <a href="{prefix}data/resource-notes.json">Source notes (JSON)</a>{review}</p>
<p><a href="#top">Back to top</a></p>
</div>
</footer>
"""

    # ------------------------------------------------------------------ subscribe
    def subscribe(self, prefix):
        n = self.cfg.get("newsletter", {})
        form = ""
        if n.get("enabled") and n.get("formAction"):
            fld = e(n.get("frequencyField", "tag"))
            radios = "".join(
                f'<label class="radio"><input type="radio" name="{fld}" value="{e(f["value"])}"{" checked" if i == 0 else ""}> {e(f["label"])}</label>'
                for i, f in enumerate(n.get("frequencies", [])))
            hidden = "".join(f'<input type="hidden" name="{e(k)}" value="{e(v)}">' for k, v in n.get("hiddenFields", {}).items())
            form = f"""<form class="subscribe-form" method="post" action="{e(n['formAction'])}" target="{e(n.get('target', '_blank'))}">
<div class="field grow"><label for="sub-email">Email address</label><input id="sub-email" name="{e(n.get('emailField', 'email'))}" type="email" required autocomplete="email" inputmode="email"></div>
<fieldset class="field"><legend>How often?</legend>{radios}</fieldset>
{hidden}
<div class="field field-action"><button type="submit">Subscribe</button></div>
</form>
<p class="muted note">{e(n.get('note', ''))}</p>"""
        return f"""<section id="subscribe" tabindex="-1" aria-labelledby="subscribe-heading">
<div class="wrap">
<h2 id="subscribe-heading">Get updates</h2>
{('<p class="lede-small">Get new resources by email, as a daily or weekly digest.</p>' + form) if form else ''}
<p>{'Prefer a feed reader? ' if form else 'Follow new additions in a feed reader: '}<a href="{prefix}feed-daily.xml">daily digest</a>, <a href="{prefix}feed-weekly.xml">weekly digest</a>, or <a href="{prefix}feed.xml">every new resource</a> (Atom).</p>
</div>
</section>"""

    # ------------------------------------------------------------------ home
    def resource_row(self, r, prefix):
        topics = " ".join(r["topics"])
        names = " ".join(self.topics[t]["name"] for t in r["topics"])
        note = self.notes.get(r["id"], "")
        hay = "\n".join([r["id"], r["title"], r["publisher"], r["type"], str(r["date"] or ""), names, topics, note]).lower()
        dk = dkey(r["date"])
        return (f'<tr id="r-{e(r["id"])}" data-id="{e(r["id"])}" data-title="{e(r["title"].lower())}" '
                f'data-date="{"" if dk is None else dk}" data-type="{e(r["type"])}" data-topics="{e(topics)}" data-hay="{e(hay)}">'
                f'<td class="title-col">{ext_link(r)}{self.caveat(r)}</td>'
                f'<td class="id-col">{e(r["id"])}</td><td>{e(r["publisher"])}</td>'
                f'<td><span class="chip">{e(r["type"])}</span></td>'
                f'<td class="num">{time_el(r["date"])}</td>'
                f'<td>{self.chips(r["topics"], prefix)}</td></tr>')

    def home(self):
        d, prefix = self.d, ""
        n_res, n_top = len(d["resources"]), len(d["topics"])
        title = self.doc_title()
        desc = d["summary"]
        about = {
            "@type": "Thing",
            "name": "Cement and concrete",
            "description": (
                "Binders, supplementary cementitious materials, concrete families, and engineering practice, "
                "including the preserved Type IL portland-limestone collection."
            ),
        }
        items = [{"@type": "ListItem", "position": i + 1, "name": r["title"], "url": r["url"]}
                 for i, r in enumerate(sorted_resources(d["resources"]))]
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "@id": self.base + "#website", "url": self.base, "name": self.name,
             "description": desc, "inLanguage": self.cfg.get("language", "en")},
            {"@type": "CollectionPage", "@id": self.base + "#page", "url": self.base, "name": self.name,
             "description": desc, "isPartOf": {"@id": self.base + "#website"}, "about": about,
             "datePublished": self.first_date, "dateModified": d["lastUpdated"],
             "inLanguage": self.cfg.get("language", "en"),
             "mainEntity": {"@type": "ItemList", "numberOfItems": n_res, "itemListElement": items}}]}
        head = self.head(title=title, description=desc, canonical=self.base, prefix=prefix, jsonld=ld)

        news = "".join(
            f'<article class="news-item"><p class="news-date">{e(w["date"])}</p><div><h3>{e(w["title"])}</h3>'
            f'{"<p>" + e(w["detail"]) + "</p>" if w.get("detail") else ""}</div></article>' for w in d["whatsNew"])
        toc_parts = []
        card_parts = []
        for key, label, note, topics in self.iter_groups():
            items = "".join(f'<li><a href="#topic-{e(t["id"])}">{e(t["name"])}</a></li>' for t in topics)
            note_html = f'<p class="axis-note">{e(note)}</p>' if note else ""
            toc_parts.append(
                f'<div class="axis"><h3 class="axis-label">{e(label)}</h3>{note_html}<ol>{items}</ol></div>')
            cards = []
            for t in topics:
                tk = ""
                if t.get("takeaways"):
                    tk = self.scope_html(t, brief=True) + '<ul class="takeaways">' + "".join(f"<li>{e(x)}</li>" for x in t["takeaways"]) + "</ul>"
                cnt = len(t.get("resourceIds") or [])
                coll = ' data-collection="type-il"' if t["id"] in TYPE_IL_TOPICS else ""
                if cnt == 0:
                    more = (f'<p class="more"><a href="{e(self.tlink(t["id"], prefix))}">'
                            f'Coverage gap — no dedicated source indexed yet</a></p>')
                else:
                    more = (f'<p class="more"><a href="{e(self.tlink(t["id"], prefix))}">'
                            f'All {cnt} resource{"s" if cnt != 1 else ""} on this topic</a></p>')
                cards.append(
                    f'<article class="topic" id="topic-{e(t["id"])}"{coll} tabindex="-1">'
                    f'<h4 class="topic-name"><a href="{e(self.tlink(t["id"], prefix))}">{e(t["name"])}</a></h4>{tk}'
                    f'{more}</article>')
            card_parts.append(
                f'<section class="axis" id="axis-{e(key)}" aria-labelledby="axis-{e(key)}-label">'
                f'<h3 class="axis-label" id="axis-{e(key)}-label">{e(label)}</h3>{note_html}{"".join(cards)}</section>')
        toc = "".join(toc_parts)
        issues = "".join(f"<li>{e(x)}</li>" for x in d["keyIssues"])
        gaps = "".join(f"<li>{e(x)}</li>" for x in d["gaps"])
        log = "".join(f'<li>{time_el(c["date"], True)}<span>{e(c["entry"])}</span></li>' for c in d["changeLog"])
        topic_opts = self.topic_options()
        type_opts = "".join(f'<option value="{e(x)}">{e(x)}</option>' for x in sorted({r["type"] for r in d["resources"]}, key=str.lower))
        rows = "".join(self.resource_row(r, prefix) for r in sorted_resources(d["resources"]))

        return head + f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead" id="top">
<div class="wrap">
<h1 id="page-title">{e(d['title'])}</h1>
<p id="summary" class="lede">{e(d['summary'])}</p>
<p id="summary-text" class="overview">{e(d['summaryText'])}</p>
<p id="meta" class="meta-line">Last updated {time_el(d['lastUpdated'], True)} · {n_top} topics · {n_res} resources · <a href="#subscribe">Get updates</a></p>
</div>
</header>
{self.site_nav(prefix)}<main id="main">
<div id="content">
<section id="whats-new" tabindex="-1" aria-labelledby="whats-new-heading"><div class="wrap"><h2 id="whats-new-heading">What's new</h2><div id="whats-new-list">{news}</div></div></section>
<section id="topics" tabindex="-1" aria-labelledby="topics-heading"><div class="wrap"><h2 id="topics-heading">Topics</h2>
<nav id="topic-toc" class="toc" aria-label="Topics">{toc}</nav>
<div id="topic-list">{''.join(card_parts)}</div></div></section>
<section id="issues" tabindex="-1" aria-labelledby="issues-heading"><div class="wrap"><h2 id="issues-heading">Key issues</h2><p class="scope-note">{e(ISSUES_NOTE)}</p><ul id="issue-list" class="plain-list">{issues}</ul></div></section>
<section id="resources" tabindex="-1" aria-labelledby="resources-heading"><div class="wrap">
<h2 id="resources-heading">Resources</h2>
<p id="evidence-note" class="evidence-note">{e(EVIDENCE_NOTE)}</p>
<form id="resource-filters" role="search" aria-label="Filter resources" hidden>
<div class="field grow"><label for="q">Search</label><input id="q" name="q" type="search" placeholder="Search the Cement &amp; Concrete Index" autocomplete="off"></div>
<div class="field"><label for="topic-filter">Topic</label><select id="topic-filter" name="topic"><option value="">All topics</option>{topic_opts}</select></div>
<div class="field"><label for="type-filter">Type</label><select id="type-filter" name="type"><option value="">All types</option>{type_opts}</select></div>
<div class="field"><label for="sort">Sort</label><select id="sort" name="sort"><option value="date-desc">Date, newest</option><option value="date-asc">Date, oldest</option><option value="title-asc">Title, A–Z</option><option value="title-desc">Title, Z–A</option></select></div>
<div class="field field-action"><button type="button" id="clear" disabled>Clear filters</button></div>
</form>
<p id="resource-count" class="count" aria-live="polite">Showing {n_res} resources</p>
<p class="scroll-hint">Scroll sideways to see every column.</p>
<div class="table-scroll" tabindex="0" role="region" aria-label="Resource table, scroll horizontally for more columns">
<table id="resource-table">
<caption class="sr-only">Master list of resources. Sortable by date and title.</caption>
<thead><tr>
<th scope="col" class="title-head" id="th-title" aria-sort="none">Title</th>
<th scope="col">ID</th><th scope="col">Publisher</th><th scope="col">Type</th>
<th scope="col" id="th-date" aria-sort="descending">Date</th>
<th scope="col">Topics</th>
</tr></thead>
<tbody id="resource-body">{rows}<tr id="empty-row" hidden><td class="empty" colspan="6">No resources match these filters.</td></tr></tbody>
</table>
</div>
</div></section>
<section id="gaps" tabindex="-1" aria-labelledby="gaps-heading"><div class="wrap"><h2 id="gaps-heading">Research gaps</h2><ul id="gap-list" class="plain-list">{gaps}</ul></div></section>
<section id="changelog" tabindex="-1" aria-labelledby="changelog-heading"><div class="wrap"><h2 id="changelog-heading">Change log</h2><ol id="change-log" class="log">{log}</ol></div></section>
{self.subscribe(prefix)}
</div>
</main>
{self.footer(prefix)}<script src="js/app.js" defer></script>
</body>
</html>
"""

    # ------------------------------------------------------------------ topic pages
    def topic_page(self, t):
        d, prefix = self.d, "../../"
        url = f"{self.base}topics/{t['id']}/"
        res = [self.res[i] for i in t.get("resourceIds") or []]
        cnt = len(res)
        desc = self.topic_desc(t, cnt)
        title = self.doc_title(t["name"])
        related = []
        for o in d["topics"]:
            if o["id"] != t["id"]:
                shared = len(set(o["resourceIds"]) & set(t["resourceIds"]))
                if shared:
                    related.append((shared, o))
        related = [o for _, o in sorted(related, key=lambda x: (-x[0], x[1]["name"]))[:6]]
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": self.name, "item": self.base},
                {"@type": "ListItem", "position": 2, "name": t["name"], "item": url}]},
            {"@type": "CollectionPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
             "isPartOf": {"@id": self.base + "#website"}, "dateModified": d["lastUpdated"],
             "inLanguage": self.cfg.get("language", "en"),
             "mainEntity": {"@type": "ItemList", "numberOfItems": cnt, "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "name": r["title"], "url": r["url"]} for i, r in enumerate(res)]}}]}
        head = self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld)
        tk = ""
        if t.get("takeaways"):
            tk = self.scope_html(t) + '<ul class="takeaways">' + "".join(f"<li>{e(x)}</li>" for x in t["takeaways"]) + "</ul>"
        if cnt == 0:
            items = ('<li class="gap-callout">Coverage gap. No dedicated source is indexed for this topic yet. '
                     'This is a limit of the index, not a finding that no literature exists.</li>')
        else:
            items = "".join(
                f'<li id="r-{e(r["id"])}">{ext_link(r)}{self.caveat(r)}<p class="meta"><span>{e(r["id"])}</span><span>{e(r["publisher"])}</span>'
                f'<span class="chip">{e(r["type"])}</span>{time_el(r["date"])}</p>{self.chips(r["topics"], prefix)}</li>'
                for r in sorted_resources(res))
        rel = ""
        if related:
            rel = ('<h2 class="h3like">Related topics</h2><div class="chips">' + "".join(
                f'<a class="chip" href="{e(self.tlink(o["id"], "../../"))}">{e(o["name"])}</a>' for o in related) + "</div>")
        return head + f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <span>{e(t['name'])}</span></nav>
<h1>{e(t['name'])}</h1>
<p class="meta-line">{'Coverage gap · no dedicated source indexed yet' if cnt == 0 else str(cnt) + (' resource' if cnt == 1 else ' resources')} · Last updated {time_el(d['lastUpdated'], True)}</p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content">
<section aria-labelledby="takeaways-heading"><div class="wrap">
{('<h2 id="takeaways-heading">Key points</h2>' + tk) if tk else '<h2 id="takeaways-heading" class="sr-only">Key points</h2>'}
<h2 class="h3like">Resources</h2>
<ul class="linked-resources">{items}</ul>
{rel}
<p class="more"><a href="{prefix}#resources">Search and filter all {len(d['resources'])} resources</a> · <a href="{prefix}#subscribe">Get updates by email or feed</a></p>
</div></section>
</div></main>
{self.footer(prefix)}</body>
</html>
"""

    # ------------------------------------------------------------------ leads to review
    def review_page(self, items):
        """Qualified-but-unavailable leads (research/review-retry.jsonl). Unverified, not index resources."""
        prefix, url = "../", f"{self.base}review/"
        title = self.doc_title("Leads to review")
        desc = (f"{len(items)} qualified leads that look real and on-topic but could not be inspected yet. "
                "They are unverified and are not counted as index resources.")
        ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title, "description": desc,
              "isPartOf": {"@id": self.base + "#website"}}
        groups = collections.OrderedDict()
        for it in sorted(items, key=lambda x: (x.get("reviewTopicName") or "~", (x.get("title") or "").lower())):
            groups.setdefault(it.get("reviewTopicName") or "Unassigned", []).append(it)
        body = []
        for name, rows in groups.items():
            lis = []
            for it in rows:
                link = it.get("bestUrl") or it.get("url") or ""
                t = e(it.get("title") or "")
                head = f'<a href="{e(link)}" rel="noopener">{t}</a>' if link.startswith("http") else t
                by = ", ".join(x for x in [", ".join((it.get("authors") or [])[:3]), it.get("venue") or "", str(it.get("year") or "")] if x)
                state = "Ready to promote" if it.get("retryOutcome") == "promotable" else "Waiting for retry"
                lis.append(f'<li><p>{head}</p><p class="meta"><span>{e(by)}</span><span class="chip">{e(state)}</span>'
                           f'<span>Last tried {e(it.get("lastTried") or "")}</span><span>{e(str(it.get("attempts") or 0))} attempts</span></p>'
                           f'<p class="meta">{e(it.get("retryReason") or "")}</p></li>')
            body.append(f'<h2 class="h3like">{e(name)}</h2><ul class="linked-resources">{"".join(lis)}</ul>')
        return self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld) + f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <span>Leads to review</span></nav>
<h1>Leads to review</h1>
<p class="meta-line">{len(items)} leads · unverified, not index resources · Last updated {time_el(self.d['lastUpdated'], True)}</p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content"><section><div class="wrap">
<p class="evidence-note">Each lead looks real and on-topic, but its page or record could not be opened yet. The daily run retries each one and promotes it once it can be inspected.</p>
{"".join(body)}
</div></section></div></main>
{self.footer(prefix)}</body>
</html>
"""

    # ------------------------------------------------------------------ reaction table and batch calculator
    def rx_src_links(self, ids, srcs, prefix):
        out = []
        for sid in ids:
            s = srcs.get(sid, {})
            if sid in self.res:
                out.append(f'<a href="{prefix}#r-{e(sid)}">{e(sid)}</a>')
            elif s.get("url"):
                out.append(f'<a href="{e(s["url"])}" rel="noopener" title="Candidate source, not an index resource">{e(sid)}</a>')
            else:
                out.append(e(sid))
        return ", ".join(out)

    @staticmethod
    def rx_val(v, digits=4):
        """A {value, basis} record as text; null stays 'unknown'."""
        if not v or v.get("value") is None:
            return '<span class="rx-unk">unknown</span>'
        x = v["value"]
        txt = f"{x:.{digits}g}" if isinstance(x, float) else str(x)
        tag = {"sourced": "S", "derived": "D"}.get(v.get("basis"), "?")
        return f'{e(txt)} <abbr class="rx-b" title="{e(v.get("basis") or "")}">{tag}</abbr>'

    def reactions_page(self, rx):
        prefix, url = "../", f"{self.base}reactions/"
        title = self.doc_title("Cement reaction stoichiometry table")
        n, c = len(rx["reactions"]), rx["counts"]
        desc = (f"{n} idealised cement, SCM and binder reactions with balanced equations, water and CH per gram, heats, "
                "molar volumes and chemical shrinkage. Every number is sourced or derived; gaps stay unknown.")
        ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title, "description": desc,
              "isPartOf": {"@id": self.base + "#website"}}
        srcs = rx["sources"]
        rows, details, fams = [], [], collections.OrderedDict()
        for r in rx["reactions"]:
            fams.setdefault(r["family"], []).append(r)
        for fam, rs in fams.items():
            rows.append(f'<tr class="rx-fam"><th colspan="7" scope="colgroup">{e(fam)}</th></tr>')
            for r in rs:
                heats = "<br>".join(f'{self.rx_val(h, 4)} <span class="meta">({self.rx_src_links(h.get("sources") or [], srcs, prefix)})</span>'
                                    for h in (r.get("heat") or [])) or '<span class="rx-unk">unknown</span>'
                rows.append(f'<tr id="{e(r["id"])}"><th scope="row"><a href="#{e(r["id"])}-d">{e(r["id"])}</a></th><td>{e(r["name"])}<br><code>{e(r["equationCement"])}</code></td>'
                            f'<td class="num">{self.rx_val(r.get("waterConsumedPerGram"))}</td><td class="num">{self.rx_val(r.get("chPerGram"))}</td>'
                            f'<td class="num">{heats}</td><td class="num">{self.rx_val(r.get("chemicalShrinkage"))}</td>'
                            f'<td>{self.rx_src_links(r.get("sources") or [], srcs, prefix)}</td></tr>')
                sp = "".join(f'<tr><td>{e(s["side"])}</td><td class="num">{e(str(s["coef"]))}</td><td>{e(s["label"])}</td>'
                             f'<td class="num">{self.rx_val(s.get("molarMass"), 5)}</td><td class="num">{self.rx_val(s.get("massPerGramKey"))}</td>'
                             f'<td class="num">{self.rx_val(s.get("molarVolume"))}</td><td class="num">{self.rx_val(s.get("density"))}</td></tr>'
                             for s in r.get("species") or [])
                alts = "".join(f'<li><code>{e(a["formula"])}</code>: Ca/Si {e(str(a.get("CaSi")) if a.get("CaSi") is not None else "unknown")}, '
                               f'H/Si {e(str(a.get("HSi")) if a.get("HSi") is not None else "unknown")}. {e(a.get("note") or "")} '
                               f'({self.rx_src_links(a.get("sources") or [], srcs, prefix)})</li>' for a in r.get("cshAlternatives") or [])
                notes = [x.get("note") for x in [r.get("waterConsumedPerGram"), r.get("chPerGram"), r.get("chemicalShrinkage")] + (r.get("heat") or []) if x and x.get("note")]
                if r.get("heatNote"):
                    notes.append(r["heatNote"])
                details.append(f'<details id="{e(r["id"])}-d"><summary><strong>{e(r["id"])}</strong> {e(r["name"])}</summary>'
                               f'<p><code>{e(r["equationChemical"])}</code><br><code>{e(r["equationCement"])}</code> '
                               f'<span class="meta">(scheme: {e(r.get("schemeBasis") or "")}; per gram of {e(r.get("keyPhaseLabel") or "")})</span></p>'
                               + (f'<p>C-S-H: {e(r["cshStoichiometry"])}</p>' if r.get("cshStoichiometry") else "")
                               + (f'<ul>{alts}</ul>' if alts else "")
                               + f'<div class="table-scroll"><table><thead><tr><th>Side</th><th>Coef.</th><th>Species</th><th>M (g/mol)</th><th>g per g key phase</th><th>V (cm³/mol)</th><th>ρ (g/cm³)</th></tr></thead><tbody>{sp}</tbody></table></div>'
                               + "".join(f'<p class="meta">{e(x)}</p>' for x in notes)
                               + f'<p class="meta">Conditions: {e(r.get("conditions") or "")}</p></details>')
        slist = "".join(f'<li id="src-{e(k)}"><strong>{e(k)}</strong>{" (index resource)" if k in self.res else " (candidate source, not an index resource)"}: '
                        f'{e(v.get("authors") or "")}{", " if v.get("authors") else ""}{e(str(v.get("year") or ""))}. '
                        + (f'<a href="{e(v["url"])}" rel="noopener">{e(v.get("title") or v["url"])}</a>' if v.get("url") else e(v.get("title") or ""))
                        + f'. <span class="meta">Used for: {e(v.get("used_for") or "")}</span></li>' for k, v in srcs.items())
        return self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld) + f"""<body>
<style>.rx-b{{font-size:.75em;opacity:.7;text-decoration:none}}.rx-unk{{opacity:.6;font-style:italic}}.rx-fam th{{text-align:left;padding-top:1em}}details{{margin:.5em 0}}code{{white-space:normal}}</style>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <span>Reaction stoichiometry</span></nav>
<h1>Cement reaction stoichiometry</h1>
<p class="meta-line">{n} reactions · {c["sourcedValues"]} sourced, {c["derivedValues"]} derived, {c["unknownValues"]} unknown values · <a href="{prefix}calculator/">Batch calculator</a> · <a href="{prefix}data/reactions.json">Data (JSON)</a></p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content"><section><div class="wrap">
<p class="notice"><strong>Not a substitute for testing or thermodynamic modelling.</strong> {e(rx["disclaimer"])}</p>
<p class="evidence-note">S = sourced (the value appears in the cited source, which was opened and read). D = derived (calculated here from sourced values and CIAAW atomic weights). Unknown means no inspected source gave the value; nothing is filled in by assumption. Per-gram values are per gram of the key reactant. Water is positive when consumed. CH is positive when produced and negative when consumed. Chemical shrinkage is positive for a volume loss. Coverage is a working set of common reactions, not an exhaustive list.</p>
<div class="table-scroll"><table>
<thead><tr><th scope="col">ID</th><th scope="col">Reaction (cement notation)</th><th scope="col">Water (g/g)</th><th scope="col">CH (g/g)</th><th scope="col">Heat (J/g)</th><th scope="col">Chem. shrinkage (cm³/g)</th><th scope="col">Sources</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>
<h2>Reaction details</h2>
{"".join(details)}
<h2>Sources</h2>
<p class="evidence-note">R numbers link to resources in this index. Candidate sources were used for values but have not been added to the index; they are listed in <code>research/reactions-candidates.jsonl</code>.</p>
<ul>{slist}</ul>
</div></section></div></main>
{self.footer(prefix)}</body>
</html>
"""

    def calculator_page(self, rx):
        prefix, url = "../", f"{self.base}calculator/"
        title = self.doc_title("Cement batch reaction calculator")
        desc = ("Client-side estimate of cement phases, bound water, CH balance, AFt/AFm, C-S-H, heat, chemical shrinkage and "
                "Powers porosity for a batch with SCMs. Not a substitute for testing.")
        ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title, "description": desc,
              "isPartOf": {"@id": self.base + "#website"}}
        srcs = rx["sources"]
        L = lambda *ids: self.rx_src_links(list(ids), srcs, prefix)

        def fld(i, label, val="", step="any", ph=""):
            return (f'<label for="{i}">{e(label)}<input id="{i}" name="{i}" type="number" step="{step}" inputmode="decimal"'
                    f'{f" value={chr(34)}{e(val)}{chr(34)}" if val != "" else ""}{f" placeholder={chr(34)}{e(ph)}{chr(34)}" if ph else ""}></label>')

        def scm(t, label, extra=""):
            comp = "".join(f'<label>{o} %<input name="{o}" type="number" step="any" inputmode="decimal"></label>' for o in ["SiO2", "Al2O3", "Fe2O3", "CaO", "MgO", "SO3"])
            al = ('<label>Alumina product<select name="alProduct"><option value="stratlingite">Strätlingite (RX18)</option>'
                  '<option value="C4AH13">C4AH13 (RX20)</option></select></label>') if t != "slag" else ""
            body = (f'<label>Mass kg<input name="mass" type="number" step="any" min="0" inputmode="decimal"></label>'
                    f'<label>Degree of reaction (0–1)<input name="degree" type="number" step="any" min="0" max="1" inputmode="decimal"></label>'
                    f'<label>Density g/cm³<input name="rho" type="number" step="any" inputmode="decimal"></label>'
                    f'<label>Heat J/g reacted<input name="heat" type="number" step="any" inputmode="decimal"></label>')
            if t != "limestone":
                body += comp + al + extra
            return f'<fieldset class="scm" data-scm="{t}"><legend>{e(label)}</legend><div class="grid">{body}</div><p class="meta scm-src"></p></fieldset>'

        slag_extra = ('<label>Product Ca/Si<input name="slagCaSi" type="number" step="any"></label>'
                      '<label>Product H/Si<input name="slagHSi" type="number" step="any"></label>'
                      '<label>Product density g/cm³<input name="slagRhoProduct" type="number" step="any"></label>')
        return self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld) + f"""<body>
<style>#calc-form fieldset{{border:1px solid currentColor;border-radius:4px;margin:1em 0;padding:.5em 1em}}#calc-form .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(11rem,1fr));gap:.4em 1em}}#calc-form label{{display:flex;flex-direction:column;font-size:.9em}}#calc-form input,#calc-form select{{font:inherit;padding:.2em}}#calc-form label.inline{{display:inline-flex;flex-direction:row;align-items:center;gap:.4em;margin-right:1.5em}}#calc-form input[type=radio],#calc-form input[type=checkbox]{{width:auto;height:auto;margin:0}}#calc-form .grid>div>label{{margin:0}}.calc-warn{{border:2px solid currentColor;padding:.75em 1em}}</style>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <a href="{prefix}reactions/">Reaction stoichiometry</a> <span aria-hidden="true">›</span> <span>Batch calculator</span></nav>
<h1>Cement batch reaction calculator</h1>
<p class="meta-line">Runs in your browser; nothing is sent anywhere · <a href="{prefix}reactions/">Reaction table</a></p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content"><section><div class="wrap">
<div class="notice calc-warn" role="note"><p><strong>Estimate only. Not a substitute for testing, for calorimetry or thermogravimetry, or for thermodynamic modelling (GEMS with Cemdata18).</strong> It uses idealised end-state reactions, a Bogue calculation that is known to misstate real phase contents, and a fixed reaction order. Use it for orientation and for comparing mixes, not for specification, compliance or structural decisions.</p></div>
<noscript><p class="notice">This calculator needs JavaScript. The formulas below can be applied by hand.</p></noscript>
<form id="calc-form" novalidate>
<fieldset><legend>Cement composition</legend>
<p><label class="inline"><input type="radio" name="cmode" value="oxides" checked> Oxide analysis (modified Bogue, ASTM C150)</label> <label class="inline"><input type="radio" name="cmode" value="phases"> Phase composition</label></p>
<div id="oxideBox"><div class="grid">{fld("CaO", "CaO %", "63.07")}{fld("SiO2", "SiO2 %", "21.16")}{fld("Al2O3", "Al2O3 %", "5.87")}{fld("Fe2O3", "Fe2O3 %", "2.21")}{fld("SO3", "SO3 %", "3.29")}{fld("MgO", "MgO %", "1.56")}{fld("fCaO", "Free CaO %", "0")}{fld("CO2", "CO2 % (limestone)", "0")}{fld("Na2O", "Na2O %")}{fld("K2O", "K2O %")}{fld("periclase", "Periclase, % of cement", "", ph="0")}
<label for="sulfForm">Sulfate form<select id="sulfForm"><option value="gypsum">Gypsum</option><option value="hemihydrate">Hemihydrate</option><option value="anhydrite">Anhydrite</option></select></label>
<label class="inline"><input type="checkbox" id="subFL" checked> Subtract free CaO before Bogue</label></div>
<p class="meta">Example values: Huang &amp; Feldman cement ({L("R1882")}, Table I). Replace them with your mill certificate.</p></div>
<div id="phaseBox" hidden><div class="grid">{fld("pC3S", "C3S %")}{fld("pC2S", "C2S %")}{fld("pC3A", "C3A %")}{fld("pC4AF", "C4AF %")}{fld("pSulf", "Calcium sulfate %")}{fld("pLs", "Limestone %")}{fld("pFCaO", "Free CaO %")}{fld("pMgO", "Periclase %")}</div></div>
<div class="grid">{fld("lsReact", "Fraction of limestone that reacts (0–1)", "", ph="0")}{fld("cshCaSi", "C-S-H Ca/Si", "", ph="1.7")}{fld("cshHSi", "C-S-H H/Si", "", ph="4.0")}{fld("cshRho", "C-S-H density g/cm³", "", ph="2.11")}</div>
</fieldset>
<fieldset><legend>Supplementary materials</legend>
<p class="meta">Leave a mass empty for materials that are not in the batch. Empty composition, density and heat fields use the default shown as a placeholder; where there is no sourced default the field stays empty and the quantity is excluded, with a warning.</p>
{scm("silicaFume", "Silica fume")}{scm("flyAshF", "Fly ash, Class F")}{scm("flyAshC", "Fly ash, Class C")}{scm("slag", "Slag (GGBFS)", slag_extra)}{scm("metakaolin", "Metakaolin / calcined clay")}{scm("naturalPozzolan", "Natural pozzolan")}{scm("limestone", "Limestone filler (interground or added)")}
</fieldset>
<fieldset><legend>Batch and hydration</legend><div class="grid">{fld("cKg", "Cement kg", "350")}
<label for="wmode">Water given as<select id="wmode"><option value="wcm">w/cm ratio</option><option value="kg">Water kg</option></select></label>
<div id="wcmBox">{fld("wcm", "w/cm", "0.45")}</div><div id="wKgBox" hidden>{fld("wKg", "Water kg")}</div>
<label for="curing">Curing<select id="curing"><option value="sealed">Sealed</option><option value="saturated">Saturated</option></select></label></div>
<p><label class="inline"><input type="radio" name="hmode" value="alpha" checked> Degree of hydration</label> <label class="inline"><input type="radio" name="hmode" value="age"> From age (Avrami, room temperature)</label></p>
<div class="grid"><div id="alphaBox">{fld("alpha", "Degree of hydration α (0–1)", "0.7")}</div><div id="ageBox" hidden>{fld("age", "Age, days", "28")}</div></div>
</fieldset>
<p><button type="submit">Calculate</button></p>
</form>
<div id="results" aria-live="polite"></div>
<h2>How it calculates</h2>
<ol>
<li><strong>Phases.</strong> Modified Bogue per ASTM C150 as given in {L("R880")} (Eqs. 5–8): C3S = 4.071C − 7.600S − 6.718A − 1.430F − 2.852SO3 − 5.188CO2; C2S = 2.867S − 0.7544·C3S; C3A = 2.650A − 1.692F; C4AF = 3.043F. Free CaO is subtracted from CaO first when the box is ticked, as Lerch &amp; Bogue did ({L("R210")}). <em>Simplification:</em> the alternative form for A/F below 0.64 is not implemented; the calculator warns instead. Limestone is CO2 × 100.09/44.01.</li>
<li><strong>Degree of hydration.</strong> Either one α for every phase, or per-phase α = 1 − exp(−a(t − b)^c) with Tennis &amp; Jennings' constants ({L("R3883")}). <em>Simplification:</em> those constants are for one cement at room temperature.</li>
<li><strong>Reactions and order.</strong> Silicates: RX01–RX02 with C-S-H C1.7SH4 by default. Sulfate goes to C3A then C4AF as ettringite (RX03, RX07). Leftover aluminate converts ettringite to monosulfate (RX04, RX08). When the limestone that reacts is available, monocarbonate forms instead (RX15). Beyond that it forms hydrogarnet (RX05, RX09). Free lime and periclase follow RX12–RX13. SCMs then consume CH: silica to C1.1SH3.9 (RX17), alumina to strätlingite or C4AH13 (RX18, RX20), slag per the Bentz scheme (RX22). <em>Simplification:</em> the order is fixed and every reaction runs to the stated degree; real systems form mixed and partly crystalline phases.</li>
<li><strong>CH balance.</strong> CH from cement minus CH demanded by SCMs. If demand exceeds supply, the SCM reactions are scaled down and a warning is shown.</li>
<li><strong>Water.</strong> Bound water is the stoichiometric water in the saturated hydrates as written; free water is the batch water minus that. Powers' 0.23 g/g non-evaporable water is shown for comparison (NEW-BENTZ-2009).</li>
<li><strong>Heat.</strong> Q∞ = Σ (phase fraction × heat of complete hydration): C3S 120, β-C2S 62, C3A 207, C4AF 100 cal/g; 149 cal/g SO3 for sulfoaluminate; CaO 278.6 and MgO 203 cal/g ({L("R210")}); × 4.184 J/cal. SCM heats are per gram reacted: silica fume 780 J/g, slag 800 J/g (NEW-BENTZ-2005); others have no sourced default. Q(α) = Σ (fraction × heat × α of that phase).</li>
<li><strong>Chemical shrinkage.</strong> Σ V(reactants incl. water) − Σ V(products), with molar volumes from {L("R334")} and NEW-BENTZ-2005. Phases without a sourced volume are left out on both sides.</li>
<li><strong>Powers porosity.</strong> p = (w/c)/(w/c + 1/3.15); capillary water = p − 1.32(1−p)α; chemical shrinkage = 0.20(1−p)α; gel water = 0.60(1−p)α; gel solids = 1.52(1−p)α; unreacted cement = (1−p)(1−α). SCMs and limestone are treated as inert filler that scales these fractions by (1 − V_filler) (NEW-BENTZ-2009). <em>Simplification:</em> SCM reaction products are not included in the Powers volumes.</li>
</ol>
<h2>Checks against published values</h2>
<p class="evidence-note">The script <code>tests/calculator.test.js</code> (run with Node) checks the code against: the Bogue phases of the {L("R1882")} cement (within 0.05 %); the Bogue phases and computed heats of Lerch &amp; Bogue's clinkers 4, 5, 15 and 17 ({L("R210")}, within 1.5 % and 1 cal/g); and Powers results from NEW-BENTZ-2009 (zero porosity at w/c 0.356, 8.7 % capillary porosity at w/c 0.42 sealed, and zero-porosity w/cm for 5–25 % limestone). CH contents against {L("R1882")} are a plausibility check only.</p>
</div></section></div></main>
{self.footer(prefix)}<script src="{prefix}js/calculator.js" defer></script></body>
</html>
"""

    # ------------------------------------------------------------------ material prices and DOT qualified lists
    def prices_page(self, rows):
        prefix, url = "../", f"{self.base}prices/"
        title = self.doc_title("Material prices")
        n = len(rows)
        materials = sorted({r["material"] for r in rows})
        kinds = sorted({r["kind"] for r in rows})
        levels = sorted({r["geographyLevel"] for r in rows})
        years = sorted({str(r["period"])[:4] for r in rows})
        states = sorted({r.get("state") for r in rows if r.get("state")})

        def period_key(p):
            p = str(p)
            m = re.fullmatch(r"(\d{4})-Q([1-4])", p)
            if m:
                return f"{m.group(1)}-{int(m.group(2)) * 3:02d}-q"
            if re.fullmatch(r"\d{4}", p):
                return p + "-00"
            return p

        periods = sorted((str(r["period"]) for r in rows), key=period_key)
        desc = (f"{n} sourced US observations for cement, ready-mix concrete, aggregates, slag, and related products. "
                "USGS figures are mine-gate unit values, DOT bids include placement, and PPI figures are indexes.")
        ld = {"@context": "https://schema.org", "@type": "Dataset", "url": url, "name": title,
              "description": desc, "isPartOf": {"@id": self.base + "#website"},
              "creator": {"@type": "Organization", "name": self.name}}
        by_kind = collections.Counter(r["kind"] for r in rows)
        by_mat = collections.Counter(r["material"] for r in rows)
        summary = "".join(f"<li>{e(name)}: {count}</li>" for name, count in by_mat.most_common())
        kind_line = ", ".join(f"{count} {name}" for name, count in by_kind.most_common())

        def opts(values):
            return "".join(f'<option value="{e(v)}">{e(v)}</option>' for v in values)

        body = []
        for r in rows:
            year = str(r["period"])[:4]
            hay = " ".join([
                r["id"], r["material"], r["subcategory"], r["description"], r["geography"],
                r.get("state") or "", r["period"], r["kind"], r["publisher"], r["sourceTitle"], r["unit"],
            ]).lower()
            body.append(
                f'<tr id="p-{e(r["id"])}" data-material="{e(r["material"])}" data-kind="{e(r["kind"])}" '
                f'data-level="{e(r["geographyLevel"])}" data-year="{e(year)}" data-period="{e(r["period"])}" '
                f'data-value="{e(r["value"])}" data-hay="{e(hay)}">'
                f'<td>{e(r["material"])}<br><span class="meta">{e(r["subcategory"])}. {e(r["description"])}</span></td>'
                f'<td>{e(r["geography"])}</td>'
                f'<td class="num">{e(r["period"])}</td>'
                f'<td class="num">{e(r["value"])}</td>'
                f'<td>{e(r["unit"])}<br><span class="meta">{e(r["currencyOrBase"])}</span></td>'
                f'<td>{e(r["kind"])}</td>'
                f'<td><a href="{e(r["url"])}" rel="noopener">{e(r["sourceTitle"])}</a>'
                f'<br><span class="meta">{e(r["publisher"])}. Accessed {e(r["accessed"])}. {e(r["accessLevel"])}.'
                f'{(" " + e(r["note"])) if r.get("note") else ""}</span></td></tr>'
            )
        charts = self.price_charts(rows)
        chart_json = json.dumps(charts, ensure_ascii=False).replace("<", "\\u003c")
        return self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld) + f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <span>Material prices</span></nav>
<h1>US construction-material prices</h1>
<p class="meta-line" id="observation-count" data-count="{n}">{n:,} observations · {len(states)} states with a state-level figure · {periods[0]} to {periods[-1]} · <a href="{prefix}dot-qpl/">DOT qualified lists</a> · <a href="{prefix}data/prices.json">Data (JSON)</a></p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content"><section><div class="wrap">
<div class="notice" role="note"><p>These rows are copied from public sources that were opened. Coverage is not exhaustive. A missing state or material means this pass did not read a figure for it.</p>
<p>USGS unit values are mine-gate or mill-gate averages, not delivered prices. State DOT bid prices include placement and the rest of the bid item, not the material alone. Producer price indexes are index numbers on the base printed in the row, not dollars. ENR city quotes are single-source list or transaction prices. Slag rows marked as calculated are value divided by quantity from a USGS table that does not print a unit value.</p></div>
<h2>Coverage</h2>
<ul>{summary}</ul>
<p class="meta">{e(kind_line)}. Geographies: {", ".join(e(x) for x in levels)}.</p>
<h2>Trends</h2>
<p class="meta">Charts use one national or one-state series each. They need JavaScript. The table below does not.</p>
<div id="chart-host"></div>
<script type="application/json" id="price-charts">{chart_json}</script>
<h2>Observations</h2>
<div class="filters">
<label>Material <select id="f-material"><option value="">All</option>{opts(materials)}</select></label>
<label>Kind <select id="f-kind"><option value="">All</option>{opts(kinds)}</select></label>
<label>Geography <select id="f-level"><option value="">All</option>{opts(levels)}</select></label>
<label>Year <select id="f-year"><option value="">All</option>{opts(years)}</select></label>
<label>Search <input id="f-q" type="search" placeholder="State, city, source"></label>
<span id="price-visible" class="meta"></span>
</div>
<div class="table-scroll"><table id="price-table">
<thead><tr>
<th data-sort="material" scope="col">Material</th>
<th data-sort="geography" scope="col">Geography</th>
<th data-sort="period" scope="col">Period</th>
<th data-sort="value" scope="col">Value</th>
<th scope="col">Unit</th>
<th data-sort="kind" scope="col">Kind</th>
<th data-sort="source" scope="col">Source</th>
</tr></thead>
<tbody>
{"".join(body)}
</tbody></table></div>
<p class="meta">Method notes: <a href="{prefix}research/prices-sources.md">research/prices-sources.md</a>. Sources that looked real but could not be read: <a href="{prefix}research/prices-review.md">research/prices-review.md</a>.</p>
</div></section></div></main>
{self.footer(prefix)}<script src="{prefix}js/prices.js" defer></script></body>
</html>
"""

    @staticmethod
    def price_charts(rows):
        def pts(pred):
            found = [{"p": r["period"], "v": r["value"]} for r in rows if pred(r)]
            found.sort(key=lambda x: x["p"])
            return found
        specs = [
            ("Cement mill unit value, United States", "USD per metric ton",
             lambda r: r["material"] == "Cement" and r["geography"] == "US" and r["kind"] == "unit value" and r["description"].startswith("Average")),
            ("PPI, hydraulic cement (WPU1322)", "index, 1982=100",
             lambda r: r.get("seriesId") == "WPU1322"),
            ("PPI, ready-mix concrete (WPU1333)", "index, 1982=100",
             lambda r: r.get("seriesId") == "WPU1333"),
            ("Crushed stone unit value, United States", "USD per metric ton",
             lambda r: r["material"] == "Crushed stone" and r["geography"] == "US" and "Mineral Commodity Summaries" in r["sourceTitle"]),
            ("Construction sand and gravel unit value, United States", "USD per metric ton",
             lambda r: r["material"] == "Construction sand and gravel" and r["geography"] == "US" and "Mineral Commodity Summaries" in r["sourceTitle"]),
            ("FHWA National Highway Construction Cost Index", "index, 2003 Q1 = 1",
             lambda r: r.get("seriesId") == "NHCCI"),
            ("Iowa DOT PCC pavement, normalized to 9 inches", "USD per square yard",
             lambda r: r.get("seriesId") == "IADOT-PCC-SY"),
        ]
        return [{"title": title, "unit": unit, "points": pts(pred)} for title, unit, pred in specs]

    def qpl_page(self, rows):
        prefix, url = "../", f"{self.base}dot-qpl/"
        title = self.doc_title("DOT qualified products")
        n = len(rows)
        codes = sorted({r["state"] for r in rows})
        with_list = sorted({r["state"] for r in rows if r["category"] != "none"})
        without = [r for r in rows if r["category"] == "none"]
        desc = (f"Links to qualified, approved, or prequalified materials lists for {len(codes)} US highway agencies. "
                f"{len(with_list)} publish a public list. {len(without)} had no public materials list when checked.")
        ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title,
              "description": desc, "isPartOf": {"@id": self.base + "#website"}}
        cats = sorted({r["category"] for r in rows})
        opts = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in cats)
        groups = []
        by_state = collections.OrderedDict()
        for r in sorted(rows, key=lambda x: (x["stateName"], x["category"], x["listName"])):
            by_state.setdefault(r["state"], []).append(r)
        for code, items in by_state.items():
            name = items[0]["stateName"]
            trs = []
            for r in items:
                status = "not requested" if r.get("httpStatus") is None else str(r["httpStatus"])
                hay = " ".join([code, name, r["agency"], r["listName"], r["category"], r.get("accessNote") or ""]).lower()
                note = f' <span class="meta">{e(r["accessNote"])}</span>' if r.get("accessNote") else ""
                trs.append(
                    f'<tr data-cat="{e(r["category"])}" data-hay="{e(hay)}">'
                    f'<td>{e(r["category"])}</td>'
                    f'<td><a href="{e(r["url"])}" rel="noopener">{e(r["listName"])}</a>{note}</td>'
                    f'<td class="num">{e(status)}</td>'
                    f'<td class="num">{e(r["lastChecked"])}</td></tr>'
                )
            groups.append(
                f'<section id="st-{e(code)}" data-qpl-state="{e(code)}"><h2>{e(name)}</h2>'
                f'<p class="meta">{e(items[0]["agency"])}</p>'
                f'<div class="table-scroll"><table><thead><tr><th>Category</th><th>List</th><th>HTTP</th><th>Checked</th></tr></thead>'
                f'<tbody>{"".join(trs)}</tbody></table></div></section>'
            )
        none_line = "; ".join(f'{e(r["stateName"])} ({e(r["accessNote"])})' for r in without)
        return self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld) + f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <span>DOT qualified products</span></nav>
<h1>DOT qualified and approved materials lists</h1>
<p class="meta-line" id="qpl-count" data-count="{n}" data-jurisdictions="{len(codes)}">{n:,} lists · {len(codes)} jurisdictions · {len(with_list)} with a public list · <a href="{prefix}prices/">Material prices</a> · <a href="{prefix}data/dot-qpl.json">Data (JSON)</a></p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content"><section><div class="wrap">
<div class="notice" role="note"><p>Each link was found on or from a public agency page and then requested. A 403 means the address responded and refused this automated request. It does not mean the list is empty. Category files are included only where a page that was opened linked them, or where the file itself was opened. This is not a claim that every product list a DOT publishes was found.</p>
<p>No public construction-materials list was found for: {none_line}.</p></div>
<div class="filters">
<label>Material <select id="qpl-cat"><option value="">All</option>{opts}</select></label>
<label>Search <input id="qpl-q" type="search" placeholder="State or list"></label>
<span id="qpl-visible" class="meta"></span>
</div>
{"".join(groups)}
</div></section></div></main>
{self.footer(prefix)}<script src="{prefix}js/qpl.js" defer></script></body>
</html>
"""

    def gradation_page(self):
        prefix, url = "../", f"{self.base}gradation/"
        title = self.doc_title("Aggregate gradation simulator")
        desc = (
            "Client-side plant and blend gradation simulator for crushed stone, sand and gravel. "
            "Enter sieve results, run a theoretical crushing and screening circuit, and compare a blend "
            "to a published specification band. Defaults are generic examples, not producer data."
        )
        ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title,
              "description": desc, "isPartOf": {"@id": self.base + "#website"}}
        css = """
#grad-tabs{display:flex;gap:.15rem;flex-wrap:wrap;margin:1rem 0 0}
#grad-tabs button{border:1px solid var(--line);border-bottom:none;background:var(--chip);color:var(--ink);padding:.45rem .9rem;font:inherit;font-size:.95rem;border-radius:6px 6px 0 0;cursor:pointer;min-height:0;width:auto}
#grad-tabs button.on{background:var(--bg-elev);font-weight:600;color:var(--link)}
#grad-app{background:var(--bg-elev);border:1px solid var(--line);border-top:none;padding:.9rem 1rem 1.1rem;min-height:60vh}
#grad-app section{display:none}
#grad-app section.on{display:block}
#grad-app,#grad-tabs{font-size:.95rem;line-height:1.4}
#grad-app input,#grad-app select,#grad-app button,#grad-tabs button{font:inherit;font-size:.9rem;padding:.2rem .4rem;border:1px solid var(--line);border-radius:4px;background:var(--bg-elev);color:var(--ink);width:auto;min-height:0}
#grad-app input.n{width:4.2rem;text-align:right}
#grad-app input.p{width:3.8rem;text-align:right}
#grad-app table{border-collapse:collapse;font-size:.9rem;width:auto;min-width:0}
#grad-app th,#grad-app td{border:1px solid var(--line);padding:.25rem .4rem;text-align:center;vertical-align:middle;text-transform:none;letter-spacing:normal;font-weight:inherit;background:transparent;position:static}
#grad-app th{background:var(--header-bg);font-weight:600}
#grad-app td.l,#grad-app th.l{text-align:left}
#grad-app .grid{display:grid;grid-template-columns:minmax(320px,1fr) minmax(320px,1.2fr);gap:1rem}
@media(max-width:900px){#grad-app .grid{grid-template-columns:1fr}}
#grad-app .card{border:1px solid var(--line);border-radius:6px;padding:.7rem .8rem;margin-bottom:.85rem;background:var(--bg)}
#grad-app .card h3{margin:0 0 .5rem;font-size:1.05rem}
#grad-app .row{display:flex;gap:.65rem;align-items:center;flex-wrap:wrap;margin:.35rem 0}
#grad-app .btn{background:var(--link);color:var(--bg-elev);border:none;border-radius:4px;padding:.35rem .75rem;cursor:pointer}
#grad-app .btn.g{background:var(--muted);color:var(--bg-elev)}
#grad-app .btn.s{padding:.15rem .5rem;font-size:.85rem}
#grad-app .pass{color:#1b7a3a;font-weight:600}
#grad-app .fail{color:#b3261e;font-weight:600}
#grad-app .muted{color:var(--muted);font-size:.9rem}
#grad-app .warn{background:var(--chip);border:1px solid var(--line);padding:.4rem .7rem;border-radius:4px;margin:.4rem 0}
#grad-app canvas{width:100%;height:360px;border:1px solid var(--line);border-radius:4px;background:var(--bg-elev)}
#grad-app .scroll{overflow-x:auto}
#grad-app .legend span{display:inline-block;margin-right:12px;font-size:.85rem}
#grad-app .legend i{display:inline-block;width:14px;height:4px;margin-right:4px;vertical-align:middle}
@media (prefers-color-scheme: dark){
  #grad-app .pass{color:#7dcb93}
  #grad-app .fail{color:#f0a8a3}
  #grad-app .btn{color:#fff}
  #grad-app .btn.g{color:#fff}
}
"""
        return f"""{self.head(title=title, description=desc, canonical=url, prefix=prefix, jsonld=ld)}
<style>{css}</style>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead slim" id="top">
<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{prefix}">{e(self.name)}</a> <span aria-hidden="true">›</span> <span>Gradation simulator</span></nav>
<h1>Aggregate gradation simulator</h1>
<p class="meta-line">Runs in your browser; nothing is sent anywhere. Default curves are generic examples, not producer or quarry data.</p>
</div>
</header>
{self.site_nav(prefix)}<main id="main"><div id="content"><section><div class="wrap">
<div class="notice" role="note"><p><strong>Theoretical model only. Not a substitute for plant sampling, a certified sieve analysis, or a job specification.</strong> The crusher uses a Whiten classification and breakage model. Calibrate the crusher type, setting and fines factor against a measured product gradation before relying on predictions. Default materials are mid-band points of published ASTM C33 limits, or an invented pit-run curve labeled as an example. Specification bands are ASTM C33/C33M and FAA AC 150/5370-10H ranges.</p></div>
<noscript><p class="notice">This simulator needs JavaScript. You can still read the method note above and enter sieve data in a spreadsheet.</p></noscript>
<nav id="grad-tabs" aria-label="Simulator sections">
<button type="button" data-t="grad-mat" class="on">Materials</button>
<button type="button" data-t="grad-plant">Plant</button>
<button type="button" data-t="grad-blend">Blend</button>
<button type="button" data-t="grad-spec">Specs</button>
<button type="button" data-t="grad-file">Save / Load</button>
</nav>
<div id="grad-app">
<section id="grad-mat" class="on">
 <div class="row"><button class="btn" type="button" id="addMat">+ Material</button><span class="muted">Enter % passing. Blank cells are interpolated (shown grey) on a log-size scale.</span></div>
 <div class="scroll"><table id="matTbl"></table></div>
</section>
<section id="grad-plant"><div class="grid"><div>
 <div class="card"><h3>1. Feed</h3><div id="feedRows"></div>
  <div class="row"><button class="btn s" type="button" id="addFeed">+ Feed material</button> Rate <input class="n" id="tph"> tph</div></div>
 <div class="card"><h3>2. Scalper / grizzly (ahead of crusher)</h3>
  <div class="row"><label><input type="checkbox" id="scOn"> In use</label> Opening <input class="n" id="scOpen"> in
   Eff <input class="n" id="scEff"> %</div>
  <div class="row">Undersize goes to <select id="scDest"></select></div></div>
 <div class="card"><h3>3. Crusher</h3>
  <div class="row"><label><input type="checkbox" id="crOn"> In use</label> Type <select id="crType">
   <option value="jaw">Jaw</option><option value="cone">Cone</option><option value="hsi">HSI (impactor)</option><option value="vsi">VSI</option></select></div>
  <div class="row">Setting (CSS / apron gap) <input class="n" id="crSet"> in
   <input type="range" id="crSlide" min="0.1" max="6" step="0.0625" style="width:180px"><span class="muted">finer ↔ coarser</span></div>
  <div class="row">Rock fines factor <input class="n" id="crFines"> <span class="muted">1.0 = typical; &gt;1 friable/soft (more fines), &lt;1 hard/tough</span></div></div>
 <div class="card"><h3>4. Wash / spray bars (on screen feed)</h3>
  <div class="row"><label><input type="checkbox" id="waOn"> In use</label> Remove <input class="n" id="waEff"> % of material finer than <select id="waCut"></select></div></div>
 <div class="card"><h3>5. Screen decks (top to bottom)</h3><div id="deckRows"></div>
  <div class="row"><button class="btn s" type="button" id="addDeck">+ Deck</button></div>
  <div class="row">Product names: <input id="pn1" style="width:120px"><input id="pn2" style="width:120px"><input id="pn3" style="width:120px"></div></div>
</div><div>
 <div id="plantWarn"></div>
 <div class="card"><h3>Results</h3><div id="balance" class="muted"></div><div class="scroll"><table id="plantTbl"></table></div></div>
 <div class="card"><h3>Chart</h3><div class="row">Overlay measured: <select id="overlay"></select> <span id="fitTxt" class="muted"></span></div>
  <canvas id="plantChart"></canvas><div class="legend" id="plantLeg"></div></div>
</div></div></section>
<section id="grad-blend"><div class="grid"><div>
 <div class="card"><h3>Components</h3><div id="blendRows"></div>
  <div class="row"><button class="btn s" type="button" id="addBlend">+ Component</button> Total <b id="blendTot"></b> %</div>
  <div class="row">Spec <select id="blendSpec"></select></div>
  <div class="row"><button class="btn" type="button" id="optBtn">Optimize to target</button><label><input type="checkbox" id="optStrict" checked> Keep inside band where possible</label></div>
  <div id="optTxt" class="muted"></div></div>
</div><div>
 <div class="card"><h3>Blended gradation</h3><div class="scroll"><table id="blendTbl"></table></div><div id="blendVerdict"></div></div>
 <div class="card"><canvas id="blendChart"></canvas><div class="legend" id="blendLeg"></div></div>
</div></div></section>
<section id="grad-spec"><div class="row">Spec <select id="specSel"></select> <button class="btn s" type="button" id="specNew">+ New</button> <button class="btn s g" type="button" id="specDel">Delete</button> Name <input id="specName" style="width:320px"></div>
 <p class="muted">Min / Max are % passing limits; Target is optional (blank = midpoint). Leave a sieve blank to ignore it.</p>
 <div class="scroll"><table id="specTbl"></table></div><p id="specNote" class="muted"></p></section>
<section id="grad-file"><div class="row"><button class="btn" type="button" id="exp">Export JSON</button><label class="btn g">Import JSON<input type="file" id="imp" accept=".json" hidden></label>
 <button class="btn g" type="button" id="reset">Reset to defaults</button></div>
 <p class="muted">Work is kept in this browser automatically. Export to keep a copy or share a scenario. Reset restores the generic example materials and published specification bands.</p></section>
</div>
<p class="evidence-note">Theoretical model: Whiten crusher classification and breakage with a simple screen partition. ASTM C33/C33M size-number and fine-aggregate limits, and the FAA P-209 and P-154 design ranges, are included as starting specification bands. Replace the example curves with your own sieve results.</p>
</div></section></div></main>
{self.footer(prefix)}<script src="{prefix}js/gradation.js" defer></script></body>
</html>
"""

    # ------------------------------------------------------------------ sitemap, llms.txt
    def sitemap(self):
        d = self.d
        urls = [(self.base, d["lastUpdated"])]
        for t in d["topics"]:
            added = [self.res[i]["added"] for i in (t.get("resourceIds") or []) if self.res[i].get("added")]
            last = max(added + [d["changeLog"][0]["date"] if d["changeLog"] else d["lastUpdated"]])
            urls.append((f"{self.base}topics/{t['id']}/", last))
        body = "".join(f"<url><loc>{xesc(u)}</loc><lastmod>{m}</lastmod></url>" for u, m in urls)
        return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                + body + "</urlset>\n"), [u for u, _ in urls]

    def llms(self):
        d = self.d
        lines = [f"# {d['title']}", "", f"> {d['summary']}", "", d["summaryText"], "",
                 "Coverage is foundational, not exhaustive. An empty topic is a documented gap, not proof that no literature exists. "
                 "Unknown publication dates stay blank. Topic membership is the union of `topics` on a resource and `resourceIds` on a topic, "
                 "so preserved records can belong to a newer topic through `resourceIds` alone.",
                 "", "## Topics", ""]
        for t in d["topics"]:
            n = len(t.get("resourceIds") or [])
            if n:
                lines.append(f"- [{t['name']}]({self.base}topics/{t['id']}/): {n} resources")
            else:
                lines.append(f"- [{t['name']}]({self.base}topics/{t['id']}/): coverage gap, no dedicated source indexed yet")
        lines += ["", "## Data and feeds", "",
                  f"- [Full index as JSON]({self.base}data/site-data.json)",
                  f"- [Source notes as JSON]({self.base}data/resource-notes.json)",
                  f"- [Material prices]({self.base}prices/)",
                  f"- [DOT qualified product lists]({self.base}dot-qpl/)",
                  f"- [Aggregate gradation simulator]({self.base}gradation/)",
                  f"- [Daily digest feed]({self.base}feed-daily.xml)",
                  f"- [Weekly digest feed]({self.base}feed-weekly.xml)", ""]
        return "\n".join(lines)

    # ------------------------------------------------------------------ feeds
    def digest_body(self, resources, notes):
        groups = collections.OrderedDict()
        for r in sorted(resources, key=rid_num):
            groups.setdefault(self.topics[r["topics"][0]]["name"], []).append(r)
        out = [f"<p>{len(resources)} new resource{'s' if len(resources) != 1 else ''} in the {e(self.name)}.</p>"]
        for name, rs in groups.items():
            out.append(f"<h3>{e(name)}</h3><ul>")
            for r in rs:
                bits = [r["publisher"], r["type"]] + ([r["date"]] if r["date"] else [])
                out.append(f'<li><a href="{e(r["url"])}">{e(r["title"])}</a> ({e(", ".join(bits))})</li>')
            out.append("</ul>")
        for n in notes:
            out.append(f"<p><em>Index note:</em> {e(n)}</p>")
        out.append(f'<p><a href="{e(self.base)}">Browse the full index</a></p>')
        return "".join(out)

    def atom(self, title, fid, self_url, entries, updated):
        out = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">',
               f"<title>{xesc(title)}</title>", f"<id>{xesc(fid)}</id>",
               f'<link rel="self" type="application/atom+xml" href="{xesc(self_url)}"/>',
               f'<link rel="alternate" type="text/html" href="{xesc(self.base)}"/>',
               f"<updated>{updated}</updated>", f"<subtitle>{xesc(self.d['summary'])}</subtitle>"]
        for en in entries:
            out.append(f"<entry><id>{xesc(en['id'])}</id><title>{xesc(en['title'])}</title>"
                       f'<link rel="alternate" type="text/html" href="{xesc(en["link"])}"/>'
                       f"<published>{en['updated']}</published><updated>{en['updated']}</updated>"
                       f'<content type="html">{xesc(en["html"])}</content></entry>')
        out.append("</feed>\n")
        return "\n".join(out)

    def feeds(self):
        d, today = self.d, self.today
        by_day = collections.defaultdict(list)
        for r in d["resources"]:
            by_day[r["added"]].append(r)
        notes_by_day = collections.defaultdict(list)
        for c in d["changeLog"]:
            notes_by_day[c["date"]].append(c["entry"])

        def iso_week_key(day):
            y, w, _ = dt.date.fromisoformat(day).isocalendar()
            return (y, w)

        # daily: completed days with additions
        days = sorted(x for x in by_day if dt.date.fromisoformat(x) < today)
        daily = [{"id": f"tag:type1l-index,{x}:daily", "title": f"{long_date(x)}: {len(by_day[x])} new resource{'s' if len(by_day[x]) != 1 else ''}",
                  "link": self.base, "updated": f"{x}T23:59:59Z",
                  "html": self.digest_body(by_day[x], notes_by_day.get(x, []))} for x in reversed(days)]
        # weekly: completed ISO weeks (Monday..Sunday, week end strictly before today)
        weeks = collections.OrderedDict()
        for x in sorted(by_day):
            weeks.setdefault(iso_week_key(x), []).append(x)
        weekly = []
        for (y, w), xs in reversed(list(weeks.items())):
            monday = dt.date.fromisocalendar(y, w, 1)
            sunday = monday + dt.timedelta(days=6)
            if sunday >= today:
                continue
            rs = [r for x in xs for r in by_day[x]]
            notes = [n for x in xs for n in notes_by_day.get(x, [])]
            weekly.append({"id": f"tag:type1l-index,{y}-W{w:02d}:weekly",
                           "title": f"Week of {long_date(monday.isoformat())}: {len(rs)} new resource{'s' if len(rs) != 1 else ''}",
                           "link": self.base, "updated": f"{sunday.isoformat()}T23:59:59Z",
                           "html": self.digest_body(rs, notes)})
        newest = sorted(d["resources"], key=lambda r: (r["added"], rid_num(r)), reverse=True)[:100]
        latest = [{"id": f"{self.base}#r-{r['id']}", "title": r["title"], "link": f"{self.base}#r-{r['id']}",
                   "updated": f"{r['added']}T00:00:00Z",
                   "html": f'<p><a href="{e(r["url"])}">{e(r["title"])}</a></p><p>{e(r["publisher"])} · {e(r["type"])}'
                           f'{" · " + e(r["date"]) if r["date"] else ""}</p>'} for r in newest]
        stamp = f"{d['lastUpdated']}T00:00:00Z"
        return {
            "feed-daily.xml": self.atom(f"{self.name}: daily digest", self.base + "feed-daily.xml", self.base + "feed-daily.xml", daily, daily[0]["updated"] if daily else stamp),
            "feed-weekly.xml": self.atom(f"{self.name}: weekly digest", self.base + "feed-weekly.xml", self.base + "feed-weekly.xml", weekly, weekly[0]["updated"] if weekly else stamp),
            "feed.xml": self.atom(f"{self.name}: newest resources", self.base + "feed.xml", self.base + "feed.xml", latest, stamp),
        }


# ----------------------------------------------------------------------------- main
def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def indexnow(cfg, urls):
    base = cfg["baseUrl"]
    host = re.match(r"https://([^/]+)/", base).group(1)
    key = cfg["indexNowKey"]
    payload = json.dumps({"host": host, "key": key, "keyLocation": f"{base}{key}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload,
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as f:
            print(f"IndexNow: HTTP {f.status} for {len(urls)} URLs")
    except Exception as ex:  # a failed ping must not fail the build
        print(f"IndexNow: not accepted ({ex})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--today")
    ap.add_argument("--indexnow", action="store_true")
    a = ap.parse_args()
    d, cfg = load()
    notes = load_notes()
    errs = validate(d, cfg, notes)
    if errs:
        print("VALIDATION FAILED:")
        for x in errs:
            print("  -", x)
        return 1
    undated = [r["id"] for r in d["resources"] if not r["date"]]
    print(f"valid: {len(d['resources'])} resources, {len(d['topics'])} topics, {len(undated)} undated")
    if a.validate:
        return 0
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    s = Site(d, cfg, today, notes)
    write("index.html", s.home())
    topics_dir = ROOT / "topics"
    if topics_dir.exists():
        for child in topics_dir.iterdir():
            if child.is_dir() and child.name not in s.topics:
                shutil.rmtree(child)
    for t in d["topics"]:
        write(f"topics/{t['id']}/index.html", s.topic_page(t))
    if REVIEW_PATH.exists():
        items = [json.loads(x) for x in REVIEW_PATH.read_text(encoding="utf-8").splitlines() if x.strip()]
        write("review/index.html", s.review_page(items))
    if REACTIONS_PATH.exists():
        rx = json.loads(REACTIONS_PATH.read_text(encoding="utf-8"))
        write("reactions/index.html", s.reactions_page(rx))
        write("calculator/index.html", s.calculator_page(rx))
    if PRICES_PATH.exists():
        prices = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
        write("prices/index.html", s.prices_page(prices))
    if QPL_PATH.exists():
        qpl = json.loads(QPL_PATH.read_text(encoding="utf-8"))
        write("dot-qpl/index.html", s.qpl_page(qpl))
    if GRADATION_JS.exists():
        write("gradation/index.html", s.gradation_page())
    sm, urls = s.sitemap()
    write("sitemap.xml", sm)
    write("llms.txt", s.llms())
    for name, text in s.feeds().items():
        write(name, text)
    save_added_dates(d["resources"])
    write(f"{cfg['indexNowKey']}.txt", cfg["indexNowKey"])
    print(f"built index.html, {len(d['topics'])} topic pages, sitemap.xml, llms.txt, 3 feeds (as of {today})")
    if a.indexnow:
        indexnow(cfg, urls)
    return 0


if __name__ == "__main__":
    sys.exit(main())
