# 只允許 numpy 陣列的安全讀檔，不執行 pickle 裡的任何其他東西
import pickle,numpy as np
OK={('numpy.core.multiarray','_reconstruct'),('numpy._core.multiarray','_reconstruct'),('numpy','ndarray'),('numpy','dtype'),('numpy.core.multiarray','scalar'),('numpy._core.multiarray','scalar'),('numpy.core.numeric','_frombuffer'),('numpy._core.numeric','_frombuffer')}
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n) in OK: return super().find_class(m,n)
        raise ValueError(f'拒絕 {m}.{n}')
def load(p): return U(open(p,'rb')).load()
