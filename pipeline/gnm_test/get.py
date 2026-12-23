import json,re,subprocess,urllib.parse as U
UA='Mozilla/5.0 (compatible; reference-fetch/1.0)'
def g(u,o=None): 
    r=subprocess.run(['curl','-sL','-m','40','-A',UA,'-w','\n%{http_code}',u]+(['-o',o] if o else []),capture_output=True); return r.stdout.decode('utf8','ignore')
api='https://commons.wikimedia.org/w/api.php?format=json&action=query&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1600&'
seen={}
for q in ('generator=search&gsrnamespace=6&gsrlimit=50&gsrsearch=Topuria','generator=categorymembers&gcmtype=file&gcmlimit=50&gcmtitle=Category:Ilia_Topuria'):
    t=g(api+q); 
    try: j=json.loads(t.rsplit('\n',1)[0])
    except Exception: print('bad',t[:200]); continue
    for p in j.get('query',{}).get('pages',{}).values():
        i=p['imageinfo'][0]; seen[p['title']]=(i['width'],i['height'],i['extmetadata'].get('LicenseShortName',{}).get('value'),i.get('thumburl') or i['url'])
for k,v in seen.items(): print(k,v[:3])
json.dump(seen,open('commons.json','w'))
h=g('https://www.ufc.com/athlete/ilia-topuria'); print('ufc',h[-4:],len(h)); u=set(re.findall(r'https?://[^"\'\s<>]*?(?:TOPURIA|topuria)[^"\'\s<>]*?\.(?:png|jpg|jpeg|webp)[^"\'\s<>]*',h)); u|=set(re.findall(r'og:image" content="([^"]+)',h)); print('\n'.join(sorted(u)))
json.dump(sorted(u),open('ufc.json','w'))
