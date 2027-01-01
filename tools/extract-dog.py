# 四足动作：Quaternius Ultimate Animated Animals（CC0）里的哈士奇 → 侧面 2D 关节
import json,base64,sys,numpy as np
g=json.load(open(sys.argv[1]));B=[base64.b64decode(b['uri'].split(',',1)[1]) for b in g['buffers']]
def acc(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(B[v['buffer']],'<f4',a['count']*n,o).reshape(a['count'],n)
N=g['nodes'];par={c:i for i,n in enumerate(N) for c in n.get('children',[])};ix={n['name']:i for i,n in enumerate(N)}
def mat(t,r,s):
    x,y,z,w=r/np.linalg.norm(r);M=np.eye(4);M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s;M[:3,3]=t;return M
def samp(T,V,t,rot):
    i=min(max(np.searchsorted(T,t)-1,0),len(T)-2) if len(T)>1 else 0
    if len(T)==1:return V[0]
    k=np.clip((t-T[i])/(T[i+1]-T[i]),0,1);a,b=V[i],V[i+1]
    if rot and a@b<0:b=-b
    return a*(1-k)+b*k
LEG=[['FrontShoulder.L','FrontUpperLeg.L','FrontLowerLeg.L','FF.L'],['FrontShoulder.R','FrontUpperLeg.R','FrontLowerLeg.R','FF.R'],['BackLeg.L','BackUpperLeg.L','BackLowerLeg.L','FFB.L'],['BackLeg.R','BackUpperLeg.R','BackLowerLeg.R','FFB.R']]
PT=['Head','Neck1','Torso3','Torso','Back','Tail1','Tail3','Tail6']+sum(LEG,[])
out={}
for a in g['animations']:
    ch={};
    for c in a['channels']:
        s=a['samplers'][c['sampler']];ch[(c['target']['node'],c['target']['path'])]=(acc(s['input'])[:,0],acc(s['output']),s.get('interpolation'))
    D=max(v[0][-1] for v in ch.values());F=[]
    for f in range(int(D*30)+1):
        W={}
        def w(i):
            if i in W:return W[i]
            n=N[i];q={}
            for p,d in(('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])):
                v=ch.get((i,p));q[p]=samp(v[0],v[1],f/30,p=='rotation') if v else np.array(n.get(p,d),float)
            m=mat(q['translation'],q['rotation'],q['scale']);W[i]=w(par[i])@m if i in par else m;return W[i]
        P=[w(ix[k])[:3,3] for k in PT];hm=w(ix['Head']);h=hm[:3,1]/np.linalg.norm(hm[:3,1]);F.append(np.array(P+[P[0]+h*.35*np.linalg.norm(np.array(P[0])-P[2])]))
    out[a['name']]=np.array(F)
if __name__=='__main__':
    for k,v in out.items():print(k,v.shape)
    v=out['Idle'][0]
    for n,p in zip(PT+['nose'],v):print(n,np.round(p,2))
    np.save('dog.npy',out,allow_pickle=True)
    from PIL import Image,ImageDraw
    S=90/v[:,1].max()*.9;R=[('Idle',5),('Walk',2),('Gallop',1),('Attack',2),('Gallop_Jump',2),('Idle_HitReact1',2),('Idle_HitReact2',2),('Death',3)]
    im=Image.new('RGB',(150*13,130*len(R)),'white');d=ImageDraw.Draw(im)
    for r,(k,st) in enumerate(R):
        for c,f in enumerate(range(0,len(out[k]),st)):
            if c>12:break
            P=out[k][f];q=[(c*150+70+p[2]*S,r*130+115-p[1]*S) for p in P]
            for i,l in enumerate([[24,0,1,2,3,4,5,6,7],[8,9,10,11],[12,13,14,15],[16,17,18,19],[20,21,22,23]]):d.line([q[j] for j in l],fill=['#000','#c33','#36c','#c80','#293'][i],width=4)
            d.text((c*150+4,r*130+2),f'{k}{f}',fill='#000')
    im.save('dog.png')
