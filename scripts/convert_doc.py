# -*- coding: utf-8 -*-
"""Convert a Korean document to another editable format (no Hancom).

    python scripts/convert_doc.py <input> --to docx|md|txt [-o out]

Supported without Hancom:
  - .hwpx -> docx | md | txt
  - .hwp  -> md | txt   (content extraction; .hwp->.docx round-trips through content)
Needs Hancom (out of scope here): .hwp -> .hwpx (faithful), anything -> .pdf with native layout.
  For .hwp->.hwpx use Hancom/kordoc; for a viewable PDF use scripts/preview_doc.py instead.

Why a dedicated converter: people often need the *content* in Word/Markdown to keep editing
elsewhere. python-hwpx and the STARG-LEE hwpx engine both do this in pure Python; this picks
whichever is available and routes by target format.
"""
import argparse, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _env


def hwpx_to_docx(src, out):
    # Prefer STARG-LEE hwpx_convert.to_docx (python-docx, keeps tables); else build from markdown.
    sk = _env.find_starg_read()
    if sk:
        sys.path.insert(0, sk)
        try:
            import hwpx_convert
            hwpx_convert.to_docx(src)  # writes <src>.docx alongside source
            produced = os.path.splitext(src)[0] + ".docx"
            if produced != out and os.path.exists(produced):
                os.replace(produced, out)
            if os.path.exists(out):
                return "starg/hwpx_convert.to_docx"
        except Exception:
            pass
    # Fallback: python-hwpx markdown -> python-docx (basic structure)
    from hwpx.document import HwpxDocument
    from hwpx.tools.exporter import export_markdown
    import docx
    md = export_markdown(HwpxDocument.open(src))
    d = docx.Document()
    for line in md.splitlines():
        s = line.rstrip()
        if s.startswith("# "):
            d.add_heading(s[2:], level=1)
        elif s.startswith("## "):
            d.add_heading(s[3:], level=2)
        elif s.startswith("### "):
            d.add_heading(s[4:], level=3)
        else:
            d.add_paragraph(s)
    d.save(out)
    return "python-hwpx+python-docx (fallback)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--to", required=True, choices=["docx", "md", "txt"])
    ap.add_argument("-o", "--output")
    a = ap.parse_args()

    ext = os.path.splitext(a.input)[1].lower()
    out = a.output or os.path.splitext(a.input)[0] + "." + ("md" if a.to == "md" else a.to)

    if a.to in ("md", "txt"):
        import read_any
        text = read_any.extract(a.input, "text" if a.to == "txt" else "markdown")
        open(out, "w", encoding="utf-8").write(text)
        print(f"[convert] {ext} -> {a.to}: {len(text)} chars -> {out}")
        return

    # docx
    if ext != ".hwpx":
        sys.exit(f"--to docx supports .hwpx input. For {ext}, first extract content "
                 f"(read_any.py) or convert .hwp->.hwpx with Hancom.")
    tool = hwpx_to_docx(a.input, out)
    print(f"[convert] .hwpx -> docx via {tool} -> {out}")


if __name__ == "__main__":
    main()
