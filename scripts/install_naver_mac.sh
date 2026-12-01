#!/bin/bash
# 캔블리 네이버 블로그 임시저장 자동화 설치 (맥)
# 사용법: 터미널에서  bash install_naver_mac.sh 네이버블로그아이디
set -e
BLOG_ID="$1"
if [ -z "$BLOG_ID" ]; then echo "사용법: bash install_naver_mac.sh 네이버블로그아이디"; exit 1; fi
DIR="$HOME/canbly-blog"
mkdir -p "$DIR" && cd "$DIR"
curl -fsSL https://raw.githubusercontent.com/canblyfeed/canbly-feed/main/scripts/naver_draft.py -o naver_draft.py
echo "{\"blog_id\": \"$BLOG_ID\"}" > config.json
python3 -m venv venv
./venv/bin/pip install -q --upgrade pip playwright
./venv/bin/python -m playwright install chromium
# 매일 아침 8시 30분 자동 실행 (맥이 잠자기였다면 깨어난 뒤 실행)
PLIST="$HOME/Library/LaunchAgents/com.canbly.naverdraft.plist"
mkdir -p "$HOME/Library/LaunchAgents" "$HOME/.canbly/logs"
cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
 <key>Label</key><string>com.canbly.naverdraft</string>
 <key>ProgramArguments</key><array>
  <string>/bin/bash</string><string>-c</string>
  <string>cd "$DIR" &amp;&amp; curl -fsSL https://raw.githubusercontent.com/canblyfeed/canbly-feed/main/scripts/naver_draft.py -o naver_draft.py; ./venv/bin/python naver_draft.py</string>
 </array>
 <key>StartCalendarInterval</key><dict><key>Hour</key><integer>8</integer><key>Minute</key><integer>30</integer></dict>
 <key>StandardOutPath</key><string>$HOME/.canbly/logs/launchd.log</string>
 <key>StandardErrorPath</key><string>$HOME/.canbly/logs/launchd.log</string>
</dict></plist>
P
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo ""
echo "설치 완료. 이제 네이버 로그인을 한 번 해 주세요:"
echo "  cd $DIR && ./venv/bin/python naver_draft.py --login"
echo "첫 글은 화면을 보면서 실행해 보세요:"
echo "  cd $DIR && ./venv/bin/python naver_draft.py --date 2026-12-02 --watch"
