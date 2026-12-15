---
name: recruiting-automation
description: "구인/채용 후보 소싱·스크리닝·리포트 자동화. Use when: 구인, 후보 찾아줘, 채용 후보 리포트, 인재 소싱, 채용 자동화, 후보 추천, shortlist, recruiting, candidate sourcing, hiring automation, talent search, JD 기반 후보 평가. LinkedIn(Apify) + JobKorea(공개 검색) + Saramin(브라우저 워크플로) 채널을 포지션별로 선택해 JD 기준 후보를 찾고, 근거 기반 등급(추천/검토/참고) 리포트를 만든다."
license: MIT
---

# Recruiting Automation (구인 자동화)

JD(채용공고) 기준으로 후보를 찾고, 공고 부합도로 등급을 매겨 **포지션별 표 + 프로필 링크** 형식의 리포트를 만들고, 승인 후 발송/기록하는 주간 루프 스킬이다. 회사·산업·규모·포지션·채널·수신자는 전부 `config.json`에서 바꾼다. 제조업 예시는 `templates/examples/02-enterprise-manufacturing.json`일 뿐이며, 스타트업/비영리/공공/의료/현장직 등 어떤 조직에도 맞춘다.

## When to Use
- "OO팀장 후보 찾아줘", "채용 후보 리포트", "인재 소싱", "매주 후보 추천 자동화", "shortlist 만들어줘" 같은 요청.
- 포지션 1개 이상, JD 텍스트(또는 필수/우대 요건)가 있고, 공개 프로필/공개 인재검색 기반 탐색이 허용되는 경우.
- 채널: LinkedIn(공개 프로필, Apify), JobKorea(공개 목록 검색 스크립트 / 기업회원 브라우저 상세 확인), Saramin(기업회원 브라우저 워크플로).

## When NOT to Use (금지/중단)
- 후보 연락처(이메일/전화) 수집·추출, 비공개 정보 수집, 자동 InMail/메시지/포지션 제안 발송.
- 로그인/2FA/캡차/결제벽 우회, 비밀번호·OTP·세션 쿠키 요청/저장.
- 유료 열람/마스킹 해제/연락처 확인/제안 발송/지원 제출/결제 등 **사용자 명시적 확인이 필요한 액션**을 에이전트가 대신 실행.
- 대량 스크래핑/개인정보 장기 저장. 공개 정보 기반 1차 shortlist 목적만.

## 준비물 (최초 1회)
| 항목 | 용도 | 비고 |
|---|---|---|
| `config.json` | 회사·포지션·JD·검색어·채널·수신자 | 가장 가까운 `templates/examples/*.json` 또는 `templates/config.example.json` 복사 |
| `.env` | 비밀값(토큰/웹훅/수신자) | `templates/env.example` 복사. 채팅에 붙여넣지 말 것 |
| Apify 계정 + API 토큰 | LinkedIn 검색 (`harvestapi/linkedin-profile-search`) | LinkedIn 채널 쓸 때만. 25명 Full 프로필 약 $0.20 |
| Python 3.10+ | 스크립트 실행 | 핵심 스크립트 stdlib only. 단 이력 엑셀 생성(`make_history_xlsx.py`)만 `openpyxl` 필요(선택) |
| 이력 엑셀(선택) | 누적 이력 + 결과 피드백 | `python scripts/make_history_xlsx.py` → SharePoint/OneDrive 업로드 |
| 메일 경로(선택) | 발송 | M365면 Power Automate(`references/power-automate-flow.md`), 아니면 SMTP/수동 |

## Procedure

### 1) Setup (config)
1. 가장 가까운 예시를 복사: `cp templates/examples/01-startup-tech.json config.json` (또는 `templates/config.example.json`).
2. JD 원문이 있으면 필수/우대를 그대로 옮겨 적는다. 구두 요구와 JD가 다르면 **JD를 따르고 차이를 사용자에게 질문**한다.
3. 포지션별 `channels`를 정한다: `["linkedin"]`, `["jobkorea"]`, `["saramin"]`, 또는 혼합. 없으면 기본 `linkedin`.
4. 검증: `python scripts/validate_config.py config.json`

