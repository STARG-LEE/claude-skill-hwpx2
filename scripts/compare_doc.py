# -*- coding: utf-8 -*-
"""Compare Korean documents — two modes (both Hancom-free):

  1) 신구대조 / content diff between two files (any of .hwp/.hwpx/.pdf, even mixed):
        python scripts/compare_doc.py <old> <new>
     Extracts both to text and prints a unified diff + added/removed line counts.

  2) 교정추적 / track-changes inside ONE revised .hwpx ("뭐가 고쳐졌는지"):
        python scripts/compare_doc.py --changes <revised.hwpx>
     Uses the STARG-LEE hwpx engine's read_changes (insertions/deletions, authors).

Why two modes: "비교"는 두 가지 뜻이 있다 — (A) 서로 다른 두 파일의 차이(신구대조), (B) 한 파일 안에
박제된 교정추적(변경 이력). 둘 다 자주 필요하므로 한 도구에서 모두 처리한다.
"""
import argparse, os, sys, io, difflib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _env


def content_diff(old, new, context):
    import read_any
    a = read_any.extract(old, "text").splitlines()
    b = read_any.extract(new, "text").splitlines()
    # normalize blank-heavy extracts
    a = [x.rstrip() for x in a if x.strip()]
    b = [x.rstrip() for x in b if x.strip()]
    diff = list(difflib.unified_diff(a, b, fromfile=os.path.basename(old),
                                     tofile=os.path.basename(new), lineterm="", n=context))
    added = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
    removed = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
    print(f"[compare] {os.path.basename(old)} → {os.path.basename(new)} : +{added} / -{removed} 줄")
    if not diff:
        print("(내용 차이 없음)")
        return
    print("-" * 60)
    print("\n".join(diff))


def track_changes(revised):
    sk = _env.find_starg_read()
    if not sk:
        sys.exit("교정추적은 STARG-LEE hwpx 스킬(~/.claude/skills/hwpx)이 필요합니다. "
                 "HWPX_SKILL_DIR로 경로 지정 가능.")
    sys.path.insert(0, sk)
    import hwpx_read
    ch = hwpx_read.read_changes(revised)
    changes = ch.get("changes", []) if isinstance(ch, dict) else []
    authors = ch.get("authors", []) if isinstance(ch, dict) else []
    print(f"[track-changes] {os.path.basename(revised)} : 변경 {len(changes)}건"
          + (f" | 작성자 {authors}" if authors else ""))
    if not changes:
        print("(교정추적 변경 없음 — 깨끗한 최종본이거나 변경이력 미포함)")
        return
    for i, c in enumerate(changes[:200], 1):
        if isinstance(c, dict):
            kind = c.get("type") or c.get("kind") or "?"
            text = (c.get("text") or "").replace("\n", " ")[:80]
            print(f"  {i:>3}. [{kind}] {text}")
        else:
            print(f"  {i:>3}. {str(c)[:90]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("old", nargs="?")
    ap.add_argument("new", nargs="?")
    ap.add_argument("--changes", metavar="REVISED.hwpx", help="single-file track-changes mode")
    ap.add_argument("-c", "--context", type=int, default=2)
    a = ap.parse_args()

    if a.changes:
        track_changes(a.changes)
    elif a.old and a.new:
        content_diff(a.old, a.new, a.context)
    else:
        ap.error("두 파일(<old> <new>) 또는 --changes <파일> 중 하나를 지정하세요.")


if __name__ == "__main__":
    main()
