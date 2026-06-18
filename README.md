# NotebookLM Analyze — Claude Code 스킬

NotebookLM URL 하나만 넣으면 자동으로 목차를 만들고, 항목별 심층 분석 결과를 마크다운 파일로 저장해주는 Claude Code 슬래시 커맨드입니다.

```
/notebooklm-analyze https://notebooklm.google.com/notebook/...
```

---

## 설치 방법 (처음 사용자도 5분이면 끝!)

### 1단계 — Claude Code 설치

아직 Claude Code가 없다면 [claude.ai/code](https://claude.ai/code) 에서 다운로드해서 설치하세요.

### 2단계 — 스킬 설치

**Windows 사용자:**

윈도우 키를 누르고 **PowerShell** 을 검색해서 실행하세요.

아래 줄을 그대로 복사해서 붙여넣고 엔터를 누르세요.

```powershell
irm https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main/install.ps1 | iex
```

**Mac 사용자:**

터미널을 열고 아래 줄을 그대로 복사해서 붙여넣고 엔터를 누르세요.

```bash
curl -sSL https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main/install.sh | bash
```

### 3단계 — Google 계정 로그인

설치가 끝나면 NotebookLM 로그인이 한 번 필요합니다. 딱 한 번만 하면 이후엔 자동으로 유지됩니다.

**Windows 사용자:**
1. 키보드에서 `윈도우 키 + R` 을 누르세요
2. 작은 창이 뜨면 `cmd` 라고 입력하고 확인
3. 검은 창(터미널)이 열리면 아래를 입력하고 엔터:
   ```
   python -m notebooklm login
   ```
4. 브라우저가 자동으로 열리면 NotebookLM에서 사용하는 **Google 계정으로 로그인**
5. 로그인 완료 후 브라우저 창을 닫기 전에, **터미널 창으로 돌아와서 엔터를 한 번 더** 누르세요

**Mac 사용자:**
터미널에서 동일하게 `python3 -m notebooklm login` 을 실행하면 됩니다.

### 4단계 — Claude Code 재시작 후 사용

Claude Code를 껐다가 다시 켜면 설치 완료입니다.

이제 Claude Code에서 아래처럼 입력하면 바로 사용할 수 있어요:

```
/notebooklm-analyze https://notebooklm.google.com/notebook/여기에URL붙여넣기
```

---

## 저장 위치 변경 (선택사항)

분석 결과 파일은 기본적으로 아래 폴더에 저장됩니다:
- Windows: `C:\Users\사용자이름\notebooklm\`
- Mac: `~/notebooklm/`

다른 폴더에 저장하고 싶다면 아래 파일을 메모장으로 열어서 `SAVE_DIR` 부분을 원하는 경로로 바꾸세요:
- Windows: `C:\Users\사용자이름\.claude\commands\scripts\notebooklm_analyze.py`
- Mac: `~/.claude/commands/scripts/notebooklm_analyze.py`
