# Wade Skills

[Claude Code](https://docs.claude.com/en/docs/claude-code)에서 바로 쓸 수 있는 **Agent Skills 모음**입니다.
직접 만든 스킬을 하나씩 추가해 나가는 개인 스킬 레지스트리예요. 누구나 클론해서 자신의 Claude Code 환경에 설치하고 사용할 수 있습니다.

---

## 📦 스킬 목록

| 스킬 | 설명 | 호출 |
| --- | --- | --- |
| [`html-report`](./html-report) | 외부 보고용/내부 전달용 **단일 파일 HTML 보고서**를 일관된 에디토리얼 디자인 시스템(Editorial Ivory)으로 생성. 디자인 토큰·타이포그래피·목차 점프 내비게이션·인쇄 대응 내장 | `/html-report` |

> 스킬이 추가될 때마다 이 표가 갱신됩니다.

---

## 🧩 Claude Code 스킬이란?

**스킬(Agent Skill)** 은 `SKILL.md` 파일 하나(+선택적 보조 파일)로 구성된, Claude Code에 주입하는 전문 지침 패키지입니다.
`SKILL.md`의 `description`에 적힌 트리거 조건에 맞는 요청이 들어오면 Claude가 **자동으로** 해당 지침을 불러와 따르고, 사용자가 `/스킬이름` 으로 **직접 호출**할 수도 있습니다.

스킬 한 개의 구조는 다음과 같습니다:

```
html-report/
├── SKILL.md            # 메타데이터(frontmatter) + 지침 본문
└── assets/             # (선택) 템플릿·스크립트 등 보조 파일
    └── template.html
```

`SKILL.md` 상단에는 이런 frontmatter가 있습니다:

```yaml
---
name: html-report
description: 어떤 요청에서 이 스킬이 발동하는지 — Claude가 이걸 읽고 자동 호출 여부를 판단합니다.
---
```

---

## 🚀 설치 방법

스킬은 설치 위치에 따라 적용 범위가 달라집니다.

| 위치 | 경로 | 적용 범위 |
| --- | --- | --- |
| **개인(Personal)** | `~/.claude/skills/<스킬이름>/` | 내 모든 프로젝트에서 사용 |
| **프로젝트(Project)** | `<프로젝트>/.claude/skills/<스킬이름>/` | 해당 프로젝트(팀 공유 가능) |

> 핵심 규칙: **스킬 폴더 통째로** 위 경로에 두면 됩니다. 즉 `~/.claude/skills/html-report/SKILL.md` 형태가 되어야 합니다.

### 방법 A — 레포 전체를 클론해서 원하는 스킬만 복사 (권장)

```bash
# 1. 레포 클론
git clone https://github.com/hgkim215/Wade-Skills.git

# 2. 원하는 스킬을 개인 스킬 폴더로 복사
mkdir -p ~/.claude/skills
cp -R Wade-Skills/html-report ~/.claude/skills/

# (프로젝트에만 적용하려면)
mkdir -p .claude/skills
cp -R Wade-Skills/html-report .claude/skills/
```

### 방법 B — 특정 스킬 하나만 sparse-checkout

레포가 커진 뒤 스킬 하나만 받고 싶을 때:

```bash
git clone --no-checkout --depth 1 https://github.com/hgkim215/Wade-Skills.git
cd Wade-Skills
git sparse-checkout init --cone
git sparse-checkout set html-report
git checkout
cp -R html-report ~/.claude/skills/
```

### 방법 C — 최신 상태로 동기화 유지

레포를 `~/.claude/skills` 바깥에 클론해 두고, 업데이트가 있을 때 `git pull` 후 다시 복사하면 됩니다.
(심볼릭 링크로 연결해도 됩니다: `ln -s "$(pwd)/Wade-Skills/html-report" ~/.claude/skills/html-report`)

### 설치 확인

Claude Code를 (재)시작한 뒤, 프롬프트에서 다음을 입력해 스킬이 잡히는지 확인합니다:

```
/html-report
```

목록에 보이거나 자동완성되면 설치 성공입니다.

---

## 💬 사용 방법

설치 후 두 가지 방식으로 동작합니다.

**1. 자동 호출 (Auto-trigger)**
스킬의 `description`에 맞는 요청을 평소처럼 하면 Claude가 알아서 스킬을 적용합니다.

```
이번 스프린트 회고를 HTML 보고서로 정리해줘
```

**2. 직접 호출 (Slash command)**
명시적으로 스킬을 지정하려면 슬래시 명령으로 호출합니다.

```
/html-report 지난주 배포 결과를 보고서로 만들어줘
```

---

## 📄 html-report 스킬 상세

외부 이해관계자 보고 또는 내부 정보 전달용 **단일 `.html` 파일**을 생성합니다.

- **Zero-dependency** — CDN·웹폰트·빌드 단계 없이 하나의 HTML 파일에 CSS/JS 내장. 오프라인에서 그대로 열림
- **Editorial Ivory 디자인 시스템** — 따뜻한 Ivory 배경 + 차분한 Slate, 제목은 Serif·본문은 Sans 타이포그래피
- **목차 클릭 점프 내비게이션** — 소제목 2단계 중첩 목차, 스무스 스크롤, 현재 섹션 강조(스크롤 스파이), "맨 위로" 링크
- **컴포넌트** — 지표 그리드, 데이터 테이블, 상태 배지, 콜아웃, 접기/펼치기 아코디언, Inline SVG 차트·다이어그램
- **인쇄/PDF 대응** — `@media print`로 아코디언 강제 펼침·페이지 나눔 방지

`assets/template.html`을 골격으로 콘텐츠만 채워 넣는 방식이라 결과물의 디자인이 항상 일관됩니다.

**사용 예:**
```
/html-report API 게이트웨이 주간 운영 리포트를 만들어줘. 가용성, 트래픽, 장애 분석 포함해서.
```

---

## 🗂 레포 구조

```
Wade-Skills/
├── README.md
└── html-report/
    ├── SKILL.md
    └── assets/
        └── template.html
```

---

## 🛠 직접 스킬 추가하기 (레포 관리자용)

새 스킬을 추가하려면 최상위에 `스킬이름/SKILL.md` 폴더를 만들고, 위 [스킬 목록](#-스킬-목록) 표에 한 줄을 더하면 됩니다.

```bash
mkdir -p new-skill/assets
$EDITOR new-skill/SKILL.md     # name, description frontmatter 필수
git add new-skill README.md
git commit -m "feat: add new-skill"
git push
```

---

## 📜 라이선스

별도 명시가 없으면 자유롭게 사용·수정·재배포할 수 있습니다.
