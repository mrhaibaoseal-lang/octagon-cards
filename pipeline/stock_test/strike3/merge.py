import json,sys
K=sys.argv[1:]; o=None
for k in K:
    d=json.load(open(f'/tmp/w/part_{k}.json'))
    if o is None: o=d
    else: o['takes'].update(d['takes'])
json.dump(o,open('/tmp/w/site/takes.json','w'),separators=(',',':'))
