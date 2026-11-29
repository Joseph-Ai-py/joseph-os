# 시스템 상세 설계

## 정보 구조
- `/`, `/about/`, `/projects/`, `/projects/{id}/`, `/lab/`, `/lab/clustering/`, `/store/`, `/store/{id}/`, `/contact/`
- INSIGHTS, SYSTEM은 이후 버전. 모든 경로는 상대 링크로 생성되어 정적 호스팅 및 하위 디렉터리에 대응하도록 설계했다.

## 구조
`content.json → Node.js build.mjs (검증, 이스케이프, 페이지 생성) → dist/ → 정적 호스팅 → 방문자 브라우저`

공통 템플릿: header/nav, footer, page heading, project card, product card, SVG visual. 브라우저 기능은 app.js(테마/메뉴/필터), lab.js(K-Means)로 분리. 네트워크 API 호출과 서버 저장소 없음. 테마만 localStorage 사용(실제 origin에서 저장 지속 검증 필요).

## 데이터 스키마
Profile: brand, tagline, github, bio. Project: id, title, category, status, featured?, visual, description, detail, tags[], repo?, demo?, lab?. Product: id, title, status, subtitle, description, features[], price|null, purchaseUrl|null, visual. 프로젝트/상품 ID 고유, 외부 링크 HTTPS, 동적 텍스트 HTML 이스케이프.

## K-Means
150개 합성 데이터, 3 패턴(3개 군집, 동심원, 무작위), K=2~6. 초기 중심은 데이터에서 선택하며 최근접 중심에 할당 후 평균으로 이동. 빈 군집의 중심은 유지. 중심 이동량/레이블 변경을 기준으로 종료(최대 100단계). 교육용 소형 데모로 기존 전체 알고리즘 실험실과 별개. 알고리즘 수치 정확성에 대한 독립 기준 데이터 검증은 추가 필요.
