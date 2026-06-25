---
name: hangul-docs
description: >-
  한컴오피스 없이 한글문서(.hwp/.hwpx)와 PDF를 읽고·분석하고·생성하고·검증하고·PDF로 미리보는 통합 툴킷.
  읽기는 .hwp/.hwpx/PDF에서 표를 보존한 Markdown 추출, 생성은 Markdown→HWPX(보고서·기안문·계획서·통지·회의록
  공문서 서식), 양식은 빈칸/플레이스홀더 채우기, 검증은 생성물 손상 사전점검, 미리보기는 HWPX/MD→HTML→PDF 렌더,
  변환은 hwpx→docx/md/txt, 비교는 두 문서 신구대조와 한 파일의 교정추적(변경내용), 그리고 셀·체크박스·표 행 등 정밀 편집과
  색·셀병합·이미지가 든 고급 표 생성까지. 사용자가 "hwp/hwpx 읽어줘·내용 추출", "한글파일/공문서로 만들어",
  "보고서·기안문·계획서·회의록을 hwpx로", "양식 빈칸 채워줘", "셀/체크박스 채워줘", "hwp를 markdown/word로",
  "두 문서 뭐가 바뀌었는지·신구대조", "교정추적 변경내용 봐줘", "연구개발계획서·제안서·공문 작성",
  "hwpx 미리보기/PDF로 변환", "한글문서 표 뽑아줘" 등 한글(HWP/HWPX) 문서를 다루는 작업을 요청하면
  한컴 설치 여부와 무관하게 이 스킬을 사용. NTIS·정부 R&D 공고문·RFP·연구개발계획서 작업에도 그대로 적용.
---

# 한글문서 통합 툴킷 (hangul-docs)

한컴오피스(아래아한글) 설치 없이 **한글문서(.hwp/.hwpx)와 PDF**를 다루는 end-to-end 워크플로우다.
순수 오픈소스 도구(kordoc, python-hwpx, pyhwp, poppler, PyMuPDF, 헤드리스 Edge/Chrome)를 조합해
**읽기 → 분석 → 작성/생성 → 검증 → 미리보기**를 한 번에 처리한다.

> 핵심 설계 이유: 한글 양식은 **표(table) 안에 실제 내용**이 담긴다. 그래서 표를 뭉개는 추출기는
> 사실상 쓸모가 없다. 이 스킬은 형식별로 표를 살리는 "최선의 도구"를 먼저 쓰고, 없으면 자동으로
> 대체 도구로 폴백한다. 생성물은 반드시 **재오픈 검증**을 거쳐 "열면 글자가 안 보이는" 흔한 손상을 막는다.

## 무엇을 할 수 있나 (작업 → 명령)

| 작업 | 명령 | 한컴 필요? |
| --- | --- | --- |
| **읽기/추출** (.hwp/.hwpx/.pdf → Markdown, 표 보존) | `python scripts/read_any.py <입력> -o out.md` | ❌ |
| **생성** (Markdown → HWPX, 공문서 서식) | `kordoc generate <md> -o out.hwpx --preset <서식>` | ❌ |
| **양식 채우기** (기존 hwpx 빈칸 치환) | `kordoc fill <양식.hwpx> -f '키=값,키=값' -o out.hwpx` | ❌ |
| **검증** (생성물 손상 사전점검) | `python scripts/validate_hwpx.py <out.hwpx>` | ❌ |
| **미리보기** (hwpx/md/html → PDF + 썸네일) | `python scripts/preview_doc.py <입력> -o out.pdf` | ❌ |
| **변환** (hwpx → docx / md / txt) | `python scripts/convert_doc.py <입력> --to docx` | ❌ |
| **비교·신구대조** (두 문서 차이) | `python scripts/compare_doc.py <old> <new>` | ❌ |
| **교정추적** (한 hwpx의 변경내용) | `python scripts/compare_doc.py --changes <rev.hwpx>` | ❌ |
| **정밀 편집** (셀 채우기·체크박스·표 행 추가) | → [references/advanced.md](references/advanced.md) | ❌ |
| **고급 생성** (색·셀병합·이미지·머리말) | → [references/advanced.md](references/advanced.md) | ❌ |
| **최종 .hwp 저장 / hwp→hwpx 충실 변환 / 네이티브 PDF** | (한컴 COM 필요 — 범위 밖) | ✅ |

