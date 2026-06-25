# hangul-docs — 한글문서(HWP/HWPX) 통합 툴킷 Claude Skill

> 한컴오피스 없이 **한글문서(.hwp/.hwpx)와 PDF**를 읽고·분석하고·생성하고·검증하고·미리보는 Claude Code/Cowork 스킬.
> An end-to-end Claude skill for Korean **HWP/HWPX** documents — read, draft, generate, validate, and preview **without Hancom Office**.

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

## 무엇을 하나 / What it does

순수 오픈소스 도구(kordoc · python-hwpx · pyhwp · poppler · PyMuPDF · 헤드리스 Edge/Chrome)를 조합해
한글문서 작업을 **읽기 → 분석 → 작성·생성 → 검증 → 미리보기** 한 흐름으로 처리한다.

| 작업 | 명령 | 한컴 필요? |
| --- | --- | --- |
| **읽기/추출** (.hwp/.hwpx/.pdf → Markdown, 표 보존) | `python scripts/read_any.py <입력> -o out.md` | ❌ |
| **생성** (Markdown → HWPX, 공문서 서식) | `kordoc generate <md> -o out.hwpx --preset <서식>` | ❌ |
| **양식 채우기** (기존 hwpx 빈칸 치환) | `kordoc fill <양식.hwpx> -f '키=값' -o out.hwpx` | ❌ |
| **검증** (생성물 손상 사전점검) | `python scripts/validate_hwpx.py <out.hwpx>` | ❌ |
| **미리보기** (hwpx/md/html → PDF + 썸네일) | `python scripts/preview_doc.py <입력> -o out.pdf` | ❌ |
| **변환** (hwpx → docx / md / txt) | `python scripts/convert_doc.py <입력> --to docx` | ❌ |
| **비교·신구대조** (두 문서 차이) | `python scripts/compare_doc.py <old> <new>` | ❌ |
| **교정추적** (한 hwpx 변경내용) | `python scripts/compare_doc.py --changes <rev.hwpx>` | ❌ |
| **정밀편집·고급생성** (셀·체크박스·색·이미지) | [references/advanced.md](references/advanced.md) | ❌ |
| **최종 .hwp 저장 / hwp→hwpx 충실 변환 / 네이티브 PDF** | (한컴 COM 필요 — 범위 밖) | ✅ |

> 핵심 설계: 한글 양식은 **표(table) 안에 실제 내용**이 담긴다. 형식별로 표를 살리는 "최선의 도구"를 먼저 쓰고
> 없으면 자동 폴백하며, 생성물은 반드시 **재오픈 검증**으로 "열면 글자가 안 보이는" 손상을 막는다.

## 설치 / Installation

```bash
# 1) 스킬 설치 (Claude Code 사용자 스킬 디렉터리로 복사)
git clone https://github.com/STARG-LEE/claude-skill-hwpx2 ~/.claude/skills/hangul-docs

# 2) 외부 도구
npm install -g kordoc                                   # 읽기·생성·양식 (Node)
pip install python-hwpx pyhwp PyMuPDF lxml olefile markdown   # 검증·추출·미리보기 (Python)
#   poppler(pdftotext): PDF 추출 (Git for Windows에 포함되기도 함)
#   Microsoft Edge 또는 Chrome: PDF 미리보기 (대부분 기본 탑재)
```

설치 확인: `python ~/.claude/skills/hangul-docs/scripts/_env.py` (잡힌 도구를 출력, 없으면 `None`).
도구 경로는 환경변수로 덮어쓸 수 있다: `KORDOC`, `BROWSER_BIN`, `PDFTOTEXT`, `HWPX_SKILL_DIR`.

> **선택 의존성:** 교정추적(track-changes)과 정밀편집·고급생성([references/advanced.md](references/advanced.md))은
> [STARG-LEE/claude-skill-hwpx](https://github.com/STARG-LEE/claude-skill-hwpx) 엔진을 활용한다.
> `~/.claude/skills/hwpx`에 있으면 자동 사용(`HWPX_SKILL_DIR`로 경로 지정 가능). 없어도 나머지 기능은 모두 동작한다.

## 사용 예 / Usage

```bash
# 공고문 PDF 읽기
python scripts/read_any.py "공고문.pdf" -o 공고.md

# 회의 메모 → 회의록 HWPX → 검증 → PDF 미리보기
kordoc generate 회의록.md -o 회의록.hwpx --preset 회의록 --font myeongjo
python scripts/validate_hwpx.py 회의록.hwpx
python scripts/preview_doc.py 회의록.hwpx -o 회의록_미리보기.pdf
```

공문서 서식(`--preset`): `보고서` · `기안문` · `계획서` · `통지` · `회의록`.

## 품질 원칙 / Quality

생성 시 입력을 그대로 옮긴 "빈약한 골격"이 아니라, **바로 회람·제출 가능한 완성 문서**를 목표로 한다
(구조·맥락·후속조치를 채우되 사실은 지어내지 않고 모르는 값은 `〔작성 필요〕`로 표기). 자세한 지침은 [SKILL.md](SKILL.md) 참조.

## 한계 / Limitations

- **최종 `.hwp` 저장**과 한컴 고유 정밀 레이아웃·PDF 변환은 **한컴오피스(COM)**가 필요하다. 이 스킬은 그 전 단계까지(.hwpx 산출·검증·미리보기) 담당한다.
- 정부·기관 **공식 제출은 공고 첨부 원본 서식(.hwp)** 에 옮겨 확정해야 한다. 산출물은 *내용 골격*으로 쓰는 것을 전제로 한다.

## 기반 오픈소스 / Built on

[kordoc](https://github.com/chrisryugj/kordoc) · [python-hwpx](https://github.com/airmang/python-hwpx) · [pyhwp](https://github.com/mete0r/pyhwp) · [poppler](https://poppler.freedesktop.org/) · [PyMuPDF](https://github.com/pymupdf/PyMuPDF). 각 프로젝트에 감사드립니다.

## 라이선스 / License

Apache License 2.0 — [LICENSE](LICENSE) 참조.
