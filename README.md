# 결담 스페이스 포트폴리오 데모

쌍칼 웹 스튜디오가 인테리어·리모델링업체용 홈페이지 제작 역량을 보여 주기 위해 만든 반응형 정적 사이트입니다. `결담 스페이스(GYEOLDAM SPACE)`는 가상 브랜드이며, 이 프로젝트는 실제 고객사의 영업 사이트가 아닙니다. 화면에 등장하는 스타일, 작업 예시와 서비스 설명은 레이아웃을 보여 주기 위한 연습용 콘텐츠입니다.

공개 예정 주소: <https://ssangkalweb.github.io/ssangkal-interior-demo/>

## 주요 기능

- 외부 사진 없이 CSS와 인라인 SVG로 만든 거실 및 공간 도면 일러스트
- Escape 키와 바깥 영역 클릭을 지원하는 모바일 메뉴
- 방향키, Home, End 키로 조작할 수 있는 공간 스타일 탭
- 버튼과 `aria-expanded`를 사용한 접근 가능한 FAQ
- 현재 보고 있는 섹션의 메뉴 표시
- 한글 기본 양식이 URL 인코딩된 이메일 문의 링크
- 모바일 전용 하단 고정 문의 버튼과 iPhone safe-area 대응
- `prefers-reduced-motion` 사용자 설정 지원
- GitHub Actions 기반 자동 정적 품질검사

## 파일 구조

```text
.
├── .github/
│   ├── scripts/validate_static_site.py  # 표준 라이브러리 기반 검사
│   └── workflows/quality-checks.yml     # GitHub Actions 설정
├── .gitignore                           # 로컬 임시 파일 제외
├── .nojekyll                            # GitHub Pages 정적 파일 배포
├── 404.html                             # 독립형 오류 페이지
├── AGENTS.md                            # 프로젝트 작업 규칙
├── README.md                            # 프로젝트 안내
├── favicon.svg                          # 자체 제작 SVG 파비콘
├── index.html                           # 메인 페이지와 인라인 SVG
├── script.js                            # 메뉴, 탭, FAQ 동작
├── sitemap.xml                          # 공개 메인 주소
└── style.css                            # 전체 디자인과 반응형 스타일
```

## 로컬 실행 방법

패키지 설치는 필요하지 않습니다. 프로젝트 폴더에서 Python의 간단한 웹 서버를 실행합니다.

```bash
python -m http.server 8000
```

브라우저에서 <http://localhost:8000/>을 엽니다. 서버를 종료하려면 터미널에서 `Ctrl+C`를 누릅니다. `index.html`을 직접 열 수도 있지만, 실제 GitHub Pages와 비슷하게 확인하려면 로컬 서버 사용을 권장합니다.

## GitHub Pages 배포 방법

1. 변경 파일을 GitHub 저장소의 `main` 브랜치에 반영합니다.
2. GitHub 저장소의 **Settings → Pages**로 이동합니다.
3. **Build and deployment**의 Source에서 **Deploy from a branch**를 선택합니다.
4. Branch는 `main`, 폴더는 `/(root)`를 선택하고 저장합니다.
5. 배포가 완료되면 공개 예정 주소에서 페이지를 확인합니다.

저장소 이름이나 계정이 달라지면 `index.html`, `sitemap.xml`, `404.html`의 절대 공개 주소도 함께 바꿔야 합니다.

## 반응형 확인

브라우저 개발자 도구의 기기 모드에서 다음 화면 폭을 확인합니다.

- 360px, 390px, 400px, 430px: 모바일 카드 한 열, 메뉴, 고정 문의 버튼, 가로 스크롤 여부
- 768px: 태블릿 레이아웃과 터치 영역
- 1024px 이상: 데스크톱 메뉴, 2열 Hero, 프로젝트 카드 배열

## Lighthouse 확인 항목

Chrome 개발자 도구의 Lighthouse에서 모바일과 데스크톱을 각각 검사합니다.

- Performance: 이미지 대신 사용하는 SVG 크기와 렌더링 지연
- Accessibility: 색상 대비, 이름이 있는 버튼, 제목 순서, 포커스 이동
- Best Practices: 콘솔 오류, 안전한 링크와 올바른 문서 구성
- SEO: 제목, 설명, canonical, robots, 링크 탐색 가능 여부

점수는 브라우저 버전과 실행 환경에 따라 달라질 수 있으므로 숫자 자체보다 표시되는 개선 항목을 우선 확인합니다.

## 자동 품질검사 실행 방법

로컬에서 다음 명령을 순서대로 실행합니다.

```bash
node --check script.js
python .github/scripts/validate_static_site.py
git diff --check
```

GitHub에서는 `main` 브랜치 push, `main` 대상 pull request, 수동 실행 시 **Website Quality Checks** 워크플로가 JavaScript 문법과 정적 사이트 구성을 검사합니다.
