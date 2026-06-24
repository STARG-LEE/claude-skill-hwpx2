# -*- coding: utf-8 -*-
"""Make a human-viewable PDF (+PNG thumbnail) from a .hwpx, .md, or .html.

Why: without 한컴오피스 there is no native .hwpx renderer, so reviewers can't
"see" a generated document. This bridges that gap with tools every Windows box
already has: convert content to a styled HTML, then print it to PDF with a
headless Chromium-family browser (Edge/Chrome). A first-page PNG is rendered too
so the result can be eyeballed inline.

Usage:  python scripts/preview_doc.py <input.hwpx|.md|.html> [-o out.pdf]
"""
import argparse, os, subprocess, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _env

CSS = """body{font-family:'Malgun Gothic','맑은 고딕',sans-serif;max-width:900px;margin:32px auto;
padding:0 24px;line-height:1.6;color:#1a1a1a}
h1{font-size:1.5em;border-bottom:3px solid #1F3864;padding-bottom:8px}
h2{font-size:1.2em;color:#1F3864;margin-top:1.6em;border-left:5px solid #1F3864;padding-left:10px}
h3{font-size:1.05em;color:#244}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:.92em}
th,td{border:1px solid #aab;padding:6px 8px;text-align:left;vertical-align:top}
th{background:#1F3864;color:#fff} tr:nth-child(even) td{background:#f4f6fb}
code,pre{background:#f3f3f3;border-radius:4px;padding:2px 5px}
@media print{body{margin:0}}"""


def to_html_body(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".html":
        return open(path, encoding="utf-8").read()
    if ext == ".hwpx":
        from hwpx.document import HwpxDocument
        from hwpx.tools.exporter import export_html
        return export_html(HwpxDocument.open(path))
    if ext in (".md", ".markdown", ".txt"):
        md = open(path, encoding="utf-8").read()
        try:
            import markdown  # optional, nicer output
            return markdown.markdown(md, extensions=["tables", "fenced_code"])
        except Exception:
            return "<pre>" + md.replace("&", "&amp;").replace("<", "&lt;") + "</pre>"
    raise SystemExit(f"unsupported input for preview: {ext}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()

    base = os.path.splitext(a.input)[0]
    pdf = a.output or base + "_preview.pdf"
    html_path = base + "_preview.html"
    body = to_html_body(a.input)
    if "<html" not in body.lower():
        body = f"<!DOCTYPE html><html lang=ko><head><meta charset=utf-8><style>{CSS}</style></head><body>{body}</body></html>"
    open(html_path, "w", encoding="utf-8").write(body)

    browser = _env.find_browser()
    if not browser:
        print(f"[preview] HTML written: {html_path} (no browser found for PDF; open it manually)")
        return
    # Force a throwaway profile: otherwise headless print can attach to an already
    # running browser instance and silently produce no PDF. Try the newer headless
    # mode first, then fall back to the classic flag (older Edge/Chrome builds differ).
    import tempfile, time
    url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    if os.path.exists(pdf):
        os.remove(pdf)
    for headless in ("--headless=new", "--headless"):
        profile = tempfile.mkdtemp(prefix="hanguldocs_")
        try:
            subprocess.run([browser, headless, "--disable-gpu", "--no-first-run",
                            f"--user-data-dir={profile}", "--no-pdf-header-footer",
                            f"--print-to-pdf={pdf}", url],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        except Exception:
            pass
        # Edge's launcher process can exit before the headless worker finishes writing
        # the PDF (especially when other browser instances are already running), so
        # poll briefly for the file to appear rather than checking once immediately.
        for _ in range(20):
            if os.path.exists(pdf) and os.path.getsize(pdf) > 0:
                break
            time.sleep(0.5)
        if os.path.exists(pdf) and os.path.getsize(pdf) > 0:
            break
    if not (os.path.exists(pdf) and os.path.getsize(pdf) > 0):
        print(f"[preview] PDF failed (browser); HTML available for manual print: {html_path}"); return

    msg = f"[preview] PDF: {pdf}"
    try:
        import fitz
        doc = fitz.open(pdf)
        png = base + "_preview_p1.png"
        doc[0].get_pixmap(dpi=110).save(png)
        msg += f" | {doc.page_count} pages | thumbnail: {png}"
    except Exception:
        pass
    print(msg)


if __name__ == "__main__":
    main()
