# -*- coding: utf-8 -*-
"""Validate a generated/edited .hwpx by re-opening it the way a reader would.

Why: a freshly written .hwpx can be a valid zip yet still be broken for a real
reader (missing version.xml, bad section refs, empty linesegarray so text won't
render). Re-parsing with python-hwpx and reporting paragraph/table/section counts
catches the common failures before the file ever reaches Hangul/한컴 or a reviewer.

Usage:  python scripts/validate_hwpx.py <file.hwpx>
Exit code 0 = looks good, 1 = problem. Prints a short structured report.
"""
import sys, io, os, re, zipfile, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

def main():
    if len(sys.argv) < 2:
        sys.exit("usage: validate_hwpx.py <file.hwpx>")
    f = sys.argv[1]
    report = {"file": os.path.basename(f), "ok": True, "problems": []}

    # zip-level structure
    try:
        with zipfile.ZipFile(f) as z:
            names = z.namelist()
            sects = [n for n in names if re.search(r"section\d+\.xml$", n)]
            report["sections"] = len(sects)
            tables = 0
            chars = 0
            for s in sects:
                xml = z.read(s).decode("utf-8", "replace")
                tables += xml.count("<hp:tbl ")
                chars += len(re.sub(r"<[^>]+>", "", xml))
            report["tables"] = tables
            report["text_chars_raw"] = chars
            if not sects:
                report["ok"] = False; report["problems"].append("no section*.xml found")
            if "Contents/header.xml" not in names and not any("header.xml" in n for n in names):
                report["problems"].append("header.xml missing (styles may break)")
    except zipfile.BadZipFile:
        report["ok"] = False; report["problems"].append("not a valid zip/hwpx")
        print(json.dumps(report, ensure_ascii=False, indent=2)); sys.exit(1)

    # reader-level round-trip.
    # IMPORTANT: HwpxDocument.paragraphs skips text inside table cells, so on
    # table-heavy Korean forms it wildly undercounts (a full form can look "almost
    # empty"). Use export_text, which walks tables too, as the real content measure.
    try:
        from hwpx.document import HwpxDocument
        from hwpx.tools.exporter import export_text
        d = HwpxDocument.open(f)
        body_ps = [p.text for p in d.paragraphs if p.text]   # non-table paragraphs only
        full_text = export_text(d)                            # includes table cells
        report["paragraphs_with_text"] = len(body_ps)
        report["body_text_chars"] = sum(len(x) for x in body_ps)
        report["reader_text_chars"] = len(full_text)          # tables + body
        if report["reader_text_chars"] == 0:
            report["ok"] = False
            report["problems"].append("reader extracted 0 chars (linesegarray/baking issue?)")
        report["sample"] = [s for s in full_text.splitlines() if s.strip()][:6]
    except Exception as e:
        report["ok"] = False; report["problems"].append(f"python-hwpx open failed: {e}")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["ok"] else 1)

if __name__ == "__main__":
    main()
