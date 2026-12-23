#!/bin/bash
# 打包成網頁：量化 GLB、貼圖轉 WebP。THREE=<three 套件資料夾> GT=<gltf-transform>
O=$OPUS_WORK/out; D=$OPUS_WORK/site; mkdir -p $D; cd "$(dirname "$0")"
$GT quantize $O/fighter_raw.glb $D/fighter.glb --quantize-position 14 --quantize-normal 10 --quantize-texcoord 14 >/dev/null
$GT quantize $O/busts_raw.glb $D/busts.glb --quantize-position 14 --quantize-normal 10 --quantize-texcoord 14 >/dev/null
python3 - $O $D <<'P'
import sys; from PIL import Image; import glob, os
for f in glob.glob(sys.argv[1] + '/t_*.png'):
    n = os.path.basename(f)[2:-4]; Image.open(f).save(f'{sys.argv[2]}/{n}.webp', quality=90 if 'nrm' in n else 88, method=5)
P
cp viewer/* $D/; cp $THREE/build/three.module.min.js $THREE/build/three.core.min.js $D/; cp $THREE/examples/jsm/controls/OrbitControls.js $D/
sed "s#../utils/BufferGeometryUtils.js#./BufferGeometryUtils.js#; s#../utils/SkeletonUtils.js#./SkeletonUtils.js#" $THREE/examples/jsm/loaders/GLTFLoader.js > $D/GLTFLoader.js; cp $THREE/examples/jsm/utils/{BufferGeometryUtils,SkeletonUtils}.js $D/
B=$(cat $D/fighter.glb $D/{Head,Body,Shorts,GloveL,GloveR}_{col,nrm,orm}.webp $D/Eye_col.webp | wc -c); sed -i "s/window.BYTES || 15e6/$B/" $D/app.js; ls -la $D | awk '{print $5,$9}'
