#!/bin/bash
# 실제 크롬 화면 녹화: rec.sh <before|after> <화면 번호 1~9> <초> [내리는 횟수]. 먼저 site 폴더에서 python3 -m http.server 8123 실행. Xvfb, openbox, xdotool, xclip 필요
mkdir -p /tmp/scr; cp "$(dirname "$0")/code.js" /tmp/scr/; cd /tmp/scr; N=$1; D=:9$2; export DISPLAY=$D LANGUAGE=ko LANG=C.UTF-8
Xvfb $D -screen 0 2000x2020x24 >/dev/null 2>&1 & X=$!; sleep 1
openbox >/dev/null 2>&1 & O=$!
P=/tmp/scr/prof$2; rm -rf $P; mkdir -p $P/Default
cat > $P/Default/Preferences <<'J'
{"devtools":{"preferences":{"currentDockState":"\"bottom\"","panel-selectedTab":"\"console\"","panel-selected-tab":"\"console\"","disable-self-xss-warning":"true","inspector-view.split-view-state":"{\"horizontal\":{\"size\":300}}","InspectorView.splitViewState":"{\"horizontal\":{\"size\":300}}","language":"\"ko\"","uiTheme":"\"default\""}},"browser":{"show_home_button":false}}
J
B=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1)
$B --no-sandbox --user-data-dir=$P --lang=ko --no-first-run --no-default-browser-check --disable-infobars --test-type --force-device-scale-factor=2.6 --window-position=0,0 --window-size=769,777 --disable-features=Translate http://localhost:8123/$N.html >/tmp/scr/ch$2.log 2>&1 & C=$!
sleep 5; W=$(xdotool search --onlyvisible --class chrom | tail -1); xdotool windowsize $W 2000 2020 windowmove $W 0 0; sleep 1
ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 30 -video_size 2000x2020 -i $D -c:v libx264 -preset ultrafast -crf 12 -t $3 $N.mp4 & F=$!; S=$(date +%s.%N); : > $N.log
l(){ echo "$(echo "$(date +%s.%N)-$S"|bc) $1" >> $N.log; }
xdotool mousemove 1000 900; sleep 1; l scroll; for i in $(seq 1 ${4:-7}); do xdotool click 5; sleep .28; done; sleep .5; l up; for i in $(seq 1 9); do xdotool click 4; sleep .06; done; sleep .8; l pos; for i in 1 2; do xdotool click 5; sleep .25; done; sleep .8
l f12; xdotool key F12; sleep 3; l console
xclip -selection clipboard < code.js; xdotool mousemove 1000 1850 click 1; sleep .8; l paste; xdotool key ctrl+v; sleep 1.5; l enter; xdotool key Return; sleep 2
l scroll2; xdotool mousemove 1000 600; for i in $(seq 1 12); do xdotool click 5; sleep .3; done; sleep 1; l end
wait $F; kill $C $O $X; cat $N.log
