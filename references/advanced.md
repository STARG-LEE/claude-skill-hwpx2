# 고급: 정밀 편집 · 고급 생성

`kordoc generate`(공문서 서식)와 `kordoc fill`(빈칸 치환)로 충분하지 않은 세밀한 작업을 위한 안내다.
이 영역은 **STARG-LEE `hwpx` 스킬**(`~/.claude/skills/hwpx`, 환경변수 `HWPX_SKILL_DIR`로 지정 가능)의
순수 파이썬 엔진을 직접 import 해서 쓴다. 한컴은 필요 없다(단 최종 저장 품질 보정용 baking·네이티브 PDF는 한컴 필요).

> 작업 폴더에서 `import` 하려면 STARG-LEE 스킬 경로를 `sys.path`에 넣는다:
> ```python
> import sys; sys.path.insert(0, r"C:\Users\<사용자>\.claude\skills\hwpx")
> ```

## A. 정밀 편집 — `hwpx_edit.HwpxEditor` (기존 hwpx 양식 수정)

특정 셀만 바꾸기, 체크박스 토글, 표 행 추가, 셀 여백·정렬 같은 "양식 채우기 그 이상"을 한다.

```python
import hwpx_edit
ed = hwpx_edit.HwpxEditor("양식.hwpx")
ed.replace_map({"{{과제명}}": "AI 통합돌봄", "{{금액}}": "5,000,000"})  # 플레이스홀더 일괄 치환
ed.set_cell(0, row=1, col=1, text="5,000,000")        # 표0의 (col=1,row=1) 셀만 교체 (빈 칸도 채움)
ed.check_option(0, row=2, col=6, checked=True)        # 체크박스 토글(✓ 글리프)
ed.append_table_row(0, ["운영비", "750,000"])          # 표0에 행 추가
ed.set_cell_margin(1, (540, 370))                     # 표1 셀 여백(답답한 양식 여백 보정)
ed.set_cell_valign(1, "CENTER")                       # 셀 세로정렬 TOP/CENTER/BOTTOM
ed.stretch_table(1, total_height_mm=120)              # 표를 세로로 늘이기
ed.save("작성본.hwpx")
```
편집 후에는 `python scripts/validate_hwpx.py 작성본.hwpx`로 검증한다.
> `.hwp` 양식은 먼저 hwpx가 필요하다(한컴 없이 충실 변환 불가). 한컴이 없으면 `read_any.py`로 내용을 읽어
> Markdown으로 재작성한 뒤 `kordoc generate`로 새로 만드는 편이 안전하다.

## B. 고급 생성 — `hwpxgen.HwpxDoc` (색·셀병합·이미지·머리말이 든 표)

Markdown→HWPX로는 표현 못 하는 **배경색 셀, 병합, 이미지, 머리말/꼬리말, 쪽번호, 가로 페이지** 등을 코드로 만든다.

```python
from hwpxgen import *
d = HwpxDoc("_seed.hwpx").page(landscape=False, margin_lr_mm=16)   # 가로면 landscape=True
navy = d.fill("1F3864"); green = d.fill("CFE9DA")                  # 셀 배경색
cw = [int(d.content_w*0.25), d.content_w-int(d.content_w*0.25)]
rows = [[ d.cell([("항목", CH_WHITE)], 0, 0, cw[0], bf=navy),
          d.cell([("값",  CH_CELL )], 1, 0, cw[1]) ]]
body  = d._para([("개요", CH_NORMAL)]) + d.table(rows, cw)
body += d.image("싸인.png", width_mm=40)                           # 인라인 이미지(BinData 임베드)
d.set_footer("꼬리말", page_number=True)
d.save("out.hwpx", "제목", body=body)
# 생성물은 반드시: python scripts/validate_hwpx.py out.hwpx   (그리고 한컴 있으면 baking 권장)
```
스타일 상수: `CH_TITLE/CH_H1/CH_H2/CH_NORMAL/CH_SMALL/CH_WHITE/CH_CELL`, `PA_CENTER/PA_LEFT`.
셀 병합은 `d.cell(..., colspan=N, rowspan=M)` + 가려지는 칸 생략. 임의 크기 글자는 `d.char_sz(base, pt, "RRGGBB", bold=True)`.

> 함정(자세한 건 STARG-LEE 스킬의 GUIDE.md): **baking 필수**(빈 linesegarray는 한글이 열 때 계산 — 안 하면 글자 안 보임),
> 색은 `#RRGGBB`, 재패키징은 파이썬 zipfile만. 한컴 없이 만든 raw hwpx는 한글이 "열 때" 레이아웃을 계산하므로 표시는 되지만,
> 인쇄·정밀 좌표가 필요하면 한컴에서 한 번 열어 저장(baking)한다.

## C. 한컴이 꼭 필요한 작업 (이 스킬 범위 밖)

- `.hwp` → `.hwpx` **충실** 변환 (서식·표 보존) — `hwpx_convert.hwp_to_hwpx` (한컴 COM)
- `.hwpx`/`.hwp` → **네이티브 PDF** (한컴 조판 그대로) — `hwpx_convert.to_pdf`
- baking(레이아웃 재계산 저장) — `hwpx_bake.py`
- 변경수락/거부가 적용된 원본·최종본 텍스트 — `hwpx_convert.accepted_text`

이들이 필요하면 한컴오피스가 설치된 PC에서 STARG-LEE `hwpx` 스킬로 수행한다. 한컴이 없으면:
내용 추출(`read_any.py`) → 재작성 → `kordoc generate` → `preview_doc.py`(PDF 미리보기) 경로로 대체한다.
