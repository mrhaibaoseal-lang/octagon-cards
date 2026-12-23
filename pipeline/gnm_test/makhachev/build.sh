set -e
cd /home/user/assets/mk; S=/home/user/assets/scripts; B=/home/user/venv-bpy/bin/python; G=/home/user/venv-gnm/bin/python
$G $S/hair.py; cp $S/d3.py .
$B $S/e1_bold.py > e1.log 2>&1 || { tail -15 e1.log; exit 1; }
cp v3/bold.glb site2/Bold_col.webp site2/EyeBold.webp view/
node $S/shot.js $PWD/view '[[0,0],[-90,0],[90,0],[180,0],[-40,15],[0,35]]' k
python3 -I -c "
from PIL import Image
S=Image.new('RGB',(1800,1440))
for i in range(6): S.paste(Image.open(f'view/k{i}.jpg'),((i%3)*600,(i//3)*720))
S.save('k.jpg')
"
