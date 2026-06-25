# -*- coding: utf-8 -*-
"""Universal Korean-document reader: .hwp / .hwpx / .pdf  ->  Markdown (tables kept).

Usage:
    python scripts/read_any.py <input> [-o out.md] [--format markdown|text]

Why per-format routing: each format has a "best" extractor that keeps tables
intact (tables are where Korean forms carry their real content, so a reader that
flattens them is nearly useless here). We pick that tool first and fall back
gracefully so the command still returns something useful if a tool is missing.
  - .hwpx -> python-hwpx export_markdown (pure Python, faithful tables)
  - .hwp  -> kordoc (Node, markdown w/ tables) -> STARG-LEE hwpx_read -> pyhwp
  - .pdf  -> pdftotext -enc UTF-8 (Korean-safe) -> PyMuPDF
"""
import argparse, os, subprocess, sys, io
# NOTE: do NOT rewrap sys.stdout at import time — other scripts import this module,
# and re-wrapping a second time closes the shared stdout buffer. Reconfigure only
# when run as a script (see main()).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _env


def read_hwpx(path, fmt):
    from hwpx.document import HwpxDocument
    from hwpx.tools.exporter import export_markdown, export_text
    d = HwpxDocument.open(path)
    return (export_text(d) if fmt == "text" else export_markdown(d)), "python-hwpx"


def read_hwp(path, fmt):
    errors = []
    # 1) kordoc — production-grade, markdown with table structure
    kd = _env.find_kordoc()
    if kd:
        try:
            r = subprocess.run([kd, "parse", path], capture_output=True, timeout=180)
            out = r.stdout.decode("utf-8", "replace")
            if out.strip():
                return out, "kordoc"
            errors.append("kordoc: empty output")
        except Exception as e:
            errors.append(f"kordoc: {e}")
    # 2) STARG-LEE hwpx skill — pure-python, table text preserved
    sk = _env.find_starg_read()
    if sk:
        try:
            sys.path.insert(0, sk)
            import hwpx_read
            return hwpx_read.extract_text(path), "starg-hwpx_read"
        except Exception as e:
            errors.append(f"starg: {e}")
    # 3) pyhwp — last resort (drops table cell text, but better than nothing)
    try:
        from hwp5.xmlmodel import Hwp5File
        from hwp5.hwp5txt import TextTransform
        buf = io.BytesIO()
        TextTransform().transform_hwp5_to_text(Hwp5File(path), buf)
        return buf.getvalue().decode("utf-8", "replace"), "pyhwp(no-tables)"
    except Exception as e:
        errors.append(f"pyhwp: {e}")
    raise RuntimeError("no .hwp reader succeeded: " + " | ".join(errors))


def read_pdf(path, fmt):
    pt = _env.find_pdftotext()
    if pt:
        try:
            r = subprocess.run([pt, "-enc", "UTF-8", path, "-"], capture_output=True, timeout=180)
            out = r.stdout.decode("utf-8", "replace")
            if out.strip():
                return out, "pdftotext"
        except Exception:
            pass
    import fitz
    doc = fitz.open(path)
    return "\n".join(p.get_text() for p in doc), "PyMuPDF"


def extract(path, fmt="markdown"):
    """Public helper: return extracted text for any supported format (used by other scripts)."""
    ext = os.path.splitext(path)[1].lower()
    reader = {".hwpx": read_hwpx, ".hwp": read_hwp, ".pdf": read_pdf}.get(ext)
    if not reader:
        raise ValueError(f"unsupported extension: {ext}")
    text, _tool = reader(path, fmt)
    return text


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--output")
    ap.add_argument("--format", choices=["markdown", "text"], default="markdown")
    a = ap.parse_args()

    ext = os.path.splitext(a.input)[1].lower()
    reader = {".hwpx": read_hwpx, ".hwp": read_hwp, ".pdf": read_pdf}.get(ext)
    if not reader:
        sys.exit(f"unsupported extension: {ext} (supported: .hwp .hwpx .pdf)")

    text, tool = reader(a.input, a.format)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"[read_any] {ext} via {tool}: {len(text)} chars -> {a.output}")
    else:
        sys.stdout.write(text)
        sys.stderr.write(f"\n[read_any] {ext} via {tool}: {len(text)} chars\n")


if __name__ == "__main__":
    main()
