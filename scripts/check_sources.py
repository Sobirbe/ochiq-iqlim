#!/usr/bin/env python3
"""Read-only source check for data/source_manifest.json.

Modes
-----
--offline   No network. Validate the manifest schema against
            data/registry.json, recompute every series-file sha256
            (anomaly/revision detection vs the manifest and vs
            data/manifest.json), and check coverage/licence/URL
            consistency between manifest and registry.
(default)   Offline validation first, then an availability check of
            every unique source URL: HEAD, falling back to a ranged
            GET (first byte only) when HEAD is refused (403/405/501)
            or fails. Per-URL timeout, redirects followed, response
            body never stored.

This script NEVER writes: it does not overwrite data, does not
update last_checked, and does not download candidate replacements.
A changed ETag / Last-Modified / Content-Length, a vanished URL
(404/410) or a local checksum mismatch is reported as an anomaly
for human review. The candidate-update workflow -- download into a
quarantine directory outside the staged tree, validate, compare
against the last known good series, approve, only then replace --
is documented in docs/DATA_MAINTENANCE.md. Until that approval, the
published series stays "last known good retained".

Note on revision detection online: the manifest records no ETag /
Last-Modified / Content-Length baseline yet (last_checked is null;
no source check has been recorded), so the first online run can
only report current validators as a proposed baseline for a human
to record -- it cannot prove a source changed. Local series
checksums, by contrast, are a real baseline and are enforced in
both modes.

Exit codes
----------
0  pass (warnings allowed: e.g. indicators with no source URL,
   publisher "unknown", 403/429 responses that may be bot/rate
   limiting rather than a vanished source)
1  local validation failure (schema, checksum, coverage mismatch)
2  online availability failure (URL unreachable, 404/410, 5xx)
64 usage error

Standard library only. Examples:
    python3 scripts/check_sources.py --offline
    python3 scripts/check_sources.py --timeout 15
    python3 scripts/check_sources.py --offline --json
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREQUENCIES = {"live", "annual", "periodic", "historical", "normal",
               "scenario", "static"}
RETRIEVAL_METHODS = {"manual review", "API", "download"}
UPDATE_STATUS = "last known good retained"
REQUIRED = ("id", "theme", "unit", "spatial_support", "source",
            "source_short", "source_urls", "publisher",
            "publisher_basis", "expected_frequency", "frequency_basis",
            "retrieval_method", "retrieval_basis", "reference_period",
            "latest_observation_period", "coverage", "licence",
            "series_file", "series_bytes", "series_sha256",
            "validation_rules", "last_checked", "update_status")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"{self.prog}: error: {message}", file=sys.stderr)
        sys.exit(64)


def sha256_of(path):
    with open(path, "rb") as fh:
        data = fh.read()
    return hashlib.sha256(data).hexdigest(), len(data)


def validate_offline(manifest, registry, staged):
    """Return (errors, warnings, stats). Purely read-only."""
    errors, warnings = [], []
    entries = manifest.get("indicators")
    if not isinstance(entries, list) or not entries:
        return ["manifest has no indicators list"], warnings, {}
    if manifest.get("schema_version") != 1:
        errors.append(f"schema_version {manifest.get('schema_version')!r}"
                      " != 1")
    reg = {i["id"]: i for i in registry.get("indicators", [])}
    ids = [e.get("id") for e in entries]
    dupes = [i for i, n in collections.Counter(ids).items() if n > 1]
    if dupes:
        errors.append(f"duplicate indicator ids: {dupes}")
    if set(ids) != set(reg):
        errors.append("manifest ids != registry ids; only in manifest: "
                      f"{sorted(set(ids) - set(reg))}, only in "
                      f"registry: {sorted(set(reg) - set(ids))}")

    for e in entries:
        iid = e.get("id", "<no id>")
        for field in REQUIRED:
            if field not in e:
                errors.append(f"{iid}: missing field {field}")
        if e.get("expected_frequency") not in FREQUENCIES:
            errors.append(f"{iid}: expected_frequency "
                          f"{e.get('expected_frequency')!r} not in "
                          f"{sorted(FREQUENCIES)}")
        if e.get("retrieval_method") not in RETRIEVAL_METHODS:
            errors.append(f"{iid}: retrieval_method "
                          f"{e.get('retrieval_method')!r} invalid")
        if e.get("update_status") != UPDATE_STATUS:
            errors.append(f"{iid}: update_status "
                          f"{e.get('update_status')!r} != "
                          f"{UPDATE_STATUS!r}")
        if not e.get("publisher"):
            errors.append(f"{iid}: publisher empty (use 'unknown')")
        elif e["publisher"] == "unknown":
            warnings.append(f"{iid}: publisher unknown "
                            f"({e.get('publisher_basis')})")
        checked = e.get("last_checked")
        if checked is not None:
            try:
                datetime.date.fromisoformat(checked)
            except (TypeError, ValueError):
                errors.append(f"{iid}: last_checked {checked!r} is "
                              "neither null nor an ISO date")
        if e.get("expected_frequency") == "scenario" and \
                e.get("latest_observation_period") is not None:
            errors.append(f"{iid}: scenario entry claims an "
                          "observation period; a projection horizon "
                          "is not an observation")
        if e.get("expected_frequency") == "live":
            errors.append(f"{iid}: 'live' claimed for a registered "
                          "series; live tiles are unregistered "
                          "runtime fetches, not series")
        urls = e.get("source_urls") or []
        if not urls:
            warnings.append(f"{iid}: no source URL in registry; "
                            "availability cannot be checked")
        for url in urls:
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                errors.append(f"{iid}: malformed source URL {url!r}")
        if not e.get("validation_rules"):
            errors.append(f"{iid}: no validation rules recorded")

        # Consistency with the registry (the manifest must not drift).
        r = reg.get(iid)
        if r is not None:
            for field, reg_field in (
                    ("theme", "theme"), ("unit", "unit"),
                    ("spatial_support", "spatial_support"),
                    ("source", "source"),
                    ("source_short", "source_short"),
                    ("licence", "licence"),
                    ("reference_period", "period"),
                    ("series_file", "series_file")):
                if e.get(field) != r.get(reg_field):
                    errors.append(f"{iid}: {field} differs from "
                                  f"registry {reg_field}")
            if urls != (r.get("source_urls") or []):
                errors.append(f"{iid}: source_urls differ from registry")
            if e.get("coverage") != r.get("coverage"):
                errors.append(f"{iid}: coverage differs from registry "
                              "(regenerate the source manifest or "
                              "investigate the registry change)")

        # Checksum = anomaly/revision detection for the held copy.
        rel = e.get("series_file") or ""
        path = os.path.join(ROOT, rel)
        if not SHA_RE.match(e.get("series_sha256") or ""):
            errors.append(f"{iid}: series_sha256 malformed")
        elif not os.path.isfile(path):
            errors.append(f"{iid}: series file missing: {rel}")
        else:
            digest, size = sha256_of(path)
            if digest != e["series_sha256"] or size != e.get("series_bytes"):
                errors.append(
                    f"{iid}: ANOMALY series file changed vs manifest "
                    f"({rel}: sha256 {digest[:12]}.../{size} B, "
                    f"manifest {e['series_sha256'][:12]}.../"
                    f"{e.get('series_bytes')} B) -- unrecorded "
                    "revision or corruption; quarantine and review, "
                    "do not just regenerate")
            if rel in staged and staged[rel].get("sha256") != digest:
                errors.append(f"{iid}: series sha256 differs from "
                              "data/manifest.json")
            try:
                with open(path, encoding="utf-8") as fh:
                    series = json.load(fh)
                if isinstance(series, dict) and \
                        series.get("id") not in (None, iid):
                    errors.append(f"{iid}: series file id "
                                  f"{series.get('id')!r} mismatch")
            except (OSError, ValueError) as exc:
                errors.append(f"{iid}: series file does not parse: {exc}")

    stats = {
        "indicators": len(entries),
        "with_source_urls": sum(bool(e.get("source_urls"))
                                for e in entries),
        "without_source_urls": sum(not e.get("source_urls")
                                   for e in entries),
        "unique_source_urls": len({u for e in entries
                                   for u in e.get("source_urls") or []}),
        "publisher_unknown": sum(e.get("publisher") == "unknown"
                                 for e in entries),
        "last_checked_null": sum(e.get("last_checked") is None
                                 for e in entries),
        "by_expected_frequency": dict(sorted(collections.Counter(
            e.get("expected_frequency") for e in entries).items())),
        "by_retrieval_method": dict(sorted(collections.Counter(
            e.get("retrieval_method") for e in entries).items())),
    }
    counts = manifest.get("counts") or {}
    for key in ("indicators", "with_source_urls",
                "without_source_urls", "unique_source_urls",
                "publisher_unknown"):
        if counts.get(key) != stats[key]:
            errors.append(f"manifest counts.{key}={counts.get(key)} "
                          f"!= recomputed {stats[key]}")
    return errors, warnings, stats


def probe(url, timeout):
    """HEAD, then ranged GET if HEAD is refused. Read-only; the GET
    reads at most one byte and stores nothing."""
    headers = {"User-Agent": "OchiqEcoAtlas-source-check/1 "
                             "(read-only availability check)"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method,
                                     headers=dict(headers))
        if method == "GET":
            req.add_header("Range", "bytes=0-0")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if method == "GET":
                    resp.read(1)
                return {"url": url, "method": method,
                        "status": resp.status, "final_url": resp.geturl(),
                        "content_type": resp.headers.get("Content-Type"),
                        "content_length": resp.headers.get("Content-Length"),
                        "etag": resp.headers.get("ETag"),
                        "last_modified": resp.headers.get("Last-Modified")}
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405, 501):
                continue  # some hosts refuse HEAD; try ranged GET
            return {"url": url, "method": method, "status": exc.code,
                    "final_url": exc.geturl(),
                    "content_type": exc.headers.get("Content-Type")
                    if exc.headers else None,
                    "content_length": None, "etag": None,
                    "last_modified": None}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if method == "HEAD":
                continue
            return {"url": url, "method": method, "status": None,
                    "error": str(getattr(exc, "reason", exc))}
    return {"url": url, "method": "HEAD", "status": None,
            "error": "unreachable"}


def check_online(entries, timeout):
    """Return (failures, warnings, results) over unique URLs."""
    by_url = collections.defaultdict(list)
    for e in entries:
        for url in e.get("source_urls") or []:
            by_url[url].append(e["id"])
    failures, warnings, results = [], [], []
    for url in sorted(by_url):
        result = probe(url, timeout)
        result["indicators"] = by_url[url]
        results.append(result)
        status = result.get("status")
        label = f"{url} ({', '.join(by_url[url])})"
        if status is not None and 200 <= status < 400:
            if result.get("final_url") not in (None, url):
                warnings.append(f"{label}: redirects to "
                                f"{result['final_url']} -- record the "
                                "new canonical URL after review")
        elif status in (403, 429):
            warnings.append(f"{label}: HTTP {status} -- may be bot/"
                            "rate limiting, not proof the source is "
                            "gone; manual review, do not retry in a "
                            "loop")
        elif status in (404, 410):
            failures.append(f"{label}: HTTP {status} -- source URL "
                            "gone; last known good retained, find the "
                            "successor location manually")
        elif status is None:
            failures.append(f"{label}: unreachable "
                            f"({result.get('error')})")
        else:
            failures.append(f"{label}: HTTP {status}")
    return failures, warnings, results


def main(argv=None):
    ap = Parser(description="Read-only EcoAtlas source check "
                            "(see module docstring for exit codes)")
    ap.add_argument("--offline", action="store_true",
                    help="no network: schema/checksum/coverage only")
    ap.add_argument("--timeout", type=float, default=15.0,
                    help="per-URL timeout seconds (default 15)")
    ap.add_argument("--manifest", default=os.path.join(
        ROOT, "data/source_manifest.json"))
    ap.add_argument("--registry", default=os.path.join(
        ROOT, "data/registry.json"))
    ap.add_argument("--json", action="store_true",
                    help="machine-readable report on stdout")
    args = ap.parse_args(argv)
    if args.timeout <= 0:
        ap.error("--timeout must be positive")

    try:
        with open(args.manifest, encoding="utf-8") as fh:
            manifest = json.load(fh)
        with open(args.registry, encoding="utf-8") as fh:
            registry = json.load(fh)
        staged = {}
        data_manifest = os.path.join(ROOT, "data/manifest.json")
        if os.path.isfile(data_manifest):
            with open(data_manifest, encoding="utf-8") as fh:
                staged = {f["path"]: f for f in json.load(fh)["files"]}
    except (OSError, ValueError) as exc:
        print(f"::error::cannot read inputs: {exc}", file=sys.stderr)
        return 1

    errors, warnings, stats = validate_offline(manifest, registry,
                                               staged)
    online_failures, online_warnings, results = [], [], []
    if not args.offline and not errors:
        online_failures, online_warnings, results = check_online(
            manifest["indicators"], args.timeout)
    elif not args.offline and errors:
        warnings.append("online check skipped: fix local validation "
                        "errors first")

    report = {"mode": "offline" if args.offline else "online",
              "stats": stats, "errors": errors,
              "warnings": warnings + online_warnings,
              "online_failures": online_failures,
              "url_results": results,
              "writes_performed": False}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print(f"source check ({report['mode']}): "
              f"{stats.get('indicators')} indicators, "
              f"{stats.get('unique_source_urls')} unique URLs, "
              f"{stats.get('without_source_urls')} without URL, "
              f"{stats.get('publisher_unknown')} publisher unknown, "
              f"last_checked null for "
              f"{stats.get('last_checked_null')}")
        print(f"  frequencies {stats.get('by_expected_frequency')}")
        print(f"  retrieval   {stats.get('by_retrieval_method')}")
        for w in report["warnings"]:
            print(f"  warning: {w}")
        for e in errors:
            print(f"  ERROR: {e}")
        for f in online_failures:
            print(f"  UNAVAILABLE: {f}")
        for r in results:
            print(f"  {r.get('status')} {r['method']} {r['url']}"
                  + (f" etag={r['etag']}" if r.get("etag") else "")
                  + (f" last-modified={r['last_modified']}"
                     if r.get("last_modified") else ""))
        print("  no files written; last known good retained")
    if errors:
        return 1
    if online_failures:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
