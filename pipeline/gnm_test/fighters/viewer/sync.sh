M=/home/user/assets/mk; V=/home/user/assets/view
cp $M/bw/out/bold_raw.glb $V/site/m.glb; cp $M/bw/out/ours_rest.json $V/site/m_rest.json; cp $M/site4/b_*.webp $V/site/; cd $V/site; for f in b_*.webp; do mv $f m_${f#b_}; done; cp $M/site3/b_HeadR.webp m_HeadR.webp; cp $M/site3/b_HeadL.webp m_HeadL.webp; cp $M/site2/EyeBold.webp m_Eye.webp
head -129 $V/play_app.js > app.js; cat $V/view.js >> app.js
