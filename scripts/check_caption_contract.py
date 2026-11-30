#!/usr/bin/env python3
"""Check public caption structure and cross-record consistency, not historical truth."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

ID = re.compile(r"JB-\d{6}\Z")
ID_MENTION = re.compile(r"\bJB-\d+\b")
YEAR = re.compile(r"\b(?:18|19|20)\d{2}\b")
UNKNOWN = re.compile(r"\b(?:unknown|not established|not applicable|not verified|undetermined|unverified)\b", re.I)
PROCESS = re.compile(r"\b(?:preliminary (?:phone|digitization|non-generative)|phone reproduction|archival identifier pending|item-level verification|collection-steward attribution|non-generative (?:crop|reproduction)|digitization tier)\b", re.I)
CREDIT = re.compile(r"\b(?:photograph(?:ed)? by|photographer (?:unknown|not established)|family-attributed photographer)\b", re.I)
FULL_NAME = re.compile(r"\bJacob (?:Samuel )?Blanchette Jr\.?\b", re.I)
ORGANIZATIONS = ("Black Repertory Group", "Black Filmmakers Hall of Fame")
# Advisory thresholds, not maximum permissible lengths.
LIMITS = {"gallery": 45, "biography": 50, "editorial": 50, "document": 100}

def compact(s):
    return " ".join((s or "").split())

def normalized(s):
    return " ".join(re.findall(r"\w+", (s or "").casefold()))

def words(s):
    return len(compact(s).split())

def creator(credit):
    """Compare identity rather than punctuation or strength of attribution."""
    s = compact(credit)
    if not s:
        return None
    if re.match(r"^(?:photograph(?:ed)? by\s+)?Jacob Blanchette(?:\s|\(|$)", s, re.I):
        return "jacob blanchette"
    if UNKNOWN.search(s):
        return "unknown"
    s = re.sub(r"^(?:photograph(?:ed)? by|photographer:|creator:)\s*", "", s, flags=re.I)
    return normalized(s.split(" (", 1)[0])

def image_path(s):
    return urlsplit(s or "").path.lstrip("/")

def is_document(row):
    return row.get("type") == "document" or bool(re.search(
        r"\bprinted (?:document|artifact|announcement|program)\b",
        " ".join(str(row.get(k, "")) for k in ("identification_status", "photographer")), re.I))

class Page(HTMLParser):
    """Read actual HTML captions and viewer metadata; ignore templates and UI hints."""
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.figures = []
        self.stack = []
        self.triggers = []
        self.blocks = []
        self.active = []
        self.links = []
        self.hint_depth = 0
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        line = self.getpos()[0]
        if tag == "span":
            if self.hint_depth:
                self.hint_depth += 1
            elif "editorial-caption-hint" in classes:
                self.hint_depth = 1
        if tag == "figure":
            f = {"label": a.get("id") or f"figure-{len(self.figures)+1}",
                 "line": line, "images": [], "triggers": [], "captions": []}
            self.figures.append(f)
            self.stack.append(f)
        f = self.stack[-1] if self.stack else None
        if tag == "img" and f is not None:
            f["images"].append(a.get("src") or "")
        if tag in ("a", "button") and "editorial-photo-trigger" in classes:
            t = {"attrs": a, "line": line, "figure": f}
            self.triggers.append(t)
            if f is not None:
                f["triggers"].append(t)
        if tag in ("p", "figcaption"):
            b = {"tag": tag, "line": line, "parts": [], "links": [],
                 "preview": "featured-photo-credit" in classes, "figure": f}
            self.active.append(b)
            self.blocks.append(b)
            if tag == "figcaption" and f is not None:
                f["captions"].append(b)
        if tag == "a" and a.get("href"):
            self.links.append((line, a["href"]))
            for b in self.active:
                b["links"].append(a["href"])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "span" and self.hint_depth:
            self.hint_depth -= 1
        if tag == "figure" and self.stack:
            self.stack.pop()
        if tag in ("p", "figcaption"):
            for i in range(len(self.active)-1, -1, -1):
                if self.active[i]["tag"] == tag:
                    del self.active[i]
                    break

    def handle_data(self, data):
        if not self.hint_depth:
            for b in self.active:
                b["parts"].append(data)

def block_text(b):
    return compact("".join(b["parts"]))

def gallery_query(href):
    u = urlsplit(href or "")
    if u.scheme or u.netloc or Path(u.path).name != "gallery.html":
        return {}
    return parse_qs(u.query, keep_blank_values=True)

def audit(photos, editorial, pages):
    issues = []
    counts = Counter()
    records = {}
    gallery = {}
    founding = defaultdict(lambda: defaultdict(set))
    all_people = {name for row in photos for name in row.get("people", [])
                  if isinstance(name, str) and len(name.split()) >= 2}

    def add(severity, code, where, message):
        issues.append({"severity": severity, "code": code, "where": where, "message": message})

    def warn(code, where, message):
        add("warning", code, where, message)

    def error(code, where, message):
        add("error", code, where, message)

    def register(row, is_gallery):
        pid = row.get("id", "")
        if not isinstance(pid, str) or not ID.fullmatch(pid):
            error("invalid-id", str(pid), "Invalid public record ID")
            return
        if pid in records:
            error("duplicate-id", pid, "ID occurs more than once across public record registries")
            return
        records[pid] = row
        if is_gallery:
            gallery[pid] = row

    def check_id(pid, where):
        if not ID.fullmatch(pid) or pid not in records:
            error("unknown-id", where, f"Unregistered public record ID: {pid}")
            return None
        return records[pid]

    def check_credit(actual, expected, where):
        a, b = creator(actual), creator(expected)
        if a and b and a != b:
            error("credit-conflict", where, f"Creator differs: {actual!r} vs {expected!r}")

    def check_link(href, where, expected_id=None):
        q = gallery_query(href)
        if "photo" not in q:
            return
        if len(q["photo"]) != 1:
            error("invalid-record-link", where, "Gallery link must specify one photo ID")
            return
        pid = q["photo"][0]
        row = check_id(pid, where)
        if expected_id and pid != expected_id:
            error("id-mismatch", where, f"Viewer ID {expected_id} links to {pid}")
        if row and pid not in gallery:
            error("non-gallery-link", where, f"Gallery link targets editorial-only record {pid}")
        if row and pid in gallery and q.get("collection", [None])[0] != row.get("collection_id"):
            error("collection-mismatch", where, f"Gallery link for {pid} has wrong or missing collection")

    def check_caption(text, role, where, title="", date="", known_people=None):
        counts[role + "-captions"] += 1
        if not isinstance(text, str) or not text.strip():
            error("missing-caption", where, "Caption is empty")
            return
        if title and normalized(title) == normalized(text):
            warn("title-duplicate", where, "Caption repeats title; acceptable for a simple identification")
        if words(text) > LIMITS[role]:
            warn("caption-length", where, f"{words(text)} words; advisory threshold {LIMITS[role]}")
        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
        longest = max(map(words, sentences), default=0)
        limit = 30 if role == "gallery" else 40
        if longest > limit:
            warn("sentence-length", where, f"Sentence of about {longest} words; advisory threshold {limit}")
        if PROCESS.search(text) and role != "document":
            warn("process-language", where, "Consider moving routine reproduction or catalog details to source notes")
        if role == "gallery" and CREDIT.search(text):
            warn("redundant-credit", where, "Photographer credit has its own metadata field")
        if FULL_NAME.search(text):
            warn("public-name", where, "Review public name convention; preserve verbatim documentary names")
        if re.search(r"\s+[,.!?;:]|[ \t]{2,}", text):
            warn("punctuation-spacing", where, "Review spacing around punctuation")
        if known_people is not None:
            years = set(YEAR.findall(text))
            if years - set(YEAR.findall(date or "")):
                warn("date-review", where, "Caption year not present in date field; may be historical context")
            other = sorted(name for name in all_people
                           if name not in known_people and
                           (" " + normalized(name) + " ") in (" " + normalized(text) + " "))
            if other:
                warn("name-review", where, "Named reference not in people field; distinguish subject from context: " + ", ".join(other))

    def collect_founding(text, where):
        # Only explicit nearby founding language; pronouns, alternate dates and
        # complex historical relationships require editorial research.
        for org in ORGANIZATIONS:
            escaped = re.escape(org)
            patterns = (
                rf"{escaped}(?:['’]s)?[^.!?]{{0,110}}[.!?]?\s*(?:was\s+)?founded\s+in\s+(?:(?:Oakland|Berkeley|California)\s+in\s+)?((?:18|19|20)\d{{2}})",
                rf"\bfounded\s+in\s+(?:(?:Oakland|Berkeley|California)\s+in\s+)?((?:18|19|20)\d{{2}}),\s+(?:the\s+)?{escaped}\b",
            )
            for pattern in patterns:
                for year in re.findall(pattern, text, re.I):
                    founding[org][year].add(where)

    for row in photos:
        register(row, True)
    for row in editorial:
        register(row, False)
    counts["gallery-records"] = len(photos)
    for collection_id, n in sorted(Counter(row.get("collection_id") or "<missing>" for row in photos).items()):
        counts[f"collection:{collection_id}"] = n
    counts["editorial-only-records"] = len(editorial)
    for row in photos:
        pid = row.get("id", "<missing>")
        role = "document" if is_document(row) else "gallery"
        check_caption(row.get("caption"), role, pid, row.get("title", ""),
                      row.get("date", ""), row.get("people", []))
        for ref in ID_MENTION.findall(row.get("caption") or ""):
            check_id(ref, pid)
        collect_founding(row.get("caption") or "", pid)
        caption = row.get("caption") or ""
        if re.search(r"\bPhotograph(?:ed)? by Jacob Blanchette\b", caption, re.I):
            check_credit("Jacob Blanchette", row.get("photographer"), pid)
        if re.search(r"\bphotographer (?:unknown|not established|and date unknown)\b", caption, re.I):
            check_credit("Photographer unknown", row.get("photographer"), pid)

    for path, source in sorted(pages.items()):
        page = Page(source)
        counts["pages"] += 1
        for line, href in page.links:
            check_link(href, f"{path}:{line}")
        for t in page.triggers:
            a, f = t["attrs"], t["figure"]
            where = f"{path}:{t['line']} ({a.get('data-title', 'viewer')})"
            counts["viewer-triggers"] += 1
            pid = a.get("data-id") or ""
            credit = a.get("data-credit") or ""
            if not credit.strip():
                error("missing-credit", where, "Editorial viewer has no creator credit")
            if not compact(a.get("data-title")):
                error("missing-viewer-title", where, "Editorial viewer has no descriptive title")
            if a.get("data-creator"):
                check_credit(a["data-creator"], credit, where)
            if a.get("data-type") == "document" and creator(credit) == "jacob blanchette":
                warn("document-credit", where, "Verify creator of printed document separately from photographer")
            if pid:
                row = check_id(pid, where)
                if row:
                    check_credit(credit, row.get("photographer"), where)
                    if a.get("data-creator"):
                        check_credit(a["data-creator"], row.get("photographer"), where)
                    img = a.get("data-image") or (f["images"][0] if f and f["images"] else "")
                    allowed = {image_path(row.get(k)) for k in ("image", "source_image")} - {""}
                    if img and allowed and image_path(img) not in allowed:
                        error("image-mismatch", where, f"Viewer image does not match registered image for {pid}")
                    if a.get("data-collection") and a["data-collection"] != row.get("collection_id"):
                        error("collection-mismatch", where, f"Viewer collection does not match {pid}")
            q = gallery_query(a.get("href"))
            if pid and "photo" in q and q["photo"] != [pid]:
                error("id-mismatch", where, f"Viewer ID {pid} links to {q['photo']}")
            if f is None and a.get("data-type") == "document":
                check_caption(a.get("data-context"), "document", where, a.get("data-title", ""))
                collect_founding(a.get("data-context") or "", where)
        for f in page.figures:
            if not f["images"] and not f["triggers"]:
                continue
            where = f"{path}#{f['label']}"
            counts["figures"] += 1
            if not f["captions"]:
                error("missing-caption", where, "Photographic/document figure has no figcaption")
                continue
            if len(f["captions"]) > 1:
                error("multiple-captions", where, "Figure has more than one figcaption")
            attrs = f["triggers"][0]["attrs"] if f["triggers"] else {}
            pid = attrs.get("data-id") or ""
            role = "document" if attrs.get("data-type") == "document" else ("biography" if path == "biography.html" else "editorial")
            for b in f["captions"]:
                caption = block_text(b)
                check_caption(caption, role, where, attrs.get("data-title", ""))
                for ref in ID_MENTION.findall(caption):
                    check_id(ref, where)
                    if pid and ref != pid:
                        if re.match(r"^\s*" + re.escape(ref) + r"\s*[·:—]", caption):
                            error("id-mismatch", where, f"Caption labels figure {ref}, viewer is {pid}")
                        else:
                            warn("caption-id-review", where, f"Caption references {ref}, viewer is {pid}; verify cross-reference")
                if re.search(r"\bPhotograph(?:ed)? by Jacob Blanchette\b", caption, re.I):
                    check_credit("Jacob Blanchette", attrs.get("data-credit"), where)
                if re.search(r"\bphotographer (?:unknown|not established|and date unknown)\b", caption, re.I):
                    check_credit("Photographer unknown", attrs.get("data-credit"), where)
        for b in page.blocks:
            text = block_text(b)
            where = f"{path}:{b['line']}"
            if b["preview"]:
                counts["preview-credits"] += 1
                links = [h for h in b["links"] if "photo" in gallery_query(h)]
                if not links:
                    error("missing-record-link", where, "Preview credit lacks photo record link")
                for href in links:
                    pid = gallery_query(href)["photo"][0]
                    if pid in records:
                        credit = text.split("·", 1)[0].strip()
                        check_credit(credit, records[pid].get("photographer"), where)
            collect_founding(text, where)
    for org, years in sorted(founding.items()):
        if len(years) > 1:
            detail = "; ".join(f"{year}: {', '.join(sorted(locations))}" for year, locations in sorted(years.items()))
            warn("founding-date-conflict", org, "Conflicting founding years; consult historical sources: " + detail)
    return dict(counts), issues

def run(root):
    photos = json.loads((root / "data/photos.json").read_text(encoding="utf-8"))
    editorial = json.loads((root / "data/editorial-records.json").read_text(encoding="utf-8"))
    pages = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
             for p in root.rglob("*.html")
             if not {".git", "templates", "node_modules"}.intersection(p.relative_to(root).parts)}
    return audit(photos, editorial, pages)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--json-report", type=Path, help="Optional machine-readable report path")
    args = parser.parse_args()
    counts, issues = run(args.root.resolve())
    errors = [i for i in issues if i["severity"] == "error"]
    warnings = [i for i in issues if i["severity"] == "warning"]
    print("Caption coverage: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"Caption contract: {len(errors)} errors, {len(warnings)} editorial warnings")
    for severity in ("error", "warning"):
        group = [i for i in issues if i["severity"] == severity]
        print(severity.upper() + " totals: " + json.dumps(dict(sorted(Counter(i["code"] for i in group).items()))))
        for i in group:
            print(f"{severity.upper()} [{i['code']}] {i['where']}: {i['message']}")
    if args.json_report:
        args.json_report.write_text(json.dumps({"counts": counts, "issues": issues}, indent=2) + "\n", encoding="utf-8")
    if errors:
        raise SystemExit(1)
    print("PASS: structural caption checks; editorial warnings require human review, not automatic edits.")

if __name__ == "__main__":
    main()
