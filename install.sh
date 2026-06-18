#!/bin/bash
# NotebookLM Analyze - Mac/Linux 설치 스크립트
# 사용법: 터미널에서 아래 한 줄 실행
# curl -sSL https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main/install.sh | bash

set -e

echo ""
echo "=== NotebookLM Analyze 설치 시작 ==="
echo ""

# 1. Python 확인
echo "[1/4] Python 확인 중..."
if ! command -v python3 &> /dev/null; then
    echo "Python이 설치되어 있지 않습니다."
    echo "아래 링크에서 Python을 설치한 뒤 이 스크립트를 다시 실행해주세요:"
    echo "https://www.python.org/downloads/"
    exit 1
fi
echo "      OK: $(python3 --version)"

# 2. notebooklm 패키지 설치
echo "[2/4] notebooklm 패키지 설치 중..."
pip3 install notebooklm -q
echo "      OK"

# 3. 파일 복사
echo "[3/4] 파일 설치 중..."
COMMANDS_DIR="$HOME/.claude/commands"
SCRIPTS_DIR="$COMMANDS_DIR/scripts"
mkdir -p "$SCRIPTS_DIR"

BASE_URL="https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main"
curl -sSL "$BASE_URL/notebooklm-analyze.md" -o "$COMMANDS_DIR/notebooklm-analyze.md"
curl -sSL "$BASE_URL/scripts/notebooklm_analyze.py" -o "$SCRIPTS_DIR/notebooklm_analyze.py"
echo "      OK"

# 4. Google 로그인
echo "[4/4] Google 계정 로그인..."
echo "      브라우저가 열리면 NotebookLM에서 사용하는 Google 계정으로 로그인해주세요."
python3 -m notebooklm login

echo ""
echo "=== 설치 완료! ==="
echo ""
echo "Claude Code에서 아래와 같이 사용하세요:"
echo "/notebooklm-analyze https://notebooklm.google.com/notebook/..."
echo ""
echo "저장 폴더를 바꾸고 싶다면:"
echo "$SCRIPTS_DIR/notebooklm_analyze.py"
echo "파일의 SAVE_DIR 변수를 원하는 경로로 수정하세요."
echo ""