## 표준 워크플로우

대부분의 한글문서 작업은 아래 흐름을 따른다. **전부 다 할 필요는 없고**, 요청에 맞는 단계만 골라 쓴다.

1. **읽기** — 받은 .hwp/.hwpx/PDF(공고문·RFP·기존 양식)를 `read_any.py`로 Markdown 추출해 내용·표·구조를 파악.
2. **분석/작성** — 추출한 구조를 보고 본문을 Markdown으로 작성하거나 편집. (표는 Markdown 표 또는 `<table>` HTML로.)
3. **생성** — `kordoc generate`로 Markdown을 공문서 서식 HWPX로 변환.
4. **검증** — `validate_hwpx.py`로 재오픈 점검. `ok:false`거나 `reader_text_chars:0`이면 생성 입력을 고쳐 재생성.
5. **미리보기** — `preview_doc.py`로 PDF·PNG를 만들어 사람이 눈으로 확인.

> 첫 작업 전 `python scripts/_env.py`를 한 번 실행하면 어떤 도구가 잡히는지 확인할 수 있다(없는 도구는 `None`).

## 품질 원칙 — 풍부하고 완성도 있는 문서 (가장 중요)

문서를 **생성·작성**할 때 가장 흔한 실패는 입력을 그대로 옮긴 "빈약한 골격"이다. 사용자가 회의 메모 몇 줄이나
PDF 요약을 요청하더라도, 결과물은 **그 자체로 바로 회람·제출 가능한 완성된 문서**여야 한다. 한글문서는 대개
공식 문서라, 받는 사람이 손대지 않고 쓸 수 있을 만큼 충실해야 가치가 있다. 다음을 지킨다:

- **구조를 갖춘다.** 제목 블록 → 개요 → 본문 섹션 → 결론/향후계획 순으로. 한 덩어리 나열을 피하고 머리글(`##`/`###`)과 표로 구획한다.
- **내용을 적절히 확장한다.** 입력의 핵심 사실은 보존하되 맥락·배경·세부를 채워 읽히는 문장/항목으로 풀어쓴다. **단, 사실을 지어내지 않는다** — 모르는 기관명·수치·날짜는 `〔작성 필요〕`로 표기해 사용자가 채우게 한다.
- **표를 실제로 채운다.** 표는 라벨과 값이 모두 있어야 의미가 있다. 라벨만 있거나 빈 표는 지양한다.
- **문서 종류의 관례를 따른다.** 회의록=[회의 개요 / 안건별 논의 / 결정사항 / 향후 일정], 보고서=[개요 / 현황 / 분석 / 결론·건의], 계획서=[배경·목적 / 목표 / 추진내용·일정 / 기대효과] 등 그 문서가 으레 갖는 섹션을 모두 둔다.
- **분량 감각.** 안건 한 줄 → 논의·근거·후속조치 2~4줄로, 요약 요청 → 핵심표와 섹션을 갖춘 1~2페이지 충실본으로. 사용자가 "짧게"라고 명시하지 않는 한 빈약하게 만들지 않는다.

**예시 — 회의 메모를 풍부한 회의록 한 안건으로:**
- 빈약(지양): `안건1: 웨어러블 3종 비교 후 2종 채택`
- 풍부(지향):
  ```markdown
  ### 안건 1. 일상데이터 수집 디바이스 선정
  - **논의 내용**: 후보 웨어러블 3종(A·B·C)의 센서 정확도·연속착용성·배터리·단가를 비교 검토
  - **결정**: 정확도와 연속착용성이 우수한 2종(A·B)을 실증 디바이스로 채택
  - **후속 조치**: 7월 말까지 발주(담당: ICT기관), 8월 파일럿 투입 전 캘리브레이션 완료
  ```

> 풍부함은 "말을 늘리는 것"이 아니라 **빠진 구조·맥락·후속조치를 채우는 것**이다. 작성 후 스스로 물어본다:
> "이 문서를 받은 사람이 추가 설명 없이 바로 쓸 수 있는가?" 아니라면 섹션·표·세부를 보강한다.

