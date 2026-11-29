# Content Studio

배포 후 /joseph-os/os/admin/ 에서 일반 페이지, 프로젝트, 상품을 추가/수정/삭제합니다. 일반 페이지는 /professional/pages/ 에 표시됩니다. ID는 생성 후 고정입니다. 본문은 안전하게 이스케이프된 일반 텍스트입니다.

GitHub fine-grained PAT: 소유자 Joseph-Ai-py, 저장소 joseph-os만, Contents Read and write, 짧은 만료기간. 토큰은 입력 후 메모리에만 보관되고 GitHub API에만 전송됩니다. 공개 페이지 자체는 인증 서버가 아니며 실제 쓰기 권한은 GitHub가 검사합니다. 공유 PC에서는 사용 후 연결 해제 및 탭 종료, 토큰 폐기 권장. 공개 데이터에 비밀을 입력하지 마세요.

초안 적용 → 발행 확인 → main 커밋 → GitHub Actions. 충돌 시 덮어쓰지 않습니다. JSON 내보내기로 백업하세요. GitHub Pages 배포 변수와 설정은 기존 방식 그대로 필요합니다.
