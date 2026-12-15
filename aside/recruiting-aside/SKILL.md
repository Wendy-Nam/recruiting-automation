---
name: recruiting-aside
description: "가벼운 채용 보조 스킬. Use when: 보조, 경량, 후보 평가만, 이력서 평가, JD 정리, shortlist 평가, 리포트만, 이번만, candidate evaluation, resume screening, lightweight recruiting. 후보가 이미 손에 있을 때 JD 정리(config)·후보 평가(evaluation.json)·로컬 HTML 리포트 렌더만 수행한다. 검색/소싱/연락처 수집/발송 없음."
license: MIT
---

# Recruiting Aside (가벼운 채용 보조)

본 키트(`recruiting-automation`) 없이도 단독으로 동작하는 경량 보조 스킬이다. 후보 검색/소싱 없이, 사용자가 이미 가진 후보 텍스트를 JD 기준으로 정리·평가·리포트한다. 네트워크 호출, 토큰/계정, 메일 발송을 하지 않는다.

## When to use
- 후보가 이미 손에 있고(이력서/프로필 요약/인재목록 행 붙여넣기) 평가·정리만 필요할 때.
- JD 텍스트를 `config.json` 초안으로 빠르게 정리만 하고 싶을 때.
- 평가 결과를 로컬 HTML 리포트로만 보고 싶을 때.
- 본 키트 없이 가볍게 체험해보고 싶을 때.

## When NOT to use
- 후보 **검색/소싱**이 필요하면 → 메인 `recruiting-automation` 스킬을 사용한다.
- 연락처 수집, 자동 발송, `--send` 금지 — 이 스킬은 **preview만** 지원한다.
- 로그인/결제/캡차 우회 금지. 자격증명(비밀번호/OTP/세션 쿠키/토큰)을 묻거나 저장하지 않는다.

## Modes (번호 순서)

### 1) config — JD를 config.json 초안으로
1. 입력: JD 텍스트 또는 짧은 답변(회사명·포지션·필수/우대·연차·지역).
2. `templates/config.minimal.example.json`을 시작점으로 복사해 `config.json`을 만든다.
3. `must`/`preferred`는 JD 원문 표현을 우선해 채운다. **JD 우선**; 구두 요구와 JD가 다르면 차이를 사용자에게 질문한다(임의로 덮어쓰지 않음).
4. 작성 후 검증: `python scripts/validate_config.py config.json`
5. 결과(OK/WARN/FAIL)와 생성된 `config.json` 경로를 보여준다.

### 2) evaluate — 붙여넣은 후보 텍스트 평가
1. 입력: 사용자가 붙여넣은 후보 텍스트만 읽는다(이력서, 프로필 요약, 인재목록 행 등). **절대 근거를 지어내지 않는다.**
2. 근거 규칙: `references/scoring-rubric.md`를 따른다. **직함만 보고 근거 금지**, 근거가 없으면 `미확인`으로 적는다(추정 금지).
3. 등급: `추천` / `검토` / `참고` + 지원 가능성(`likelihood`)을 루브릭 기준으로 부여한다.
4. 출력: `out/evaluation.json`을 `templates/evaluation.example.json` 형태로 작성한다.
5. 비LinkedIn 후보는 `source`와 `url`을 **반드시** 포함한다. **JobKorea rNo로 LinkedIn URL을 조립하지 않는다.** URL을 모르면 `url`을 빈 문자열(`""`)로 두고 특이사항에 `미확인`을 남긴다.
6. `config.json`이 없으면 먼저 config 모드(최소)로 만들거나 `templates/config.example.json`을 복사해 기준을 맞춘다.

### 3) render — evaluation.json을 로컬 미리보기로
1. 명령: `python scripts/render_report.py config.json out/evaluation.json --out out` (**preview only, NEVER `--send`**)
2. 보고: preview 경로(`out/preview.html`), 제목(subject), 등급별 인원을 알려준다.
3. 발송은 이 스킬 범위가 아니다. 메일 발송이 필요하면 메인 `recruiting-automation` 스킬의 승인 후 발송 절차를 따른다.

## 공통 가드레일
- 공개 텍스트/사용자가 제공한 텍스트만 사용한다. 연락처(이메일/전화) 수집·추출 금지.
- 전송 없음(`--send` 금지). 로컬 파일 생성과 미리보기만.
- 자격증명(비밀번호/OTP/세션 쿠키/토큰) 묻지 않음. 로그인/결제/캡차 우회 금지.
- 민감 속성(정치/종교/노조/건강/가족/출신 등) 배제, 직무 신호만 평가.