## 1. 읽기 / 추출 — `read_any.py`

```bash
python scripts/read_any.py "공고문.pdf"            -o 공고.md     # PDF (UTF-8, 한글 안전)
python scripts/read_any.py "기존양식.hwp"          -o 양식.md     # .hwp (표 구조 보존)
python scripts/read_any.py "수정본.hwpx" --format text          # 평문만 필요할 때
```

형식별 우선순위(자동): `.hwpx`→python-hwpx, `.hwp`→kordoc→STARG-LEE→pyhwp, `.pdf`→pdftotext→PyMuPDF.
출력 마지막 줄에 어떤 도구로 몇 자를 뽑았는지 표시된다. **표 내용이 비어 보이면**(예: `pyhwp(no-tables)`로 폴백)
kordoc가 설치됐는지 확인하라(`_env.py`).

## 2. 생성 — `kordoc generate` (공문서 서식)

Markdown을 한국 행정/연구 문서 서식의 HWPX로 만든다. 서식(`--preset`)을 골라 항목부호·여백·글꼴이 적용된다.

```bash
kordoc generate 본문.md -o 결과.hwpx --preset 계획서 --font myeongjo
```

- **서식 종류**: `보고서`(report) · `기안문`(official, 기본) · `계획서`(plan) · `통지`(notice) · `회의록`(minutes).
  연구개발계획서·사업계획서류는 `계획서`, 일반 보고서는 `보고서`가 자연스럽다.
- **글꼴**: `myeongjo`(함초롬바탕 계열) 또는 `gothic`(맑은 고딕). 공문서는 보통 명조.
- **서식 무시·범용 변환**: `--plain` 추가.
- **Markdown 작성 팁**: 제목은 `#`/`##`/`###`, 표는 Markdown 표(`| a | b |`) 또는 복잡한 병합은 `<table>...<tr><td>` HTML.
  표 안에 실제 데이터를 채워야 read/검증에서 내용이 잡힌다.

## 3. 양식 채우기 — `kordoc fill`

기존 hwpx 양식의 빈칸·라벨에 값을 넣는다(서식 보존).

```bash
# 주의: 이 버전의 kordoc fill은 채운 hwpx를 stdout으로 내보낸다 → 파일로 받으려면 리다이렉트.
kordoc fill 신청서.hwpx -f '성명=홍길동,전화=010-1234-5678,과제명=AI 통합돌봄' --silent > 작성본.hwpx
kordoc fill 신청서.hwpx --dry-run            # 먼저 채울 수 있는 필드(라벨) 목록만 확인
```

채운 뒤 `python scripts/read_any.py 작성본.hwpx --format text`로 값이 들어갔는지 확인한다.
원본이 `.hwp`라면 먼저 hwpx가 필요하다. 한컴이 없으면 `.hwp`→`.hwpx` 무손실 변환은 제한되므로,
이 경우 본문을 `read_any.py`로 읽어 Markdown으로 재작성 후 `kordoc generate`로 새로 만드는 편이 안전하다.

## 4. 검증 — `validate_hwpx.py`

```bash
python scripts/validate_hwpx.py 결과.hwpx     # JSON 리포트, 정상이면 exit 0
```

리포트의 `ok`, `sections`, `tables`, `paragraphs_with_text`, `reader_text_chars`를 본다.
`reader_text_chars`가 0이면 한글에서 **글자가 안 보이는** 상태일 수 있으니(빈 linesegarray 등) 생성 입력을 점검해 재생성한다.
**생성 직후에는 항상 검증을 권장** — 이 한 단계가 "열어보니 깨졌다"를 가장 많이 막아준다.

## 5. 미리보기 — `preview_doc.py`

```bash
python scripts/preview_doc.py 결과.hwpx -o 미리보기.pdf   # hwpx/md/html 모두 입력 가능
```

