# 遠端 zip：只抓需要的檔
import urllib.request,io,zipfile
class RF(io.RawIOBase):
    def __init__(s,u):
        s.u=u; r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=30); s.n=int(r.headers['Content-Length']); s.p=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def readinto(s,b):
        if s.p>=s.n: return 0
        e=min(s.n,s.p+len(b))-1; d=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':f'bytes={s.p}-{e}'}),timeout=60).read(); b[:len(d)]=d; s.p+=len(d); return len(d)
def op(u): return zipfile.ZipFile(io.BufferedReader(RF(u),1<<20))
