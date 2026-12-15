# INSTALL (이식/설치)

이 패키지는 "폴더 하나"로 이식됩니다. `install.sh`는 파일을 복사만 하며, 비밀값/런타임 산출물은 복사하지 않습니다.

## 1) install.sh 사용

```bash
./install.sh --all                 # Claude + Codex + ~/.agents/skills 에 설치
./install.sh --claude              # ~/.claude/skills/recruiting-automation
./install.sh --codex               # ~/.codex/skills + ~/.agents/skills
./install.sh --agents              # ~/.agents/skills/recruiting-automation
./install.sh --target /path/dir    # 지정 디렉터리 아래에 recruiting-automation/ 생성
./install.sh --local /path/skills  # /path/skills 가 skills 부모 디렉터리일 때 그 아래에 설치
./install.sh --dry-run --all       # 실제 복사 없이 계획만 출력
./install.sh --force --all         # 기존 대상이 있어도 덮어씀
```

제외(절대 복사 안 함): `config.json`, `.env`, `out/`, `exclude.txt`, `__pycache__/`, `*.pyc`, `.DS_Store`.

## 2) 클라이언트별 위치

### Claude Code
- 개인: `~/.claude/skills/recruiting-automation/`
- 프로젝트: `<프로젝트>/.claude/skills/recruiting-automation/`
```bash
./install.sh --claude
# 또는 프로젝트용
./install.sh --target .claude/skills
```
설치/갱신 후 새 세션(또는 Claude 재시작)에서 스킬을 인식합니다.

### Codex (desktop/CLI)
- 개인: `~/.codex/skills/recruiting-automation/` (및 공용 `~/.agents/skills/recruiting-automation/`)
```bash
./install.sh --codex
```
Codex는 `~/.agents/skills`도 읽으므로 `--agents`만으로도 동작합니다. 새 세션에서 로드.

### OpenCode / 범용 에이전트 (skills 디렉터리 지원)
- 공용: `~/.agents/skills/recruiting-automation/`
```bash
./install.sh --agents
```
에이전트가 skills 디렉터리를 읽도록 설정되어 있어야 합니다(대부분 `~/.agents/skills` 관례).

### Claude desktop / Cowork (zip 업로드)
1. 이 폴더를 zip으로 묶어 업로드합니다(또는 배포된 `recruiting-automation.zip` 사용).
2. Cowork/데스크톱의 스킬 설정에서 zip을 추가합니다.
3. **정직한 주의**: 데스크톱 샌드박스가 Python 스크립트 실행을 허용하지 않는 환경이면, 스크립트 실행 대신 스킬의 워크플로 단계(채널 선택/평가/리포트 형식/가드레일)를 에이전트가 가진 브라우저·검색 도구로 수행하세요. `evaluation.json` 구조와 리포트 형식 규칙은 그대로 적용됩니다. 스크립트 실행이 가능한 환경(Claude Code/Codex/로컬)에서는 scripts를 그대로 사용하세요.

### npx skills 생태계 (일반)
이 패키지는 표준 Agent Skill 폴더 구조(`SKILL.md` + scripts/references)입니다. `npx skills`를 지원하는 환경이라면 스킬 디렉터리로 복사해 사용합니다.
```bash
# 예: 공용 위치에 설치 후
./install.sh --agents
# 또는 npx skills add로 이 폴더/레포를 가리키는 방식(환경에 따라)
# npx --yes skills add <this-repo-or-path> --skill recruiting-automation -g
```
(배포 형태에 따라 `npx skills add` 대상은 레포/경로가 달라질 수 있습니다. 가장 확실한 방법은 `install.sh` 복사입니다.)

## 3) 설치 후 확인
```bash
cd <설치된 폴더>
python scripts/validate_config.py templates/config.example.json
bash tests/smoke.sh
```

## 4) 업데이트
새 버전을 받은 뒤 `--force`로 덮어쓰세요(설정/산출물은 대상에 복사되지 않으므로 안전).
```bash
./install.sh --force --all
```
업데이트 후에도 `config.json`/`.env`/`out/`은 각자 작업 폴더에 유지하세요.
