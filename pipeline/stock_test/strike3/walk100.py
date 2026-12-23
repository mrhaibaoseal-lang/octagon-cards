# 100STYLE（CC BY 4.0, Ian Mason）→ 跟 sm.py 同格式 (G,X)。兩邊靜止姿勢都是面向 +Z 的 T 字，世界旋轉直接搬
from glbs import load; from sm import OF,PA; import numpy as np
M=['Hips','LeftHip','RightHip','Chest','LeftKnee','RightKnee','Chest3','LeftAnkle','RightAnkle','Chest4','LeftToe','RightToe','Neck','LeftCollar','RightCollar','Head','LeftShoulder','RightShoulder','LeftElbow','RightElbow','LeftWrist','RightWrist']
def walk(style,mv='FW'):
    nm,G,X,*_=load(f'/tmp/w/st/{style}_{mv}.glb'); R=[G[a].as_matrix() for a in M]; R[10],R[11]=R[7],R[8]; P=[X['Hips']]
    for j in range(1,22): q=PA[j]; P.append(P[q]+np.einsum('nij,j->ni',R[q],OF[j]))
    return np.stack(R,1),np.stack(P,1)
