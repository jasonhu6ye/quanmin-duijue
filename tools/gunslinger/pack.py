import json,base64,numpy as np
o=json.load(open('out.json'));h=[];D=[]
for k,c in o.items():
    F=[np.r_[np.array(f[0]).ravel()[:63],f[1]/1000] for f in c['F']]
    if c.get('loop'):
        N={'gidle':45,'gwalk':45,'grun':30,'gtired':45}[k];F=[F[round(i*len(F)/N)%len(F)] for i in range(N)]
    elif len(F)>100 and k!='TE':F=F[::2]+([F[-1]] if len(F)%2==0 else [])
    h.append(f"{k},{c['cn']},{len(F)},{1 if c.get('loop') else 0}");D+=F
b=base64.b64encode(np.round(np.array(D)*1000).astype('<i2').tobytes()).decode()
open('pack.js','w').write('const GUNP=["%s","%s"];'%(';'.join(h),b));print(len(b),len(D))
