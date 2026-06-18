# NotebookLM Analyze — Claude Code 스킬

NotebookLM URL 하나만 넣으면 자동으로 목차를 만들고, 항목별 심층 분석 결과를 마크다운 파일로 저장해주는 Claude Code 슬래시 커맨드입니다.

## 사용 예시

```
/notebooklm-analyze https://notebooklm.google.com/notebook/...
```

## 설치 방법

### Windows

1. **PowerShell**을 열고 (윈도우 키 → "PowerShell" 검색) 아래 한 줄을 붙여넣고 엔터:

```powershell
irm https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main/install.ps1 | iex
```

2. 설치 중 브라우저가 열리면 **NotebookLM에서 사용하는 Google 계정**으로 로그인.

3. Claude Code를 재시작하면 `/notebooklm-analyze` 커맨드를 바로 사용할 수 있습니다.

### Mac / Linux

1. **터미널**을 열고 아래 한 줄을 붙여넣고 엔터:

```bash
curl -sSL https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main/install.sh | bash
```

2. 설치 중 브라우저가 열리면 **NotebookLM에서 사용하는 Google 계정**으로 로그인.

3. Claude Code를 재시작하면 `/notebooklm-analyze` 커맨드를 바로 사용할 수 있습니다.

## 저장 폴더 변경

기본 저장 위치는 `~/notebooklm/` 입니다. 변경하려면:

- Windows: `%USERPROFILE%\.claude\commands\scripts\notebooklm_analyze.py`
- Mac/Linux: `~/.claude/commands/scripts/notebooklm_analyze.py`

파일을 열어 `SAVE_DIR` 변수를 원하는 경로로 수정하세요.

## 필요 환경

- [Claude Code](https://claude.ai/code)
- Python 3.8 이상 (설치 스크립트가 자동 확인)
- `notebooklm` Python 패키지 (설치 스크립트가 자동 설치)
- Google 계정 (NotebookLM 접근용)
