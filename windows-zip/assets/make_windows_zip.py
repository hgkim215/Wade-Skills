#!/usr/bin/env python3
"""make_windows_zip.py — Windows에서 한글/비-ASCII 파일명이 깨지지 않는 ZIP 생성.

문제: macOS 의 /usr/bin/zip(Info-ZIP)은 한글 파일명을 UTF-8 바이트로 저장하지만
ZIP 의 **UTF-8 플래그(EFS bit 0x800)를 켜지 않는다.** 그러면 Windows 기본 압축
해제기(탐색기)가 그 바이트를 시스템 코드페이지로 잘못 디코딩해 한글 폴더/파일명이
**모지바케(깨진 이름)** 로 풀린다(예: "(op ov 추가)" → "(op ov ßäÄßà...)").

해법: Python 의 zipfile 은 비-ASCII 이름에 **자동으로 UTF-8 플래그를 켠다.** 그래서
이 스크립트로 만들면 Windows 10/11 에서 한글 이름이 그대로 보인다.

사용:
  python3 make_windows_zip.py <src_dir> <out.zip> [--exclude PAT ...] [--all]

  - 최상위에 <src_dir> 폴더가 들어가게 압축한다(풀면 폴더 하나로 추출).
  - 기본으로 macOS 부산물(.DS_Store, ._*, __MACOSX)만 제외. 그 외 전부 포함.
  - --exclude 로 경로 부분일치 패턴 추가 제외(예: --exclude /output/ --exclude /.git/).
  - --all 은 기본 제외(.DS_Store 등)까지 포함해 정말 전부 압축.
  - 출력 zip 이 src 안에 있어도 자기 자신은 자동 제외. 심볼릭링크는 건너뛴다.

생성 후 자동 검증 리포트 출력: 무결성용 항목수 + UTF-8 플래그 누락 + Windows 금지문자
(: * ? " < > |) + 긴 경로(>240자).
"""
import argparse
import os
import sys
import zipfile

DEFAULT_EXCLUDES = [".DS_Store", "/._", "__MACOSX"]
ILLEGAL = set(':*?"<>|')  # Windows 파일명 금지문자 (경로구분 / 제외)


def excluded(rel, patterns):
    base = os.path.basename(rel)
    for p in patterns:
        if p == ".DS_Store" and base == ".DS_Store":
            return True
        if p == "/._" and base.startswith("._"):
            return True
        if p in rel:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--all", action="store_true", help="기본 제외(.DS_Store 등)도 포함")
    args = ap.parse_args()

    src = args.src.rstrip("/")
    out = os.path.abspath(args.out)
    if not os.path.isdir(src):
        sys.exit(f"ERROR: src 디렉터리 아님: {src}")
    patterns = list(args.exclude) + ([] if args.all else DEFAULT_EXCLUDES)
    parent = os.path.dirname(os.path.abspath(src)) or "."
    top = os.path.basename(os.path.abspath(src))

    if os.path.exists(out):
        os.remove(out)

    n_files = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, dirs, files in os.walk(os.path.join(parent, top)):
            rel_root = os.path.relpath(root, parent)
            # 빈 디렉터리도 보존(엔트리로 추가)
            if not files and not dirs and not excluded(rel_root, patterns):
                z.writestr(zipfile.ZipInfo(rel_root + "/"), b"")
            for f in files:
                p = os.path.join(root, f)
                rel = os.path.relpath(p, parent)
                if os.path.islink(p):
                    continue
                if os.path.abspath(p) == out:  # 자기 자신 제외
                    continue
                if excluded(rel, patterns):
                    continue
                z.write(p, rel)  # arcname=rel → 최상위 폴더 포함, Python이 UTF-8 플래그 설정
                n_files += 1

    # ── 검증 리포트 ──
    z = zipfile.ZipFile(out)
    infos = z.infolist()
    nonascii = [i for i in infos if any(ord(c) > 127 for c in i.filename)]
    noflag = [i.filename for i in nonascii if not (i.flag_bits & 0x800)]
    illegal = [i.filename for i in infos
               if any(c in ILLEGAL for c in i.filename.replace("/", ""))]
    longp = [i.filename for i in infos if len(i.filename) > 240]
    size_mb = os.path.getsize(out) / 1024 / 1024

    print(f"OK  {out}  ({size_mb:.0f}M, 파일 {n_files}개)")
    print(f"  비-ASCII(한글) 이름: {len(nonascii)} · UTF-8 플래그 누락: {len(noflag)} "
          f"{'✅' if not noflag else '❌ ' + str(noflag[:3])}")
    print(f"  Windows 금지문자 경로: {len(illegal)} "
          f"{'✅' if not illegal else '❌ ' + str(illegal[:3])}")
    print(f"  긴 경로(>240자): {len(longp)} "
          f"{'✅' if not longp else '⚠ ' + str(longp[:2])}")
    if noflag or illegal:
        sys.exit(1)


if __name__ == "__main__":
    main()
