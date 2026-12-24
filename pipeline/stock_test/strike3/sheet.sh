# sheet.sh 輸出 "招 起,迄,間隔 [角度]"...：平行抽格後直接疊成一張
o=$1; shift; cd /tmp/w/strike; printf '%s\n' "$@" | awk '{print NR,$0}' | xargs -P 4 -L1 bash -c 'node shot.cjs /tmp/w/q_$0.jpg $1 $2 ${3:-0} ${W:-250} ${H:-330} ${C:-9} 2>&1 | grep -v "後腦\|喉嚨"'
python3 -c "
import sys;from PIL import Image
I=[Image.open(f'/tmp/w/q_{k+1}.jpg') for k in range(int(sys.argv[2]))]; s=Image.new('RGB',(max(i.width for i in I),sum(i.height for i in I))); y=0
for i in I: s.paste(i,(0,y)); y+=i.height
s.save(sys.argv[1],quality=82)" $o $#
