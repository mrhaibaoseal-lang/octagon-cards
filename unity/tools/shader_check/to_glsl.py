"""把 Forward pass 轉成瀏覽器能畫的 GLSL，給 look.cjs 用（要先裝 spirv-cross）。python3 to_glsl.py <URP 原始碼> <dxc_min> <輸出.json>"""
import re,subprocess,json,sys,os,tempfile
root,dxc,dst=sys.argv[1:4]; A=os.path.abspath(os.path.dirname(__file__)+'/../../Assets/Shaders')+'/'; SPV=tempfile.mktemp('.spv')
BASE='SHADER_API_VULKAN UNITY_COMPILER_DXC UNITY_UV_STARTS_AT_TOP UNITY_REVERSED_Z'.split(); out={}
def go(key,f,keys):
    t=open(A+f).read(); sh=''.join(re.findall(r'HLSLINCLUDE(.*?)ENDHLSL',t,re.S)); body=re.search(r'Name "Forward".*?HLSLPROGRAM(.*?)ENDHLSL',t,re.S)[1]
    code=re.sub(r'#pragma (?:vertex|fragment|target|shader_feature|multi_compile).*','',sh+body); o={}
    for st,e,p,x in(('vertex','Vert','vs_6_0','vert'),('fragment','Frag','ps_6_0','frag')):
        d=''.join(f'#define {k} 1\n' for k in BASE+['SHADER_STAGE_'+st.upper(),'_ADDITIONAL_LIGHTS']+keys)+'#define SHADER_TARGET 45\n#define UNITY_VERSION 60000701\n'
        r=subprocess.run([dxc,e,p,root,A,SPV],input=d+code,capture_output=True,text=True); assert r.returncode==0,r.stdout[:800]
        c=['spirv-cross',SPV,'--stage',x]
        g=subprocess.run(c+['--version','300','--es']+(['--fixup-clipspace'] if x=='vert' else []),capture_output=True,text=True); assert g.returncode==0,(key,g.stderr)
        j=json.loads(subprocess.run(c+['--reflect'],capture_output=True,text=True).stdout); s=g.stdout
        s=s.replace('out_var_','v_') if x=='vert' else s.replace('in_var_','v_')
        o[x]=s; o[x+'U']={u['name']:{'size':u['block_size'],'m':{m['name']:[m['offset'],m.get('array_stride',0)] for m in j['types'][u['type']]['members']}} for u in j.get('ubos',[])}
    out[key]=o; print(key,len(o['frag']),list(o['fragU']),re.findall(r'uniform.*sampler.*',o['frag']))
F='Fighter.shader'; H='FighterHair.shader'
go('Body',F,['_PART_BODY','_NORMALS']); go('Head',F,['_PART_HEAD','_NORMALS']); go('Eye',F,['_PART_EYE']); go('Plain',F,['_PART_PLAIN'])
go('Card',H,['_KIND_CARD']); go('CardCut',H,['_KIND_CARD','_CUT']); go('Shell',H,['_KIND_SHELL','_CUT']); go('Unlit',H,['_KIND_UNLIT'])
json.dump(out,open(dst,'w'))
