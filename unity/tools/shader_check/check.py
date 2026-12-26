"""不開 Unity 就編譯 .shader：抓出每個 Pass 的 HLSL 用微軟的 dxc 編。準備工具看 unity/README.md「檢查 shader」。
python3 check.py <URP 原始碼（裡面有 Packages/）> <dxc_min> <檔案.shader>...
抓得到語法、型別、找不到函式；抓不到 ShaderLab 語法和畫面對不對。"""
import os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
root,dxc=sys.argv[1:3]
BASE='SHADER_API_VULKAN UNITY_COMPILER_DXC UNITY_UV_STARTS_AT_TOP UNITY_REVERSED_Z'.split()
jobs=[]
for path in sys.argv[3:]:
    text=open(path).read(); shared=''.join(re.findall(r'HLSLINCLUDE(.*?)ENDHLSL',text,re.S))
    for name,body in re.findall(r'Name "(\w+)".*?HLSLPROGRAM(.*?)ENDHLSL',text,re.S):
        code=shared+body; groups=[g.split() for g in re.findall(r'#pragma (?:shader_feature|multi_compile)(?:_local)?(?:_vertex|_fragment)?((?: _\w*)+)\s*\n',code)]
        kinds=next((g for g in groups if re.match('_PART|_KIND',g[0])),['']); rest=[g for g in groups if g is not kinds]
        plain=re.sub(r'#pragma (?:vertex|fragment|target|shader_feature|multi_compile).*','',code)
        # 每個部位各編三次：其他關鍵字全關、全開（取最後一個）、全開（取第一個）
        for kind in kinds:
            for on in ([],[g[-1] for g in rest],[next(x for x in g if x!='_') for g in rest]):
                for stage,prof in(('vertex','vs_6_0'),('fragment','ps_6_0')):
                    keys=[k for k in dict.fromkeys([kind]+on) if k]
                    defs=''.join(f'#define {d} 1\n' for d in BASE+['SHADER_STAGE_'+stage.upper()]+keys)+'#define SHADER_TARGET 45\n#define UNITY_VERSION 60000701\n'
                    entry=re.search(rf'#pragma {stage} (\w+)',code)[1]
                    jobs.append((f'{os.path.basename(path)} {name} {stage} {" ".join(keys)}',defs+plain,[dxc,entry,prof,root,os.path.dirname(os.path.abspath(path))]))
def run(j): r=subprocess.run(j[2],input=j[1],capture_output=True,text=True,errors='replace'); return j[0],r.returncode,r.stdout+r.stderr
with ThreadPoolExecutor(os.cpu_count()) as ex: res=list(ex.map(run,jobs))
bad=[r for r in res if r[1]]; seen=set()
for n,c,o in bad:
    e='\n'.join([l for l in o.split('\n') if 'error' in l][:4]) or f'結束代碼 {c}'
    if e not in seen: seen.add(e); print('✗',n+'\n'+e)
print('✓' if not bad else '✗',f'編譯 {len(res)} 組，失敗 {len(bad)} 組'); sys.exit(bool(bad))
