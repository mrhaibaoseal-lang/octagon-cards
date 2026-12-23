import json,sys
o=None
for k in sys.argv[1:]:
 d=json.load(open(f'/tmp/m/t_{k}.json')); o=o or d; o['takes'][k]=d['takes'][k]
o['takes']={k:o['takes'][k] for k in sys.argv[1:]}
json.dump(o,open('/tmp/m/site/takes.json','w'),separators=(',',':'))
