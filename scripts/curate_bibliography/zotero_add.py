#!/usr/bin/env python3
"""Add papers to Zotero from a CSV of DOIs, one leaf collection each.

Replaces the one-off add_zotero_perspectives.py. Skips DOIs already in the
local library (read-only zotero.sqlite), resolves metadata from Crossref, then
OpenAlex, then bioRxiv/medRxiv, adds a citation key, and creates the items
through the Zotero Web API with pyzotero. Dry run unless --write.

Credentials: ~/.zotc/library (user library ID) and ~/.zotc/api-key.
Polite-pool contact for Crossref/OpenAlex: env ZOTERO_CONTACT_EMAIL (optional).

Examples:
  uv run --project scripts/curate_bibliography \\
    python scripts/curate_bibliography/zotero_add.py dois.csv
  uv run --project scripts/curate_bibliography \\
    python scripts/curate_bibliography/zotero_add.py dois.csv --write \\
    --report scripts/curate_bibliography/zotero-add-report.json

CSV columns: doi,collection_key (header required).
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sqlite3
import sys
import time
import urllib.parse
from pathlib import Path

import httpx

STOP = {
    "a", "an", "the", "of", "and", "for", "in", "on", "to", "with", "from",
    "by", "at", "or", "as", "via", "using", "its", "into", "over",
}
DOI_FIELD = 59  # fieldID of DOI in zotero.sqlite
BATCH = 50  # Zotero Web API limit per write request


def normalise_doi(doi: str) -> str:
    d = doi.strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)


def existing_dois(db: Path) -> set[str]:
    con = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)
    try:
        rows = con.execute(
            "SELECT v.value FROM itemData d "
            "JOIN itemDataValues v ON v.valueID = d.valueID WHERE d.fieldID = ?",
            (DOI_FIELD,),
        ).fetchall()
    finally:
        con.close()
    return {normalise_doi(v) for (v,) in rows if v}


def citekey(creators: list[dict], title: str, year: str) -> str:
    last = "anon"
    if creators:
        last = re.sub(r"[^A-Za-z-]", "", creators[0].get("lastName", "")).lower() or "anon"
    kept: list[str] = []
    for w in re.findall(r"[A-Za-z0-9]+", title or ""):
        if w.lower() in STOP and kept:
            continue
        kept.append(w[:1].upper() + w[1:].lower())
        if len(kept) >= 4:
            break
    year = re.sub(r"[^0-9]", "", year)[:4] or "nd"
    return f"{last}{''.join(kept) or 'Untitled'}{year}"


def split_name(name: str) -> dict:
    parts = name.replace(",", " ").split()
    if len(parts) == 1:
        return {"creatorType": "author", "lastName": parts[0]}
    return {"creatorType": "author", "firstName": " ".join(parts[:-1]), "lastName": parts[-1]}


class Resolver:
    def __init__(self, contact: str | None):
        ua = "zotero-add/1.0" + (f" (mailto:{contact})" if contact else "")
        self.http = httpx.Client(headers={"User-Agent": ua}, timeout=30, follow_redirects=True)

    def get(self, url: str):
        try:
            r = self.http.get(url)
            r.raise_for_status()
            return r.json()
        except (httpx.HTTPError, ValueError) as exc:
            print(f"  fetch fail {url}: {exc}", file=sys.stderr)
            return None

    def crossref(self, doi: str) -> dict | None:
        data = self.get(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}")
        m = (data or {}).get("message")
        if not m:
            return None
        title = " ".join(m.get("title") or []).strip()
        year = ""
        for key in ("published-print", "published-online", "issued", "created"):
            parts = (m.get(key) or {}).get("date-parts") or []
            if parts and parts[0] and parts[0][0]:
                year = str(parts[0][0])
                break
        container = " ".join(m.get("container-title") or []).strip()
        preprint = m.get("type") == "posted-content" or not container
        if preprint and not container:  # Crossref names the preprint server here
            container = ((m.get("institution") or [{}])[0].get("name") or "").strip()
        item = {
            "itemType": "preprint" if preprint else "journalArticle",
            "title": title,
            "creators": [
                {"creatorType": "author", "firstName": a.get("given", ""),
                 "lastName": a.get("family") or a.get("name", "")}
                for a in m.get("author") or []
            ],
            "date": year,
            "DOI": doi,
            "url": f"https://doi.org/{doi}",
        }
        if container:
            item["repository" if preprint else "publicationTitle"] = container
        for src, dst in (("volume", "volume"), ("issue", "issue"), ("page", "pages")):
            if m.get(src) and not preprint:
                item[dst] = str(m[src])
        if m.get("ISSN") and not preprint:
            item["ISSN"] = m["ISSN"][0]
        return item if title else None

    def openalex(self, doi: str) -> dict | None:
        data = self.get(f"https://api.openalex.org/works/doi:{doi}")
        if not data or not (data.get("title") or data.get("display_name")):
            return None
        source = ((data.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        preprint = not source or "rxiv" in source.lower()
        item = {
            "itemType": "preprint" if preprint else "journalArticle",
            "title": data.get("title") or data.get("display_name"),
            "creators": [
                split_name((a.get("author") or {}).get("display_name", ""))
                for a in data.get("authorships") or []
                if (a.get("author") or {}).get("display_name")
            ],
            "date": str(data.get("publication_year") or ""),
            "DOI": doi,
            "url": f"https://doi.org/{doi}",
        }
        if source:
            item["repository" if preprint else "publicationTitle"] = source
        return item

    def biorxiv(self, doi: str) -> dict | None:
        for server in ("biorxiv", "medrxiv"):
            coll = (self.get(f"https://api.biorxiv.org/details/{server}/{doi}") or {}).get("collection") or []
            if coll:
                rec = coll[-1]
                return {
                    "itemType": "preprint",
                    "title": rec.get("title") or "",
                    "creators": [split_name(n) for n in (rec.get("authors") or "").split(";") if n.strip()],
                    "date": (rec.get("date") or "")[:4],
                    "DOI": doi,
                    "url": f"https://doi.org/{doi}",
                    "repository": rec.get("server") or server,
                    "abstractNote": rec.get("abstract") or "",
                }
        return None

    def resolve(self, doi: str) -> dict | None:
        return self.crossref(doi) or self.openalex(doi) or self.biorxiv(doi)


def add_citekey(item: dict) -> dict:
    ck = citekey(item.get("creators") or [], item.get("title") or "", str(item.get("date") or ""))
    lines = [ln for ln in (item.get("extra") or "").splitlines() if ln.strip()]
    if not any(ln.lower().startswith("citation key:") for ln in lines):
        lines.append(f"Citation Key: {ck}")
    item["extra"] = "\n".join(lines)
    item["citationKey"] = ck
    return item


def read_targets(path: Path) -> list[tuple[str, str]]:
    with path.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or not {"doi", "collection_key"} <= set(rows[0]):
        sys.exit(f"{path}: header must contain doi,collection_key")
    return [(normalise_doi(r["doi"]), r["collection_key"].strip()) for r in rows if r["doi"].strip()]


def write_items(items: list[dict], zotc_dir: Path) -> tuple[list[str], list[str]]:
    from pyzotero import zotero  # imported only for --write

    zot = zotero.Zotero(
        (zotc_dir / "library").read_text().strip(), "user",
        (zotc_dir / "api-key").read_text().strip(),
    )
    created, failed = [], []
    for i in range(0, len(items), BATCH):
        chunk = items[i : i + BATCH]
        try:
            resp = zot.create_items(chunk)
        except Exception as exc:  # noqa: BLE001 - report and continue with next batch
            print(f"POST failed: {exc}", file=sys.stderr)
            failed += [it["DOI"] for it in chunk]
            continue
        for idx, it in enumerate(chunk):
            k = str(idx)
            if k in resp.get("success", {}) or k in resp.get("successful", {}):
                created.append(it["DOI"])
            else:
                failed.append(it["DOI"])
                print(f"  fail {it['DOI']}: {resp.get('failed', {}).get(k)}", file=sys.stderr)
    return created, failed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", type=Path, nargs="?")
    ap.add_argument("--write", action="store_true", help="create items (default: dry run)")
    ap.add_argument("--db", type=Path, default=Path.home() / "Zotero" / "zotero.sqlite")
    ap.add_argument("--zotc", type=Path, default=Path.home() / ".zotc")
    ap.add_argument("--report", type=Path, help="JSON report path (keep it gitignored)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        assert normalise_doi("https://doi.org/10.1/ABC ") == "10.1/abc"
        assert citekey([{"lastName": "Dupré"}], "The use of a model", "2021-05") == "duprTheUseModel2021"
        print("self-test ok")
        return
    if not args.csv:
        ap.error("csv is required")

    have = existing_dois(args.db)
    resolver = Resolver(os.environ.get("ZOTERO_CONTACT_EMAIL"))
    batch, skipped, unresolved = [], [], []
    for doi, coll in read_targets(args.csv):
        if doi in have:
            skipped.append(doi)
            print(f"SKIP in library: {doi}")
            continue
        item = resolver.resolve(doi)
        if not item:
            unresolved.append(doi)
            print(f"NO METADATA: {doi}")
            continue
        item = add_citekey(item)
        item["collections"] = [coll]
        batch.append(item)
        print(f"ADD {item['citationKey']} | {item['title'][:80]}")
        time.sleep(0.2)

    print(f"\nto create {len(batch)}; skipped {len(skipped)}; unresolved {len(unresolved)}")
    created, failed = ([], [])
    if args.write and batch:
        created, failed = write_items(batch, args.zotc)
        print(f"created {len(created)}; failed {len(failed)}")
    elif batch:
        print("dry run: rerun with --write to create the items")

    if args.report:
        args.report.write_text(json.dumps({
            "write": args.write,
            "planned": [(it["DOI"], it["citationKey"], it["title"]) for it in batch],
            "created": created, "failed": failed,
            "skipped": skipped, "unresolved": unresolved,
        }, indent=2) + "\n")
        print("wrote", args.report)


if __name__ == "__main__":
    main()