### 2) Channel selection (포지션별)
- `linkedin`: 공개 프로필 기반, 글로벌/전문직/헤드헌팅 탐색에 강함. Apify 토큰 필요.
- `jobkorea`: 한국 인재 DB. 공개 목록 검색은 `scripts/jobkorea_talent_search.py`로 가능(마스킹/목록 기반). 상세 이력/포트폴리오는 기업회원 브라우저 로그인 후 확인(수동 핸드오프).
- `saramin`: 한국 인재풀. 브라우저 로그인/2차인증 후 검색(스크립트 없음, `references/channels.md` 워크플로). 유료 열람/연락처/제안은 중단 후 담당자 확인.
- `daangn`(당근알바): 지역 현장직/단기 알바는 `references/channels.md` 참고(메인 파이프라인 아님).

### 3) Search / pre-screen
**LinkedIn (Apify)**
```bash
python scripts/search_linkedin.py config.json --out out --exclude exclude.txt
```
- 포지션마다 broad 검색 + 업종(industryIds) 한정 검색 → 중복 제거 → 경력 연수(가장 이른 입사일 기준) → `min_years ≤ 경력 < max_years` → `exclude.txt` 제외.
- 결과: `out/<pos>_pool.json`, 평가용 요약 `out/<pos>_digest.txt`.

**JobKorea (공개 목록, no-login)**
```bash
python scripts/jobkorea_talent_search.py --keyword "백엔드 Python" --work-area "서울" --career-min 3 --career-max 10 --limit 20
```
- 공개/마스킹 목록 요약만. 이름/회사 마스킹, 상세 이력서/연락처/포지션 제안은 기업회원 권한+사용자 확인 필요.
- 결과는 `목록 기반 1차 shortlist`로 라벨. 상세 확인이 필요하면 브라우저 로그인 후 같은 세션에서 진행(비밀번호/OTP 요청 금지).

**Saramin (브라우저 로그인 워크플로)**
- 스크립트 없음. `references/channels.md`의 핸드오프 문구/절차를 따른다. 로그인/2차인증은 사용자가 직접 수행.

### 4) Evaluation (에이전트가 직접)
digest/검색 결과를 읽고 `out/evaluation.json` 작성 (형식: `templates/evaluation.example.json`, 비LinkedIn 예시: `templates/evaluation-jobkorea.example.json`).
- 등급: **추천**(필수 충족 + 우대 다수) / **검토**(필수 충족, 일부 확인 필요) / **참고**(인접 경력, 인원 보충용).
- 추천 사유: 공고 항목명으로 라벨(`필수(결산·외감):`, `우대(제조업):`) + 경력 설명에서 찾은 **구체 근거**. **직함만 보고 근거를 만들지 말 것** — 설명이 비면 특이사항에 '미확인'.
- 주요 경력/관심사: 현 직장 + 이전 회사, 기간 `2019–현재` 형식.
- 특이사항: `likelihood`(상/중상/중/중하/하) + 근거(재직기간 vs 평소 이직 주기, 최근 이직·승진, 연봉 차이 추정, 출퇴근), 그 뒤 확인 필요 사항.
- 순위: 공고 부합도 우선, 지원 가능성은 동점일 때만.
- 목표 인원 미달이면 기준을 몰래 낮추지 말고 '참고'로 채우거나 부족 인원을 표시. 보통 주당 진짜 적합자는 포지션당 10–15명.
- 채널 신뢰도 라벨: LinkedIn 상세 digest 기반 = `상세 프로필 확인 기반`; JobKorea 공개 목록만 = `목록 기반 1차 shortlist`(confidence 낮춤).
- 후보 식별/링크: LinkedIn은 `id`=`publicIdentifier`(source 생략 가능, url 생략 시 LinkedIn URL 자동 조립). **JobKorea/Saramin 등 비LinkedIn 후보는 `source`와 `url`(전체 URL)을 반드시 포함**하고, JobKorea `rNo` 같은 식별자를 LinkedIn URL로 조립하지 말 것. URL을 모르면 `url`을 빈 문자열로 두고 특이사항에 미확인으로 남긴다.

### 5) Render preview (발송 전 필수)
```bash
python scripts/render_report.py config.json out/evaluation.json --out out
```
- `out/preview.html`, `out/payload.json` 생성. **미리보기를 사용자에게 먼저 보여준다.** (`--send` 금지 상태)

### 6) Send (명시적 승인 후에만)
발송 전 보고(필수): 수신자·제목·등급별 인원·우선 연락 후보·막힌 점을 요약하고 **승인**을 받은 뒤에만:
```bash
python scripts/render_report.py config.json out/evaluation.json --out out --send
```
- `--send`는 `RECRUIT_MAIL_WEBHOOK`(Power Automate)로 POST. 발송된 후보는 `exclude.txt`에 자동 추가.
- 테스트 재발송은 `--to me@x.com --cc "" --no-rows` (엑셀 중복/실수신자 방지).
- 승인 없이 절대 `--send` 실행 금지.

