---
name: windows-zip
description: macOS에서 폴더를 압축할 때 Windows에서 한글/비-ASCII 파일명이 깨지지 않게(UTF-8 플래그 보존) ZIP을 만드는 방법. 사용자가 "윈도우에서 열리게 압축", "압축해줘"(전달/핸드오프용), "zip 떠줘", "윈도우로 보낼 압축" 등을 요청하거나, 한글 폴더명이 든 폴더를 Windows 사용자에게 전달하려 압축할 때 사용한다.
---

# Windows 호환 ZIP 만들기 (한글 파일명 안 깨지게)

macOS에서 폴더를 압축해 Windows 사용자에게 줄 때, **한글/비-ASCII 파일·폴더명이 깨지는(모지바케)**
문제를 막는 방법. 핵심은 **ZIP의 UTF-8 파일명 플래그(EFS bit 0x800)를 켜는 것**이다.

## 왜 깨지나 (원인)

macOS 기본 `/usr/bin/zip`(Info-ZIP)은 한글 파일명을 UTF-8 바이트로 저장하지만 **UTF-8 플래그를
켜지 않는다.** 그러면 Windows 탐색기의 기본 압축 해제기가 그 바이트를 **시스템 코드페이지**(한국어
Windows면 CP949, 그 외 CP1252 등)로 잘못 디코딩한다 → `(op ov 추가)` 가 `(op ov ßäÄßà…)` 처럼 깨진다.

> ⚠️ **그래서 `zip -r out.zip folder` (macOS 기본)로 만들면 안 된다** — 한글 이름이 Windows에서 깨진다.
> `ditto`도 `__MACOSX` 부산물을 넣고 플래그 처리가 일정치 않다. **Python의 `zipfile`을 써라** —
> 비-ASCII 이름에 **자동으로 UTF-8 플래그를 켠다.**

## 방법 — 동봉 스크립트 사용 (권장)

[`assets/make_windows_zip.py`](assets/make_windows_zip.py)가 Python `zipfile`로 압축하고(=UTF-8 플래그
보존), 생성 후 **자동 검증 리포트**(플래그 누락·Windows 금지문자·긴 경로)까지 낸다.

```bash
# 기본: <src> 폴더를 통째로, macOS 부산물(.DS_Store 등)만 빼고 압축
python3 <이 스킬>/assets/make_windows_zip.py <src_dir> <out.zip>

# 예: 핸드오프용 전부 압축
python3 ~/.claude/skills/windows-zip/assets/make_windows_zip.py \
    /path/to/myproject /path/to/myproject.zip

# 무거운/불필요 항목 제외하고(빌드캐시·산출물 등)
python3 .../make_windows_zip.py ./proj proj.zip --exclude /output/ --exclude /.dart_tool/ --exclude /.git/

# 정말 전부(.DS_Store 부산물까지) 포함
python3 .../make_windows_zip.py ./proj proj.zip --all
```

- **최상위 폴더 포함**으로 압축한다(풀면 파일이 흩어지지 않고 `proj/` 폴더 하나로 추출 — Windows 친화).
- 출력 zip이 src 안에 있어도 **자기 자신은 자동 제외**, 심볼릭링크는 건너뛴다, 빈 디렉터리는 보존한다.
- 기본 제외 = macOS 순수 부산물(`.DS_Store`, `._*`, `__MACOSX`)뿐. 그 외는 전부 포함이 기본.
  무거운 것(`/output/`, `/.git/`, `/.dart_tool/`)을 뺄지는 **핸드오프 목적에 맞게 사용자에게 확인**하거나
  명시 지시에 따른다("전부 압축" → 제외 없이, `--all` 도 고려).

## 직접 짤 때 (스크립트 없이) — 핵심만

`zip`/`ditto` 금지. Python `zipfile`로, **`arcname`에 최상위 폴더를 포함**해서 쓴다:

```python
import os, zipfile
src, out = "proj", "proj.zip"
parent, top = os.path.dirname(os.path.abspath(src)) or ".", os.path.basename(os.path.abspath(src))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for root, dirs, files in os.walk(os.path.join(parent, top)):
        for f in files:
            p = os.path.join(root, f)
            if os.path.islink(p) or os.path.abspath(p) == os.path.abspath(out): continue
            z.write(p, os.path.relpath(p, parent))  # ← Python이 비-ASCII에 UTF-8 플래그 자동 설정
```

## 검증 (압축 후 반드시)

스크립트는 자동으로 내지만, 직접 짰다면 아래를 확인한다:

```bash
zip -T out.zip            # 무결성: "test of out.zip OK"
python3 -c "
import zipfile; z=zipfile.ZipFile('out.zip')
na=[i for i in z.infolist() if any(ord(c)>127 for c in i.filename)]
noflag=[i.filename for i in na if not (i.flag_bits & 0x800)]
print('비-ASCII', len(na), '| UTF-8 플래그 누락', len(noflag), '✅' if not noflag else '❌'+str(noflag[:3]))
"
```

- **UTF-8 플래그 누락 = 0** 이어야 한다(누락 있으면 Windows에서 그 이름이 깨짐). Python으로 만들면 0.
- **Windows 금지문자** `: * ? " < > |` 가 파일명에 있으면 Windows 추출이 실패/중단될 수 있다 → 있으면 사용자에게 알리고 해당 파일 rename 또는 제외.
- **경로 길이 260자 제한**: 추출 후 전체 경로가 260자를 넘으면 구형 Windows에서 실패. 깊은 트리면 경고.

## 체크리스트

- [ ] `zip`/`ditto` 아니라 **Python `zipfile`** 사용(UTF-8 플래그 자동)
- [ ] 최상위 폴더 포함(`arcname`에 폴더명) → 풀면 폴더 하나로
- [ ] `zip -T` 무결성 OK
- [ ] 비-ASCII 이름 **UTF-8 플래그 누락 0** (한글 폴더명 정상 디코딩 확인)
- [ ] Windows 금지문자·과긴 경로 점검, 있으면 사용자에게 고지
- [ ] 제외 범위(전부 vs 빌드캐시·산출물 제외)를 목적에 맞게 결정

## 최후 안내 (만일 대비)

UTF-8 플래그를 켜도 **아주 구형 Windows(7 등)** 기본 해제기는 가끔 UTF-8을 무시한다. 받는 분에게
**7-Zip으로 풀라고 안내**하면 인코딩이 100% 정상 처리된다(최신 Windows 10/11 탐색기는 플래그를 존중).
