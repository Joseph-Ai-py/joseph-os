# JOSEPH OS v2.2.0

레트로 OS형 포트폴리오 · 20개 이스터에그 · 일반 모드 · GitHub 공개 저장소 파일 탐색기. 기존 프로젝트 10개, 상품 2개, 21개 페이지 유지. 2026-11-29 통폐합 이후 공개 저장소 5개 스냅샷 포함.

## 개발/실행
Node.js 22 권장 (18 이상), Python 3.10 이상. 빌드는 npm 패키지 설치 불필요.

```sh
npm run build
npm run preview
# http://localhost:4173/
```

## 배포 선택 (둘 중 하나)
소스 ZIP을 풀어 신규 GitHub 저장소 `joseph-os`의 `main`에 올린다. `.github/workflows/site.yml` 및 숨김 파일도 포함. 현재 실제 원격 저장소 생성/배포는 수행하지 않았다.

### Cloudflare Pages 권장 (스토어 확장 고려)
1. Cloudflare Workers & Pages에서 Pages → Connect to Git → 저장소 연결. Production branch `main`.
2. Framework preset None, Build command `npm run build:cloudflare`, output `dist`, Node 22. 별도 DB·서버 없음.
3. GitHub 저장소 Settings → Secrets and variables → Actions → Variables에 `DEPLOY_TARGET=cloudflare`를 설정한다.
4. Actions의 예약 동기화는 6시간마다 공개 스냅샷 갱신 후 변경 시 main에 커밋한다. Git 통합이 변경을 감지해 빌드한다. 예약 빌드를 확실히 요청하려면 Cloudflare Pages의 Deploy hooks에서 main용 hook 생성, GitHub Actions secret `CLOUDFLARE_DEPLOY_HOOK`에 등록. hook 사용 시 Git 변경과 중복 빌드 가능. hook은 절대 공개하지 않는다.
5. 직접 업로드 방식이라면 루트용 deploy ZIP을 풀어 업로드한다. 직접 업로드만으로 자동 동기화/자동 배포가 활성화되는 것은 아니다.

### GitHub Pages (비상업 포트폴리오 용도)
1. Settings → Pages → Source: GitHub Actions.
2. Actions Variables `DEPLOY_TARGET=github-pages` 설정. 기존 워크플로의 workflow_dispatch로 실행. Pages 권한 및 환경 승인 필요 시 완료한다.
3. configure-pages의 base_path를 읽어 404 복귀 주소를 자동 설정한다. 기본 프로젝트 경로 `/joseph-os/` 배포 ZIP도 제공한다. 다른 저장소명/도메인은 `SITE_BASE_PATH=/다른이름/ npm run build` 또는 워크플로를 사용.
4. 상업 목적 사이트라면 GitHub Pages 이용 제한 확인 후 Cloudflare Pages 선택. 실제 판매 전 복무 규정 등 별도 확인.

## 자동 동기화/배포
- `npm run sync:repos`: GitHub 공개 REST API, 페이지네이션, 공개 여부·소유자·URL 검증, 원자적 파일 교체. 실패 시 오류로 종료하며 원본 유지.
- `npm run sync:repos -- --fallback`: 실패 시 저장된 스냅샷 사용(경고 출력). 성공하면 삭제/비공개 전환 저장소는 다음 빌드의 카탈로그에서 제거. 이전 공개 기록/캐시/깃 히스토리는 자동 삭제되지 않으므로 민감한 전환 시 수동으로 삭제 및 즉시 재배포 필요. 대표 프로젝트 원본도 별도 관리.
- `npm run build`: 현재 스냅샷으로 오프라인 빌드.
- `npm run build:cloudflare`: 동기화 후 루트 빌드, 실패 시 마지막 저장 목록 사용.
- GitHub Actions: main push, 수동 실행, 6시간마다 예약(UTC 00:17/06:17/12:17/18:17, KST 09:17/15:17/21:17/03:17). GitHub 예약 작업은 지연/중단될 수 있음. 예약/수동 실행은 변경된 snapshot을 main에 커밋하므로 Actions contents:write 및 브랜치 정책 허용 필요. 기본 설정에서 실제 Pages 배포는 opt-in 변수 설정 전 수행하지 않음. Cloudflare Git 통합은 별도 연결 필요.
- API 인증은 Actions의 제한된 GITHUB_TOKEN(서버 측)만 선택적으로 사용. 프런트엔드에 토큰 없음.

## 캐시 및 경로
CSS/JS/SVG 참조에 콘텐츠 SHA-256 기반 버전 쿼리 추가. Cloudflare `_headers`는 재검증, 저장소 JSON no-store 정책. GitHub Pages는 `_headers` 규칙을 적용하지 않으며 호스트의 캐시 정책 사용. 서비스워커 미사용(오래된 파일 고착 방지). 404 미니게임은 루트/하위 경로별 정확한 복귀 주소 사용. 실제 CDN 캐시 응답은 호스팅 후 확인 필요.

## QA
```sh
npm run test:unit   # API mock: pagination, privacy, errors, atomic fallback
npm run test:deploy # root + nested paths, references, cache hashes
npm run test:http   # actual local HTTP test
pip install -r tests/requirements.txt
python -m playwright install chromium
npm run test:live   # actual browser navigation & storage; CI push/manual
CHROMIUM_PATH=/usr/bin/chromium npm test # direct rendering full regression, fixture snapshot
```
`docs/QA_REPORT_V2.2.md`, `docs/qa-results.json`, `docs/UPLOAD_CLEANUP.md` 참고. 기존 QA 보고서는 통폐합 전 기록이며 원본 ZIP에 원시 로그가 보존되어 있습니다. 실제 호스팅, Actions 실행 및 정상 원격 API 응답은 미검증. 현재 브라우저 정책이 실제 URL 탐색을 차단하므로 live test는 제한됨.

## 데이터/파일
- `src/data/content.json`: 기존 포트폴리오/상품
- `src/data/repositories.json`: 공개 목록 스냅샷
- `src/os/`: OS 화면, 게임, 업적, LocalStorage
- `dist/repositories/*.repo.json`: 공개 저장소 메타데이터(소스코드 아님)
- `dist/build-info.json`: 버전, 배포 기준 경로, 공개 저장소 수, 스냅샷 일자
- `dist/404.html`: 잘못된 URL용 게임

업적은 브라우저 origin별 저장, 서로 다른 호스트에 자동 이동되지 않는다. 브라우저 저장이 차단되면 현재 페이지에서만 동작한다고 기록 화면에서 안내한다. 소스/배포 ZIP에는 실제 비공개 저장소 이름을 새로 수집하거나 삽입하지 않았다.
