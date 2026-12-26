# 두 번째 시안의 그림을 모두 그린다. 사용: sh all2.sh <저장 폴더>
P=/tmp/bl/bin/python;O=${1:-/tmp/f2};mkdir -p $O
$P wall.py broken $O/broken.png 1 1 440 48 4 3
$P wall.py bed $O/bed.png 1 1 440 48 4 3
$P wall.py white $O/letters.png 4 2 300 40 0 1
$P wall.py green $O/wall.png 20 8 110 40
[ -f $O/sink.png ]||$P room2.py new $O/sink.png blue light 1100 40 near
for w in green white blue pink gray;do for f in light dark;do $P room2.py new $O/${w}_$f.png $w $f 1200 28;done;done
echo ok > $O/done
