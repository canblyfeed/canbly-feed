# 캔블리 네이버 블로그 임시저장 자동화 설치 (윈도우)
# 사용법: install_naver_windows.bat 을 더블클릭하거나, PowerShell에서
#   powershell -ExecutionPolicy Bypass -File install_naver_windows.ps1 네이버블로그아이디
param([string]$BlogId)
$ErrorActionPreference = "Stop"
if (-not $BlogId) { $BlogId = Read-Host "네이버 블로그 아이디를 입력하세요 (blog.naver.com/아이디)" }
$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python -ErrorAction SilentlyContinue }
if (-not $py) {
  Write-Host "파이썬이 없습니다. https://www.python.org/downloads/ 에서 설치하고(설치 첫 화면에서 'Add python.exe to PATH' 체크) 다시 실행하세요."
  Read-Host "Enter를 누르면 닫힙니다"; exit 1
}
$Dir = Join-Path $env:USERPROFILE "canbly-blog"
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
Set-Location $Dir
$Raw = "https://raw.githubusercontent.com/canblyfeed/canbly-feed/main/scripts/naver_draft.py"
Invoke-WebRequest -UseBasicParsing $Raw -OutFile "naver_draft.py"
"{`"blog_id`": `"$BlogId`"}" | Out-File -Encoding ascii "config.json"
& $py.Source -m venv venv
& ".\venv\Scripts\python.exe" -m pip install -q --upgrade pip playwright
& ".\venv\Scripts\python.exe" -m playwright install chromium
# 매일 저녁 9시 실행 (컴퓨터가 꺼져 있었으면 켜진 뒤 실행). 로그인한 상태에서만 돈다(브라우저 창이 떠야 하므로)
$cmd = "Set-Location '$Dir'; try { Invoke-WebRequest -UseBasicParsing '$Raw' -OutFile naver_draft.py } catch {}; .\venv\Scripts\python.exe naver_draft.py"
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -Command `"$cmd`""
$trigger = New-ScheduledTaskTrigger -Daily -At 21:00
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName "Canbly Naver Draft" -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Write-Host ""
Write-Host "설치 완료. 매일 21:00에 네이버 임시저장이 실행됩니다."
Write-Host "이제 네이버 로그인을 한 번 해 주세요. 창이 열리면 직접 로그인하고, 이 창으로 돌아와 Enter."
& ".\venv\Scripts\python.exe" naver_draft.py --login
Write-Host ""
Write-Host "첫 글을 화면을 보면서 시험하려면 아래를 실행하세요:"
Write-Host "  cd $Dir"
Write-Host "  .\venv\Scripts\python.exe naver_draft.py --date 2026-12-02 --watch"
Read-Host "Enter를 누르면 닫힙니다"
