---
description: NotebookLM URL을 받아 자동으로 목차 생성 → 항목별 심층 분석 → MD 파일 저장까지 한 번에 실행합니다.
argument-hint: <notebooklm_url> [출력파일명.md]
---

사용자 입력: **$ARGUMENTS**

## 역할

너는 아래 절차를 **사용자에게 추가 질문이나 확인 요청 없이** 자동으로 끝까지 실행한다.

## 실행 절차

### 1. 인수 확인

`$ARGUMENTS`에서 첫 번째 토큰을 `<URL>`로, 두 번째 토큰(있으면)을 `<출력파일명>`으로 사용한다.

- URL이 `https://notebooklm.google.com/notebook/` 형식이 아니면 사용자에게 올바른 URL을 요청하고 종료.
- 출력 파일명이 없으면 스크립트가 자동으로 생성한다.

### 2. 사전 조건 확인

아래를 순서대로 확인한다. 문제가 있으면 해결될 때까지 사용자를 안내한 뒤 진행한다.

**2-1. Python 확인**
```
python --version
```
- 실패 시: "Python이 설치되어 있지 않습니다. https://www.python.org/downloads/ 에서 설치 후 다시 시도해주세요." 안내 후 종료.

**2-2. notebooklm 패키지 확인**
```
python -m notebooklm --version
```
- 실패 시: 아래 명령을 자동 실행하고 결과를 보고한다.
```
pip install notebooklm
```

**2-3. 로그인 상태 확인**
```
python -m notebooklm status
```
- 미로그인 또는 실패 시: "Google 계정 로그인이 필요합니다. 브라우저가 열리면 로그인해주세요." 안내 후 아래 실행:
```
python -m notebooklm login
```

### 3. 스크립트 경로 확인 및 실행

스크립트 경로를 OS에 맞게 자동 결정한다:
- Windows: `%USERPROFILE%\.claude\commands\scripts\notebooklm_analyze.py`
- Mac/Linux: `~/.claude/commands/scripts/notebooklm_analyze.py`

아래 명령을 **timeout 600000ms**로 실행한다 (항목 수에 따라 최대 20분 소요):

```
PYTHONIOENCODING=utf-8 python "<스크립트경로>" "<URL>" [<출력파일명>]
```

스크립트가 자동으로 수행하는 작업:
1. URL에서 노트북 ID 추출
2. NotebookLM에 목차 생성 요청
3. 목차 항목 파싱 (텍스트 파싱 → 실패 시 JSON 재요청 폴백)
4. 각 소분류 항목에 대해 심층 질의 (사례 포함, 모든 요건·절차·기준·효과)
5. 전체 답변을 하나의 MD로 묶어 저장 (저장 경로는 `notebooklm_analyze.py` 내 `SAVE_DIR` 변수로 설정)

### 4. 오류 처리

| 오류 상황 | 조치 |
|-----------|------|
| `인증 오류` / `authentication` | `python -m notebooklm login` 실행 후 재시도 안내 |
| `스크립트 없음` | 설치 안내: "install.ps1(Windows) 또는 install.sh(Mac)을 다시 실행해주세요." |
| `목차 파싱 실패` | 스크립트 출력 그대로 전달, 수동 진행 방법 안내 |

### 5. 결과 보고

스크립트 완료 후 사용자에게:
- 저장된 파일의 **절대 경로** (마크다운 링크)
- 분석된 **항목 수**
- **총 글자 수 / 줄 수**
