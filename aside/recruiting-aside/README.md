# recruiting-aside (가벼운 채용 보조)

후보가 이미 손에 있을 때, **JD 정리(config) → 후보 평가(evaluation.json) → 로컬 HTML 리포트(render)** 만 수행하는 경량 보조 스킬입니다. 검색/소싱/토큰/발송 없이 단독으로 동작합니다.

## 모드

| 모드 | 입력 | 출력 |
|---|---|---|
| `config` | JD 텍스트 또는 짧은 답변(회사명·포지션·필수/우대·연차·지역) | `config.json` (검증 포함) |
| `evaluate` | 사용자가 붙여넣은 후보 텍스트(이력서/프로필 요약/인재목록 행) | `out/evaluation.json` (근거 기반 등급) |
| `render` | `config.json` + `out/evaluation.json` | `out/preview.html`, `out/payload.json` (로컬 미리보기, 발송 없음) |

## 본 키트(`recruiting-automation`)와의 차이

| 항목 | recruiting-aside (이 보조판) | recruiting-automation (본 키트) |
|---|---|---|
| 후보 검색/소싱 | 없음 (사용자가 후보 텍스트 제공) | LinkedIn/JobKorea/Saramin 채널 검색 |
| 토큰/계정 | 불필요 | 채널별 토큰/로그인 필요할 수 있음 |
| 메일 발송 | 없음 (`--send` 금지, preview만) | 승인 후 발송 워크플로 지원 |
| 네트워크 | 없음 (로컬 실행) | 검색/발송 시 네트워크 사용 |
| 용도 | 이미 후보가 있거나 가볍게 체험 | 소싱부터 리포트/발송까지 주간 루프 |

## 3분 체험

```bash
cd aside/recruiting-aside

# 1) 최소 config 검증
python3 scripts/validate_config.py templates/config.minimal.example.json

# 2) 예시 평가 렌더 (LinkedIn 예시)
python3 scripts/render_report.py templates/config.example.json templates/evaluation.example.json --out out
# -> out/preview.html 확인

# 3) JobKorea 예시 렌더 (비LinkedIn URL 보존 확인)
python3 scripts/render_report.py templates/config.example.json templates/evaluation-jobkorea.example.json --out out-jk
# -> out-jk/preview.html 확인
```

스모크 테스트(비네트워크): `bash tests/smoke.sh`

## 설치

```bash
./install.sh --all          # 또는 --claude / --codex / --agents / --target DIR
```

- `./install.sh` 또는 폴더째 복사해서 사용할 수 있습니다.
- 클라이언트별 설치 위치/옵션은 본 키트의 [`../../INSTALL.md`](../../INSTALL.md)와 동일한 규칙을 따릅니다(`--claude`, `--codex`, `--agents`, `--target`, `--local`, `--force`, `--dry-run`).
- 설치 스크립트는 `config.json`, `.env`, `out/`, `exclude.txt` 등 비밀/런타임 상태를 복사하지 않습니다.

## 출처 / 라이선스

- Derived from [recruiting-automation](../../README.md) (MIT). 이 보조판의 스크립트/템플릿 일부는 본 키트에서 복사·파생되었습니다.
- 라이선스: MIT (`../../LICENSE` 참고). 본 키트의 NOTICE도 함께 확인하세요: `../../NOTICE.md`.

복사/파생된 파일(본 키트 원본 기준):
- 스크립트(헤더 주석 추가, 그 외 코드 동일): `scripts/common.py`, `scripts/jobkorea_talent_models.py`, `scripts/jobkorea_talent_parse.py`, `scripts/jobkorea_talent_search_condition.py`, `scripts/jobkorea_talent_search.py`, `scripts/make_history_xlsx.py`, `scripts/render_report.py`, `scripts/search_linkedin.py`, `scripts/validate_config.py`
- 템플릿(원본 그대로): `templates/config.example.json`, `templates/evaluation.example.json`, `templates/evaluation-jobkorea.example.json`
- 레퍼런스(원본 기반): `references/scoring-rubric.md`

신규 파일(aside 전용): `SKILL.md`, `README.md`, `install.sh`, `tests/smoke.sh`, `templates/config.minimal.example.json`.
