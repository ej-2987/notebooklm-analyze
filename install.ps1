# NotebookLM Analyze - Windows 설치 스크립트
# 사용법: PowerShell에서 아래 한 줄 실행
# irm https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main/install.ps1 | iex

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "=== NotebookLM Analyze 설치 시작 ===" -ForegroundColor Cyan
Write-Host ""

# 1. Python 확인
Write-Host "[1/4] Python 확인 중..." -ForegroundColor Yellow
try {
    $pyVersion = python --version 2>&1
    Write-Host "      OK: $pyVersion" -ForegroundColor Green
} catch {
    Write-Host ""
    Write-Host "Python이 설치되어 있지 않습니다." -ForegroundColor Red
    Write-Host "아래 링크에서 Python을 설치한 뒤 이 스크립트를 다시 실행해주세요:" -ForegroundColor Red
    Write-Host "https://www.python.org/downloads/" -ForegroundColor White
    exit 1
}

# 2. notebooklm 패키지 설치
Write-Host "[2/4] notebooklm 패키지 설치 중..." -ForegroundColor Yellow
python -m pip install notebooklm -q
Write-Host "      OK" -ForegroundColor Green

# 3. 파일 복사
Write-Host "[3/4] 파일 설치 중..." -ForegroundColor Yellow
$commandsDir = "$env:USERPROFILE\.claude\commands"
$scriptsDir = "$commandsDir\scripts"
New-Item -ItemType Directory -Force -Path $scriptsDir | Out-Null

$baseUrl = "https://raw.githubusercontent.com/ej-2987/notebooklm-analyze/main"
Invoke-WebRequest "$baseUrl/notebooklm-analyze.md" -OutFile "$commandsDir\notebooklm-analyze.md"
Invoke-WebRequest "$baseUrl/scripts/notebooklm_analyze.py" -OutFile "$scriptsDir\notebooklm_analyze.py"
Write-Host "      OK" -ForegroundColor Green

# 4. 저장 경로 설정
Write-Host "[4/5] 분석 결과 저장 폴더 설정..." -ForegroundColor Yellow
$defaultSaveDir = "$env:USERPROFILE\notebooklm"
Write-Host "      기본 경로: $defaultSaveDir" -ForegroundColor Gray
Write-Host "      다른 경로를 원하면 입력하고 엔터, 기본값 사용은 그냥 엔터:" -ForegroundColor White
$inputDir = Read-Host "      저장 경로"
if ([string]::IsNullOrWhiteSpace($inputDir)) {
    $saveDir = $defaultSaveDir
} else {
    $saveDir = $inputDir.Trim()
}
# notebooklm_analyze.py 의 SAVE_DIR 교체
$pyFile = "$scriptsDir\notebooklm_analyze.py"
$pyContent = Get-Content $pyFile -Raw -Encoding UTF8
$pyContent = $pyContent -replace 'SAVE_DIR\s*=\s*r?"[^"]*"', "SAVE_DIR = r`"$saveDir`""
$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText($pyFile, $pyContent, $utf8NoBom)
Write-Host "      저장 경로 설정 완료: $saveDir" -ForegroundColor Green

# 5. Google 로그인
Write-Host "[5/5] Google 계정 로그인..." -ForegroundColor Yellow
Write-Host "      브라우저가 열리면 NotebookLM에서 사용하는 Google 계정으로 로그인해주세요." -ForegroundColor White
python -m notebooklm login

Write-Host ""
Write-Host "=== 설치 완료! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Claude Code에서 아래와 같이 사용하세요:" -ForegroundColor Cyan
Write-Host "/notebooklm-analyze https://notebooklm.google.com/notebook/..." -ForegroundColor White
Write-Host ""
Write-Host "저장 폴더를 바꾸고 싶다면:" -ForegroundColor Yellow
Write-Host "$scriptsDir\notebooklm_analyze.py" -ForegroundColor White
Write-Host "파일의 SAVE_DIR 변수를 원하는 경로로 수정하세요." -ForegroundColor Yellow
Write-Host ""
