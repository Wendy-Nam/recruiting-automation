# Example Configs (예시 설정)

`config.json`을 처음 만들 때 가장 가까운 예시를 복사해 시작하세요.

## 매트릭스

| # | 파일 | 산업/조직 | 유형 | 규모 | 채널 | 포지션 |
|---|---|---|---|---|---|---|
| 01 | `01-startup-tech.json` | B2B SaaS 스타트업 | 영리 | 50-299 | linkedin, jobkorea | 백엔드 엔지니어, PM |
| 02 | `02-enterprise-manufacturing.json` | 제조 대기업 | 영리 | 1000+ | linkedin | 재무팀장, 인사팀장 |
| 03 | `03-sme-manufacturing.json` | 자동차부품 제조 | 영리 | 50-299 | jobkorea | 생산기술, 품질보증 |
| 04 | `04-nonprofit-ngo.json` | 국제개발/교육 NGO | 비영리 | 10-49 | linkedin, jobkorea | 프로그램 매니저, 모금/파트너십 |
| 05 | `05-public-institution.json` | 공공기관 | 공공 | 300-999 | jobkorea, saramin | 행정/사업운영, 데이터 분석 |
| 06 | `06-hospital.json` | 종합병원 | 비영리 | 300-999 | jobkorea, saramin | 간호행정, 원무/보험청구 |
| 07 | `07-fintech.json` | 핀테크 스케일업 | 영리 | 50-299 | linkedin | 컴플라이언스, 리스크 |
| 08 | `08-commerce-retail.json` | D2C 커머스 | 영리 | 50-299 | jobkorea, linkedin | MD/상품기획, 퍼포먼스 마케터 |
| 09 | `09-marketing-agency.json` | 마케팅 에이전시 | 영리 | 10-49 | jobkorea | 퍼포먼스 마케터, AE |
| 10 | `10-global-remote.json` | Developer tools (global) | 영리 | 10-49 | linkedin | Developer Advocate, Full-Stack |
| 11 | `11-local-field-jobs.json` | 물류/현장 운영 | 영리 | 50-299 | jobkorea | 현장팀장, 배송/납품 |
| 12 | `12-small-business.json` | 소규모 B2B 서비스 | 영리 | <10 | jobkorea, linkedin | 운영/사무 매니저 |

## 어떻게 고르나
- **산업**이 비슷한 것 → 그대로 복사 후 포지션/JD만 교체.
- **조직 유형**이 중요하면: 비영리(`04`), 공공(`05`), 의료(`06`) 참고.
- **규모/톤**이 중요하면: 소규모(`12`), 스타트업(`01`), 대기업(`02`) 참고.
- **채널**이 중요하면: LinkedIn 중심(`02,07,10`), JobKorea 중심(`03,09,11`), 혼합(`01,04,08,12`), Saramin 포함(`05,06`).

## 조합/복사 팁
- "비영리 + 스타트업 규모" → `04-nonprofit-ngo.json`의 미션/가드레일 + `01-startup-tech.json`의 규모/톤을 합치기.
- "제조지만 소규모" → `03-sme-manufacturing.json`의 포지션 + `12-small-business.json`의 규모/푸터.
- "글로벌 리모트지만 한국어 JD" → `10-global-remote.json`의 채널/검색어 구조를 유지하고 JD/언어만 교체.
- 채널은 포지션마다 다르게 섞을 수 있음: `channels: ["linkedin", "jobkorea"]`.

## 사용
```bash
cp templates/examples/04-nonprofit-ngo.json config.json
# 회사명/위치/JD/수신자 env 키 수정
python scripts/validate_config.py config.json
```