### 7) Weekly loop (일반화)
- 검색→평가→렌더→(승인 후)발송을 주간 루프로 돌릴 수 있다. **3단계(평가)가 LLM 판단**이므로 순수 쉘 cron만으로는 완결되지 않는다.
- 어떤 스케줄러/cron/에이전트 러너든 "이 스킬을 다시 로드해 3~6단계를 수행"하도록 프롬프트를 걸어야 한다. 첫 1–2주는 발송 전 사용자 승인을 받는다.

## 리포트 형식 (검증된 규칙 — render_report.py에 반영됨)
- 포지션당 표 1개. 표 위에 공고 필수/우대 한 줄, 표 아래 `LinkedIn 프로필` 목록(전체 URL을 링크 텍스트로).
- 열: **후보 | 추천 사유 | 주요 경력/관심사 | 특이사항**, 폭 12/36/29/23% 고정(`table-layout:fixed` + `<colgroup>` + width 속성). 고정 안 하면 Outlook에서 추천 사유 열이 표를 덮는다.
- 등급은 표 안 구분 행, 섹션 머리에 등급별 인원.
- 포지션별 색은 섹션 바와 머리글에만, 채도 낮게. 웹폰트(예: Pretendard)는 수신자 PC에 없으면 대체 폰트로 보인다.
- 상단: 인사 1줄 + 요약 박스(인원, 우선 연락 후보, 엑셀 결과 입력 요청) + 등급 범례. 하단: 공개 프로필 기반·추정치·외부 공유 금지.
- 제목: `[N월 N주차] {포지션} 후보 자동추천 - 링크드인 N명` (주차 = 그 달 목요일이 포함된 주 기준). '테스트'·내부 프로젝트명은 실발송 제목에 쓰지 않는다.
- 채팅(마크다운) 보고: 기간에 `~` 금지(취소선 렌더) → `–`. 맨 URL은 미리보기 제목으로 바뀌므로 `[URL](URL)`.

## 개인정보·윤리 가드레일
- 공개 프로필/공개 목록의 직무 정보만. 연락처 수집 없음.
- 게시글·반응으로 관심사를 볼 경우 직무 신호만. 정치·종교·노조·건강·가족 내용은 분석 전 제외(키워드 + 수동 확인). 활동이 적으면 '판단 불가', 감점 금지.
- 수신자는 채용 결정권자로 한정. 원본 데이터는 작업폴더에만.
- 첫 연락 때 공개 프로필을 보고 연락했다고 출처를 밝히도록 안내.
- LinkedIn 스크래핑은 회색지대다. 도입 전 법무/개인정보 담당 확인을 권고한다. JobKorea/Saramin도 약관/개인정보/유료정책 준수.

## Pitfalls
- 키워드 AND + 직급 + 직무 + 경력 필터를 겹치면 결과가 몇 명으로 붕괴. 키워드는 OR(한·영 직함), 필터는 직무+경력 정도만.
- `yearsOfExperienceIds`는 구간(6–10, 10+)뿐 → 상한은 경력 날짜로 거른다.
- `maxItems`만 크게 줘도 25명만 올 수 있음 → `takePages` 명시.
- 영어 직함 검색은 명품·소비재·금융·스타트업이 대부분 → 업종 한정 검색을 반드시 추가.
- Power Automate 202 = '접수'일 뿐. 메일 도착·엑셀 행은 사용자 확인 또는 흐름 실행 기록으로.
- 흐름의 받는 사람/참조에 사람을 직접 넣으면 테스트 메일이 실수신자에게 감. 동적 값(Body to/cc)만.
- 테스트 재발송은 `--no-rows`로(엑셀 중복 방지).
- JobKorea 공개 검색은 마스킹/목록 기반 → 상세 확인 전에는 confidence를 낮춰 라벨.
- 로그인 벽/2FA/유료벽/캡차: 멈추고 사용자에게 핸드오프. 자격증명/OTP/쿠키를 묻지 말고 우회하지 말 것.

## Verification
- `python scripts/validate_config.py config.json` (또는 examples) — exit 0.
- `python scripts/search_linkedin.py ...`: 포지션별 total / uniq / 경력필터 통과 인원 출력.
- `python scripts/render_report.py ...`: 포지션별 행 수, URL 누락 0건 assert, 제목 출력.
- `bash tests/smoke.sh` — py_compile + config validation + render preview smoke (no network/send).
- 발송 후 사용자에게 메일함·엑셀 행 수 확인 요청.
