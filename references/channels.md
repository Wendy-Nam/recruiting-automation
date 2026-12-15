# Channels (채널 가이드)

## 선택 기준
| 상황 | 권장 채널 |
|---|---|
| 글로벌/전문직/리더십/스타트업/영문 JD | LinkedIn |
| 한국 내 일반 직무, 국내 이력서 DB 탐색 | JobKorea (+ Saramin) |
| 현장직/단기 알바/지역 기반 | JobKorea + Daangn 참고 |
| 비영리/미션 조직 | LinkedIn + JobKorea (미션 적합성은 평가 단계에서 반영) |

`config.json`의 `positions[].channels`로 포지션별 지정. 미지정 시 `linkedin`.

## 1) LinkedIn (Apify)
- 스크립트: `python scripts/search_linkedin.py config.json --out out --exclude exclude.txt`
- 입력: `config.json`의 `search_defaults` + 포지션 `search_query`, `min_years/max_years`, `function_ids`.
- 인증: `.env`의 `APIFY_TOKEN` (채팅에 붙여넣지 말 것). actor: `harvestapi/linkedin-profile-search`.
- 비용: 25명 Full 프로필 약 $0.20. `takePages`/`maxItems`로 제어.
- 출력: `out/<pos>_pool.json`, `out/<pos>_digest.txt`.
- 실패/대응:
  - 토큰 없음: 중단, `.env` 설정 안내.
  - 결과 0/과소: 키워드 OR 확장(한/영), 필터 축소(직무+경력만), `takePages` 확인, 업종 한정 검색 추가.
  - 영어 직함 과다: `industry_ids` 한정 검색 병행.

## 2) JobKorea (공개 목록 검색 + 브라우저 상세 확인)
### 2a. 공개 목록 스크립트 (no-login, low-confidence)
- 스크립트(벤더): `python scripts/jobkorea_talent_search.py --keyword "..." --work-area "서울" --career-min 3 --career-max 7 --limit 20`
- 특징: 공개/마스킹 목록 요약만. 이름/회사 마스킹. 상세 이력서/연락처/포지션 제안은 불가.
- 라벨: **`목록 기반 1차 shortlist`** (confidence 낮춤). 유료 열람/상세 확인 전 단정 금지.
- 실패/대응: 결과 0이면 키워드/지역/경력 완화. HTTP 차단/로그인 화면이면 중단 후 브라우저 워크플로로 전환.
- 2026-12-14 실검색 확인: `https://www.jobkorea.co.kr/corp/person/find`가 익명 요청을 로그인 벽(`Login_ToT.asp...`, HTTP 200, title "잡코리아 - 로그인")으로 리다이렉트해 `var searchcondition =` 마커 부재. 스크립트는 우회 없이 actionable 에러로 중단; 상세 확인/검색은 기업회원 브라우저 로그인 후 동일 세션 워크플로(2b) 사용.

### 2b. 기업회원 브라우저 워크플로 (상세 확인)
- 진입: `https://www.jobkorea.co.kr/corp/person/find`
- 로그인 필요 시 핸드오프 문구(그대로 사용):
  > "잡코리아 인재검색은 경력 상세/포트폴리오/마스킹 이력서 확인을 위해 기업회원 로그인이 필요합니다. 제가 브라우저로 잡코리아 기업 인재검색 페이지를 열어둘게요. 열린 브라우저에서 직접 로그인해 주세요. 비밀번호나 인증정보는 저에게 알려주지 마세요. 로그인이 끝나면 “로그인했어”라고 알려주시면, 같은 브라우저 세션에서 검색을 이어가겠습니다."
- 허용: 필터 입력, 목록/상세의 가시 텍스트 읽기, 후보 비교/점수화.
- 중단(사용자 확인 필요): 유료 열람/마스킹 해제/연락처 확인/포지션 제안/스크랩/메모/상태변경/결제.
- 상세를 읽었으면 `상세 이력 확인 기반 shortlist`, 못 읽었으면 `목록 기반 1차 shortlist`.

## 3) Saramin (브라우저 로그인 워크플로, 스크립트 없음)
- 진입: `https://www.saramin.co.kr/zf_user/memcom/talent-pool/main/search`
- 로그인/2차인증 필요 시 핸드오프 문구:
  > "사람인 인재풀 검색은 기업회원 로그인과, 처음 사용하는 브라우저/기기에서는 2차 인증이 필요할 수 있습니다. 제가 브라우저로 사람인 인재풀 검색 페이지를 열어둘게요. 열린 브라우저에서 직접 로그인과 필요한 경우 2차 인증을 완료해 주세요. 비밀번호, 인증번호, 세션 쿠키는 저에게 알려주지 마세요. 인재풀 검색 화면이 보이면 “인증 완료했어”라고 알려주세요. 그 다음 같은 브라우저 세션에서 검색을 이어가겠습니다."
- 허용: 필터 입력, 검색, 목록/상세 가시 텍스트 읽기, 점수화.
- 중단(사용자 확인 필요): 유료 열람/연락처 확인/제안 발송/스크랩/관심후보/메모/상태변경/결제.
- **스크립트 없음 명시**: Saramin은 공개 검색 스크립트를 제공하지 않는다. 브라우저 세션에서 사용자가 확인한 가시 정보만 사용.

## 4) Daangn (당근알바, 참고 — 메인 아님)
- 지역 현장직/단기 알바/파트타임 채용 맥락에서 참고.
- 공개 웹 표면의 읽기 전용 조회만. 로그인/채팅/지원/문의/거래 자동화 금지.
- 메인 파이프라인(LinkedIn/JobKorea/Saramin)과 별개. 필요 시 별도 스킬(`daangn-jobs-search`) 참고.

## 5) job-posting-match (시장조사 참고, 메인 아님)
- 구직자 관점으로 공개 채용공고를 모아 시장을 보는 용도(어떤 JD/키워드가 시장에 많은지 벤치마크).
- 후보 소싱/평가 파이프라인을 대체하지 않음. 결과는 추천 보조이며 지원/제출 자동화 금지.

## 공통 실패 모드 / fallback 순서
1. 스크립트 실패(네트워크/차단/파싱 변경) → 에러를 그대로 보고, 재시도 루프/우회 금지.
2. 로그인/2FA/캡차/유료벽 → 핸드오프 문구 출력 후 사용자 완료 대기.
3. 결과 0 → 키워드/지역/경력/필터 완화 제안.
4. 채널 불가 → 다른 허용 채널로 전환(예: LinkedIn 불가 → JobKorea 공개 목록 1차 shortlist).
5. 어떤 경우에도 자격증명/OTP/쿠키를 묻지 않는다.
