# Power Automate 흐름: 엑셀 행 추가 + Outlook 발송 (Microsoft 365 Business Standard로 충분)

서버(VPS/PC)가 JSON을 POST → 흐름이 작성자 명의로 메일을 보내고 SharePoint 엑셀에 행을 추가합니다. Azure 앱 등록 없이 '내 메일함으로 발송 + SharePoint 쓰기'를 하는 가장 쉬운 경로입니다. 사용자가 UI에 익숙하지 않으면 한 단계씩, 메뉴 이름 그대로 안내하고 스크린샷을 받으며 진행하세요.

## 만드는 순서 (한국어 UI)
1. make.powerautomate.com → 만들기 → 인스턴트 클라우드 흐름. 트리거 검색 `Teams webhook` → **Teams 웹후크 요청이 수신되는 경우**.
   - "HTTP 요청을 받은 경우" 트리거는 Premium(유료) — 쓰지 말 것.
2. 캔버스의 트리거 카드 클릭 → 매개 변수 → "흐름을 트리거할 수 있는 사용자" = **누구나(Anyone)**. URL은 저장 후에 나타남.
3. ⊕ → **JSON 구문 분석**: 콘텐츠 = 트리거 본문(Body), 스키마는 아래. 스키마가 없으면 동적 콘텐츠가 안 보인다.
4. ⊕ → **각각에 적용**(rows) → 안에 Excel Online (Business) **테이블에 행 추가**, 파일 = 후보이력 엑셀, 테이블 `tblCandidates`. 매핑: 추천일=date, 회차=round, 포지션=position, 순위=rank, 후보=name, 현 직장=company, 경력(년)=years, 추천 사유 요약=reason, 지원 가능성=likelihood, LinkedIn=linkedin. 결과·메모·입력자는 비움.
5. 루프 **밖에** Office 365 Outlook **메일 보내기(V2)**:
   - 받는 사람 = `Body to`, 제목 = `Body subject`, 참조(고급 매개 변수 → 모두 보기) = `Body cc`.
   - 본문: `</>` 코드 보기 → 기본 `<p ...><br></p>` 삭제 → `Body html`만. 동적 콘텐츠가 안 뜨면 식: `body('JSON_구문_분석')?['html']`.
   - **사람 주소를 직접 입력하지 말 것.** 고정 주소가 있으면 테스트 메일이 실수신자에게 간다. 참조 칸을 비우고 나서 `Body cc`를 다시 넣었는지 실발송 전 확인.
6. 저장 → 트리거 카드의 HTTP URL 복사 → `.env`에 `RECRUIT_MAIL_WEBHOOK=...` (메모장에서 직접 붙여넣고 Ctrl+S). 채팅에 붙여넣지 않는다.
7. 첫 테스트: `python scripts/render_report.py ... --send --to 본인@회사 --cc "" --no-rows`. 202는 '접수'만 의미 → 메일함과 흐름 실행 기록 확인.

## 스키마 (JSON 구문 분석에 붙여넣기)
```json
{"type":"object","properties":{
 "to":{"type":"string"},"cc":{"type":"string"},"subject":{"type":"string"},"html":{"type":"string"},
 "rows":{"type":"array","items":{"type":"object","properties":{
  "date":{"type":"string"},"round":{"type":"string"},"position":{"type":"string"},"rank":{"type":"integer"},
  "name":{"type":"string"},"company":{"type":"string"},"years":{"type":"integer"},"reason":{"type":"string"},
  "likelihood":{"type":"string"},"linkedin":{"type":"string"}}}}}}
```
`to`/`cc`는 `;` 구분 문자열.

## M365가 아닌 경우
흐름 대신 SMTP(Gmail 앱 비밀번호 등)로 `out/preview.html`을 HTML 메일로 보내고, 이력은 Google Sheets API 또는 로컬 CSV에 누적한다. `render_report.py`의 `--send` 부분만 교체하면 된다.
