# JOSEPH OS v2.2.0 — 배포 준비 QA

2026-11-29. 기존 콘텐츠 JSON 바이트 동일, 10개 프로젝트/2개 상품/21개 HTML 페이지 및 공개 카탈로그 21개 유지.

## 실제 실행 결과
- `npm run test:unit`: 6 PASS / 0 FAIL. API 응답 모의 테스트: 공개 필터, 페이지네이션 101개, 빈 정상 목록, 잘못된 URL/중복, 429/503/잘못된 응답, 원자적 갱신 및 fallback.
- `npm run test:deploy`: 3 PASS. `/`, `/joseph-os/`, `/custom/project/` 각각 299개 내부 참조, 63개 해시 참조, 임의의 중첩 404 복귀 및 21개 메타데이터 파일 일치.
- `npm test`: 29 PASS / 0 FAIL / 2 BLOCKED. Chromium 직접 HTML/CSS/JS 렌더링, 저장 어댑터를 사용한 20개 이스터에그와 81개 반응형 조합 회귀 테스트, 콘솔 오류 없음. 기존 프로세스 기반 HTTP 및 브라우저 URL 탐색 차단.
- `npm run test:http`: 2 PASS. 루트와 /joseph-os/에서 각각 53개 파일 HTTP 200 및 바이트 일치, 임의 중첩 경로 HTTP 404(총 106개 성공 응답 + 2개 정상 404). 호스팅 서비스 대신 동일 프로세스의 Python 로컬 테스트 서버 사용. 기존 QA의 별도 프로세스 HTTP 차단은 이 검사로 로컬 HTTP 범위에서 보완됨.
- `npm run sync:repos -- --fallback`: 원격 fetch 실패, 기존 공개 목록 21개 그대로 유지. 원격 성공 동작은 단위 모의 테스트만 통과.
- `npm run test:live`: 실제 브라우저 URL 이동 `ERR_BLOCKED_BY_ADMINISTRATOR`; 재접속 후 실제 저장 검증 미실행. 정상 CI용 실제 브라우저 테스트 소스 추가 및 Python 구문 검사 완료.
- Actions YAML 파싱 성공; GitHub Actions 서버에서 실행/권한/배포 검증 미수행.

## 변경 및 제한
- 자동 갱신은 6시간 간격 예약/수동/빌드 기반, 실시간 아님. 정상 API 이후 기존 목록 대체. 실패 시 스냅샷 유지 및 경고. 공개에서 비공개 전환 시 과거 공개 기록 및 fallback 목록이 다음 정상 갱신 전 남을 수 있음. 대표 콘텐츠 데이터는 별도 수동 관리.
- 저장소 아이콘은 이름·실제 API 언어(제공 시) 기반 추정 분류, 초기 스냅샷에는 언어/마지막 push 정보 없음.
- 캐시 해시 검증 완료, Cloudflare 헤더 파일 생성 완료. 실제 CDN 응답·성능 및 GitHub Pages 캐시 동작 미검증.
- GitHub 저장소 및 Cloudflare 계정에 실제 설정/업로드하지 않음. 공개 전 호스트·상표·판매 규정 등 확인 필요.
