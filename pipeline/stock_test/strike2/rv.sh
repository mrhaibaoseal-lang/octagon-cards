# 審查用圖：正面連續格、命中近拍、紅藍頭頸、髖部
cd /tmp/w/strike; mkdir -p /tmp/rv; rm -f /tmp/rv/*_*.jpg
one(){ k=$1; ab=$(python3 -c "
import json;h=json.load(open('/tmp/w/site/takes.json'))['takes']['$k']['hits'][-1]['t'];print(f'{h-.1:.3f},{h+.2:.3f},.05')")
node shot.cjs /tmp/rv/${k}_front.jpg $k 0,1.7,.05 0 230 400 9; CLEAN=1 CU=1,Neck,1.5 node shot.cjs /tmp/rv/${k}_hit.jpg $k $ab 0,1,-1 300 300 7; CLEAN=1 CU=0,Neck,.9 node shot.cjs /tmp/rv/${k}_red.jpg $k 0,1.5,.25 0,1 280 280 7; CLEAN=1 CU=1,Neck,.9 node shot.cjs /tmp/rv/${k}_blue.jpg $k 0,1.5,.25 0,-1 280 280 7; CLEAN=1 CU=0,Hips,1.4 node shot.cjs /tmp/rv/${k}_hip.jpg $k 0,1.5,.15 0,1 250 250 11; }
one hook & one upper & one elbow & wait; one knee & one teep & wait
