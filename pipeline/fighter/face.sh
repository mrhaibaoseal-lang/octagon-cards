# FIGHTER=名字 bash face.sh 工作資料夾   推好臉型（fit.png.npz）之後：貼圖、分區、誇張五官、對稱。GNM_PY＝裝了 GNM 的 python
set -e
P=$(cd "$(dirname "$0")" && pwd); M=$P/../gnm_test/makhachev; PY=${GNM_PY:-python3}; cd "$1"; mkdir -p view v2
"$PY" "$M/mesh.py"; cp mesh.npz mesh_raw.npz; "$PY" "$M/unfold.py"; "$PY" "$M/uvmap.py"; "$PY" "$M/a_mesh.py"; "$PY" "$M/post.py" base
cp base_fit.npz base.npz; "$PY" "$P/mask.py"; "$PY" "$M/d1.py"; "$PY" "$M/d2.py"
"$PY" "$P/exaggerate.py"; "$PY" "$M/post.py" cari; "$PY" "$M/skull.py"; "$PY" "$P/eyes.py"; "$PY" "$M/pose.py"
cp mask.npz mask_raw.npz; cp v2/alb.npz v2/alb_raw.npz; cp v2/disp.npz v2/disp_raw.npz
cp cari.npz cari_raw.npz
