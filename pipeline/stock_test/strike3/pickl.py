import json,sys
A=json.load(open('/tmp/w/five.json')); k,n0,n1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
L=[x for x in A if x['k']==k and x['n']>40 and 1550<=int(x['i'])<=1900 or (x['k']==k=='knee' and x['n']>40)]
L=[x for x in L if x['oh']>1.25]
L.sort(key=lambda x:-(x['sc']-3*max(0,x['g']-.3)))
print(' '.join(f"{x['i']}:{x['w']}{x['s']}@{x['t']}" for x in L[n0:n1]))
