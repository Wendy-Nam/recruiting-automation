# recruiting-automation

JD(채용공고) 기준으로 후보를 찾고, 근거 기반으로 등급을 매겨 리포트(HTML/메일 payload)로 만드는 **이식 가능한 구인 자동화 스킬 패키지**입니다. Claude Code, Codex, OpenCode, Claude desktop/Cowork 등 어떤 에이전트에도 폴더째 넣어 쓸 수 있습니다.

## 무엇을 하나요 (파이프라인)

```text
JD/요건 입력(config.json)
   -> 채널 선택 (LinkedIn / JobKorea / Saramin)
   -> 후보 검색·1차 선별 (scripts)
   -> 에이전트 평가 (out/evaluation.json, 근거/등급)
   -> 리포트 렌더 (out/preview.html, out/payload.json)
   -> (명시적 승인 후) 발송/기록
   -> 주간 루프 (스케줄러가 이 스킬을 다시 로드)
```

- **범위**: JD/설정 -> 소싱 -> 스크리닝/평가 -> 리포트/히스토리.
- **비범위**: 연락처 수집, 자동 InMail/메시지/제안 발송, 로그인/결제/캡차 우회, 무단 대량 수집.

## 빠른 시작

```bash
# 1) 설치 (원하는 클라이언트에 복사)
./install.sh --all          # 또는 --claude / --codex / --agents / --target DIR

# 2) 설정
cd <설치된 recruiting-automation 폴더>
cp templates/examples/01-startup-tech.json config.json   # 가장 가까운 예시 선택
cp templates/env.example .env                             # 비밀값은 .env에만
python scripts/validate_config.py config.json

# 3) LinkedIn 채널 검색 (Apify 토큰 필요)
python scripts/search_linkedin.py config.json --out out --exclude exclude.txt

# 4) (에이전트) out/<pos>_digest.txt를 읽어 out/evaluation.json 작성
#    형식: templates/evaluation.example.json

# 5) 리포트 미리보기 (발송 안 함)
python scripts/render_report.py config.json out/evaluation.json --out out
# -> out/preview.html 확인

# 6) 승인 후에만 발송
python scripts/render_report.py config.json out/evaluation.json --out out --send
```

JobKorea 공개 목록 검색(토큰 불필요):
```bash
python scripts/jobkorea_talent_search.py --keyword "백엔드 Python" --work-area "서울" --career-min 3 --career-max 10 --limit 20
```

## 요구사항
- Python 3.10+. 핵심 스크립트는 표준 라이브러리만 사용하며 pip 설치가 없습니다. 단, 이력 엑셀 생성 스크립트(`scripts/make_history_xlsx.py`, 선택 기능)만 `openpyxl`이 필요합니다 (`pip install openpyxl`).
- LinkedIn 채널: Apify API 토큰 (`APIFY_TOKEN`, `.env`) — `harvestapi/linkedin-profile-search`, 25명 Full 프로필 약 $0.20
- JobKorea 공개 검색: 키/로그인 불필요(마스킹 목록 기반). 상세 확인은 기업회원 브라우저 로그인(수동).
- Saramin: 기업회원 브라우저 로그인/2차인증(수동). 스크립트 없음(워크플로 문서 제공).
- 발송(선택): Power Automate 웹훅(`RECRUIT_MAIL_WEBHOOK`) 또는 자체 SMTP로 `out/preview.html` 발송.

## 채널 표

| 채널 | 방식 | 인증/비용 | 강점 | 주의 |
|---|---|---|---|---|
| LinkedIn | `scripts/search_linkedin.py` (Apify) | Apify 토큰, ~$0.20/25명 | 글로벌/전문직/헤드헌팅, 공개 프로필 근거 | 스크래핑 회색지대, 법무/개인정보 확인 권고 |
| JobKorea | `scripts/jobkorea_talent_search.py` (공개) | 없음(현재 익명 검색은 로그인 벽 가능) | 한국 인재 DB, 목록 탐색 | 2026-12-14 기준 익명 실검색 로그인 벽 확인됨→브라우저 워크플로 fallback; 이름/회사 마스킹·낮은 confidence, 상세/연락은 로그인+유료 |
| Saramin | 브라우저 워크플로(`references/channels.md`) | 기업회원 로그인/2FA(수동) | 한국 인재풀, 필터 풍부 | 스크립트 없음, 유료 열람/제안은 사용자 확인 |
| Daangn(참고) | 문서 참고 | - | 지역 현장직/단기 알바 | 메인 파이프라인 아님 |

## 가벼운 보조판: recruiting-aside

검색 없이 `config` / `evaluate` / `render`만 수행하는 경량 보조 스킬입니다. 토큰·계정이 필요 없고, 후보가 이미 손에 있거나 가볍게 체험할 때 사용하세요. 자세한 내용: [aside/recruiting-aside/README.md](aside/recruiting-aside/README.md).

## 안전/법적 요약
- 공개 정보 기반 1차 shortlist만. 연락처 수집/자동 발송/우회 금지.
- 유료 열람·마스킹 해제·연락처 확인·제안 발송·지원 제출·결제는 **사용자 명시적 확인** 후에만(에이전트 대행 금지).
- 비밀번호/OTP/세션 쿠키를 묻거나 저장하지 않음. 로그인/2FA/캡차는 사용자 직접 수행.
- LinkedIn 스크래핑은 관할/약관상 회색지대일 수 있음 — 도입 전 법무/개인정보 담당 확인 권고.
- JobKorea/Saramin/Daangn 관련 스크립트·워크플로는 k-skill(MIT) 기반 참고/벤더이며 비공식·비제휴. 사이트 약관/개인정보/유료정책 준수는 사용자 책임.

## 예시 프롬프트
- "OO팀장 후보 찾아줘" / "백엔드 엔지니어 후보 20명 shortlist 만들어줘"
- "이 JD로 채용 후보 리포트 뽑아줘" (JD 붙여넣기)
- "JobKorea에서 서울 마케터 3-7년차 후보 목록 뽑아줘"
- "config.json을 우리 회사(비영리/50명) 기준으로 맞춰줘"

## 폴더 구조
`SKILL.md`(스킬 본문), `scripts/`(검색/렌더/검증), `templates/`(config/eval/env + 12개 예시), `references/`(채널/루브릭/가드레일/Power Automate), `tests/`(스모크), `install.sh`.

## Attribution
- LinkedIn sourcing flow/scripts/templates: adapted from the provided `linkedin-candidate-sourcing` shared template (MIT, author: shared template).
- JobKorea public search scripts: vendored from [NomaDamas/k-skill](https://github.com/NomaDamas/k-skill) (MIT).
- Saramin/JobKorea browser workflow notes: summarized from k-skill instruction.md files (MIT).
자세한 출처/고지: `NOTICE.md`, 라이선스: `LICENSE`.