HWPX(또는 Markdown/HTML)를 스타일 적용된 HTML로 바꾼 뒤 헤드리스 브라우저로 PDF를 인쇄하고,
1페이지 PNG 썸네일도 만든다. 만든 PNG는 Read 도구로 열어 레이아웃을 눈으로 확인할 수 있다.
한컴의 정밀 조판과는 다르지만, 내용·표·구조 확인용으로 충분하다.

## 6. 변환 — `convert_doc.py` (hwpx → docx / md / txt)

생성·수령한 hwpx를 다른 편집 가능한 형식으로 옮긴다(한컴 불필요).

```bash
python scripts/convert_doc.py 보고서.hwpx --to docx -o 보고서.docx   # Word로 이어서 편집
python scripts/convert_doc.py 보고서.hwpx --to md                    # Markdown
python scripts/convert_doc.py 양식.hwp   --to txt                    # .hwp는 md/txt만(내용 추출)
```

`.hwp → .hwpx`의 **충실한** 변환과 네이티브 PDF는 한컴이 필요하다. `.hwp`의 *내용*만 옮길 때는 `read_any.py`로 추출 후 `kordoc generate`로 새로 만드는 경로를 쓴다.

## 7. 비교·교정추적 — `compare_doc.py`

"비교"는 두 뜻이다 — **(A) 서로 다른 두 파일의 차이(신구대조)**, **(B) 한 파일에 박제된 교정추적(변경이력)**. 둘 다 지원한다.

```bash
# (A) 신구대조 — 형식 혼합 가능(.hwp/.hwpx/.pdf), 내용 기준 unified diff + 가감 줄 수
python scripts/compare_doc.py 구버전.hwpx 신버전.hwpx

# (B) 교정추적 — 한 hwpx 안의 삽입/삭제 변경내용("뭐가 고쳐졌나")
python scripts/compare_doc.py --changes 검토본.hwpx
```

교정추적은 STARG-LEE `hwpx` 스킬을 활용한다(설치돼 있으면 자동, `HWPX_SKILL_DIR`로 지정 가능).

## 8. 정밀 편집 · 고급 생성 (필요 시) → references/advanced.md

`kordoc generate`(서식)·`kordoc fill`(빈칸)로 안 되는 **세밀한 작업** — 특정 셀만 교체, 체크박스 토글, 표 행 추가,
색·셀병합·이미지·머리말/꼬리말이 들어간 표 생성 — 은 **[references/advanced.md](references/advanced.md)** 에 정리했다.
이런 요청(예: "양식 3번 표 2행에 체크 표시", "배경색 넣은 표로 시간표 만들어")이 오면 그 파일을 읽고 따른다.

## 의존 도구 / 설치

스킬은 외부 도구를 감지해서 쓰며, 위치는 환경변수로 덮어쓸 수 있다(`KORDOC`, `BROWSER_BIN`, `PDFTOTEXT`, `HWPX_SKILL_DIR`).

- **Node + kordoc** (읽기·생성·양식): `npm install -g kordoc`
- **Python 패키지**: `pip install python-hwpx pyhwp PyMuPDF lxml olefile` (선택: `markdown`으로 더 깔끔한 MD 미리보기)
- **poppler `pdftotext`**: PDF 추출(Git for Windows에 포함되어 있기도 함)
- **헤드리스 브라우저**: Microsoft Edge 또는 Chrome (PDF 미리보기용, Windows 기본 탑재)
- **(선택) STARG-LEE `hwpx` 스킬**: `~/.claude/skills/hwpx` 에 있으면 .hwp 표 추출 폴백으로 자동 사용

## 한계 (정직하게)

- **`.hwp`로의 최종 저장**과 한컴 고유 정밀 레이아웃·PDF 변환은 **한컴오피스(COM)**가 있어야 한다. 이 스킬은 그 전 단계까지(.hwpx 산출·검증·미리보기) 책임진다.
- 정부·기관 **공식 제출은 공고 첨부 원본 서식(.hwp)** 에 옮겨 확정해야 한다. 이 스킬 산출물은 *내용 골격*으로 쓰고, 최종본은 한컴에서 마무리하는 것을 전제로 한다.
- `.hwp` 양식의 무손실 in-place 편집은 한컴 없이는 제한적 → "읽어서 Markdown으로 재작성 후 generate" 경로를 권장.
