# 枪斗师动作工程：控制器曲线在 Blender 里（bpy），这里负责把控制器解成 22 个骨点
import bpy,json,math,sys,numpy as np
D=math.pi/180
RAW=json.load(open('raw2.json'));WEST=json.load(open('west.json'))
v=lambda *a:np.array(a,float)
def rotY(p,a):c,s=math.cos(a),math.sin(a);return v(p[0]*c+p[2]*s,p[1],p[2]*c-p[0]*s)   # a>0 右肩向前（右边 x 为负）
def chain(S,T,a,b,pole):
    d=T-S;l=np.linalg.norm(d)or 1e-6;u=d/l;L=min(max(l,abs(a-b)+1e-3),(a+b)*.9985);q=pole-u*np.dot(pole,u);n=np.linalg.norm(q);q=q/n if n>1e-6 else v(0,0,1)
    x=(a*a-b*b+L*L)/(2*L);h=math.sqrt(max(0,a*a-x*x));return S+u*x+q*h,S+u*L
# 默认姿势：上身立直、侧身、肘往后收、枪口压在胯边，像随时要拔枪
ST=dict(hx=0,hz=-.03,hy=.045,yw=-.5,cy=.05,pt=-.03,bd=.05,nk=.2,rl=0,hr=0,sp=0,up=0,
 La=-72,Lr=.43,Lx=.06,Lg=-22,Lb=.6, Ra=-108,Rr=.42,Rx=-.05,Rg=-14,Rb=1,
 lz=.2,lx=.1,ly=0,lh=0,lp=0,lo=.1, rz=-.2,rx=-.1,ry=0,rh=6,rp=0,ro=-.7, fan=0,fz=0,hl=0,hr2=0)
CH=list(ST)
H0=.905;LT=.4;LS=.43
def solve(c,legs=None,torso=None):
    P=[None]*21;o=v(c['hx'],H0-c['hy']+c['up'],c['hz']);yw=c['yw'];w=yw+c['cy']
    P[0]=o
    def seg(p,pitch,roll,L):return p+rotY(v(math.sin(roll)*L,math.cos(pitch)*math.cos(roll)*L,math.sin(pitch)*L),0)
    p1,p2,p3=c['pt']*.75,c['pt'],c['pt']+c['bd']
    P[1]=seg(o,p1,c['rl']*.7,.261);P[2]=seg(P[1],p2,c['rl'],.142);P[3]=seg(P[2],p3+.06,c['rl'],.173);P[4]=seg(P[3],p3+c['nk'],c['rl']*.5+c['hr'],.185)
    m=P[2]+(P[3]-P[2])*.72
    for s,i,A in((1,5,'L'),(-1,13,'R')):
        a,r=c[A+'a']*D,c[A+'r'];push=.05*max(0,r-.4)/.145*math.cos(a)
        S=m+rotY(v(s*.185,-.01,0),w)+v(0,-math.sin(c['rl'])*s*.18,push);P[i]=S
        T=S+v(c[A+'x'],math.sin(a)*r,math.cos(a)*r)
        if A=='L' and c['fan']>0:
            T=T*(1-c['fan'])+(P2W+v(.02,.075+1.1*max(0,c['fz']),-.04+c['fz']*.8))*c['fan']
        k=c[A+'b'];pole=v(s*.55,-1,-.15)*(1-k)+v(s*.35,-.3,-1)*k
        e,wr=chain(S,T,.272,.272,pole);P[i+1]=e;P[i+2]=wr;g=c[A+'g']*D;P[i+3]=wr+v(0,math.sin(g)*.122,math.cos(g)*.122)
    for s,h,f in((1,9,'l'),(-1,17,'r')):
        H=o+rotY(v(s*.09,.0,0),yw);P[h]=H
        if legs is not None:
            q=legs;an=q[h+2]-q[0]+o;an[1]=q[h+2][1];t=q[h+3]-q[h+2];pole=(q[h+1]-(q[h]+q[h+2])/2);pole=pole/(np.linalg.norm(pole)+1e-6)+v(0,0,.15)
        else:
            out=c[f+'o'];fd=rotY(v(0,0,1),-out*(-1 if s>0 else 1)*-1) if 0 else v(math.sin(out),0,math.cos(out))
            an=v(c[f+'x']+(o[0]),.1,c[f+'z']);hh=c[f+'h']*D
            # 脚跟抬起绕脚尖转
            toe=an+fd*.2+v(0,-.08,0);b=-fd*.2+v(0,.08,0);l=.2154;ang=math.atan2(.08,.2)+hh;an=toe-fd*math.cos(ang)*l+v(0,math.sin(ang)*l,0);t=toe-an
            if c[f+'p']:
                a=c[f+'p']*D;t=fd*(math.cos(a)*.2)-v(0,math.sin(a)*.2,0)+v(0,-.02,0)
            an=an+v(0,c[f+'y'],0);pole=v(math.sin(out)*.8+s*.12,.12,1)
        K,A=chain(H,an,LT,LS,pole);P[h+1]=K;P[h+2]=A;P[h+3]=A+t/np.linalg.norm(t)*.215
        if P[h+3][1]<.02 and legs is None:P[h+3][1]=.02
    return P
def full(c,legs=None):
    global P2W
    if c['fan']>0:
        k=dict(c);k['fan']=0;P2W=v(0,0,0);P2W=solve(k,legs)[15]
    P=solve(c,legs)
    if c['sp']:
        a=c['sp']*D;o=P[0].copy();P=[rotY(v(p[0]-o[0],p[1],p[2]-o[2]),a)+v(o[0],0,o[2]) for p in P]
    # 枪套标记：3 都在手里 4 左枪入套 5 右枪入套 6 都入套
    L,R=c['hl']>.5,c['hr2']>.5
    return P,3+(1 if L else 0)+(2 if R else 0)
# ---- Blender 曲线 ----
OB=bpy.data.objects.new('枪斗师控制器',None);bpy.context.collection.objects.link(OB)
for k in CH:OB[k]=float(ST[k])
EZ={'S':('SINE','EASE_IN_OUT'),'E':('EXPO','EASE_OUT'),'I':('CUBIC','EASE_IN'),'O':('CUBIC','EASE_OUT'),'B':('BACK','EASE_OUT'),'L':('LINEAR','AUTO'),'Q':('QUAD','EASE_IN_OUT'),'H':('CONSTANT','AUTO')}
def curves(name,T,keys,base=ST):
    act=bpy.data.actions.new(name);act.use_fake_user=True;OB.animation_data_create();OB.animation_data.action=act
    last={k:(0,base[k]) for k in CH};pts={k:[(0,base[k],'L')] for k in CH}
    for f,e,c in keys:
        for k,x in c.items():pts[k].append((f,x,e))
    out={}
    for k in CH:
        fc=act.fcurve_ensure_for_datablock(OB,f'["{k}"]');q=sorted(pts[k],key=lambda z:z[0]);fc.keyframe_points.add(len(q))
        for i,(f,x,e) in enumerate(q):
            kp=fc.keyframe_points[i];kp.co=(f,x)
        for i in range(len(q)-1):
            kp=fc.keyframe_points[i];kp.interpolation,kp.easing=EZ[q[i+1][2]]
            if kp.interpolation=='BACK':kp.back=1.3
        fc.update();out[k]=fc
    return out
# 二阶弹簧：快停的动作自己带一点过冲和回摆
SPR=dict(pt=(.95,.55),bd=(.8,.5),nk=(.6,.5),rl=(.8,.6),La=(1.5,.72),Ra=(1.5,.72),Lg=(1.7,.62),Rg=(1.7,.62),cy=(1.2,.7),hz=(1.1,.75),hy=(1.1,.7))
def bake(fc,T,lead=1.25,raw=()):
    n=int(T)+1;S=4;C=[]
    val={}
    for k,f in fc.items():
        if k in SPR and k not in raw:
            w,z=SPR[k];x=f.evaluate(0);u=0;arr=[x];dt=1/8
            for i in range(1,(n-1)*8+1):
                t=f.evaluate(min(T,i/8+lead));u+=(w*w*(t-x)-2*z*w*u)*dt;x+=u*dt
                if i%8==0:arr.append(x)
            # 结尾收到准确的终点
            e=f.evaluate(T)
            for j in range(max(0,n-5),n):arr[j]+=(e-arr[j])*((j-(n-6))/5)
            val[k]=arr
        else:val[k]=[f.evaluate(i) for i in range(n)]
    return [{k:val[k][i] for k in val} for i in range(n)]
OUT={}
# 开枪的反冲走全身：肩先被顶回去，躯干后仰、膝盖吸收，头慢一拍，最后弹回来一点
def recoil(fr,shots):
    b=lambda d,w:(d/w)*math.exp(1-d/w) if d>0 else 0
    for t,w,a in shots:
        for i,c in enumerate(fr):
            d=i-t
            if d<=0 or d>16:continue
            f=(b(d,1.4)-.28*b(d-5,1.8))*a;h=(b(d-1,1.5)-.3*b(d-6,2))*a
            c['pt']-=.085*f;c['bd']-=.05*f;c['nk']+=.13*h-.05*f;c['hz']-=.035*f;c['hy']+=.035*f
            c['cy']+=(-.16 if w=='v' else .16 if w=='u' else 0)*f
# 脚步：脚要么踩死，要么抬起来迈过去，不许贴着地滑。转身时两只脚轮流换
def steps(F,long=7):
    N=len(F);G={h:np.array([P[h+2] for P,_ in F]) for h in(9,17)};st={h:dict(p=G[h][0].copy(),s=None) for h in G};out={h:np.zeros((N,3)) for h in G};air={h:G[h][:,1]>.3 for h in G}
    d2=lambda a,b:math.hypot(a[0]-b[0],a[2]-b[2])
    for i in range(N):
        for h,o in((9,17),(17,9)):
            S=st[h];g=G[h]
            if S['s'] is None and air[h][i]:S['p']=g[i].copy();S['air']=1;out[h][i]=g[i];continue
            if S.get('air'):S['air']=0;S['p']=g[i].copy()
            if S['s'] is None:
                # 往前看几帧：目标要走开多远
                k=min(N-1,i+2);e=max(d2(g[k],S['p']),d2(g[i],S['p']))
                O=st[o]['s'];busy=O and (i-O[0])<.6*(O[1]-O[0])
                if e>.075 and not busy or d2(g[i],S['p'])>.34:
                    te=i+3
                    while te<min(N-1,i+long) and d2(g[min(N-1,te+2)],g[te])>.04:te+=1
                    te=min(N-1,max(te,i+2))
                    if te>i and not air[h][te]:S['s']=(i,te,S['p'].copy(),g[te].copy())
            if S['s']:
                a,b,p,q=S['s'];u=min(1,(i-a)/(b-a));w=smooth(u);x=p*(1-w)+q*w;L=d2(p,q);x[1]=max(g[i][1],.1)+math.sin(math.pi*u)*(.035+.16*min(.6,L));out[h][i]=x
                if u>=1:S['p']=q.copy();S['s']=None
            else:out[h][i]=[S['p'][0],g[i][1],S['p'][2]]
    for i,(P,_) in enumerate(F):
        for h in(9,17):
            an=out[h][i];t=P[h+3]-P[h+2];H=P[h];K=P[h+1];m=(H+P[h+2])/2;pole=K-m;n=np.linalg.norm(pole);fd=t*v(1,0,1);fd/=np.linalg.norm(fd)+1e-6;pole=pole/(n+1e-6)*min(1,n*8)+fd*.4
            k2,a2=chain(H,an,LT,LS,pole);lift=max(0,an[1]-G[h][i][1])
            if lift>.01:t=t-v(0,min(.12,lift*.9),0);t=t/np.linalg.norm(t)*.215
            P[h+1],P[h+2],P[h+3]=k2,a2,a2+t
            if P[h+3][1]<.02:P[h+3][1]=.02
def clip(name,cn,T,keys,base=ST,legs=None,loop=0,raw=(),shots=(),foot=1,long=7,post=None):
    fr=bake(curves(name+' '+cn,T,keys,base),T,raw=raw);recoil(fr,shots);F=[];[post(i,c) for i,c in enumerate(fr) if post]
    for i,c in enumerate(fr):
        P,fl=full(c,legs(i) if legs else None);F.append([P,fl])
    if foot and not legs:steps(F[foot-1:],long)
    OUT[name]=dict(cn=cn,T=T,F=F,loop=loop)
def raw(name,cn,T,fn,loop=0):
    OUT[name]=dict(cn=cn,T=T,F=[fn(i/T if loop else i) for i in range(T+(0 if loop else 1))],loop=loop)
def A(a,r,x,g,b=None,s='L'):
    d={s+'a':a,s+'r':r,s+'x':x,s+'g':g}
    if b is not None:d[s+'b']=b
    return d
L=lambda *a:A(*a,s='L')
R=lambda *a:A(*a,s='R')
def K(f,e,*d,**k):
    o={}
    for q in d:o.update(q)
    o.update(k);return(f,e,o)
END=lambda f,e='S',**k:K(f,e,{**ST,**k})
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def mfr(F,f):
    i=min(len(F)-1,max(0,int(f)));j=min(len(F)-1,i+1);t=f-int(f);return[v(*F[i][k])*(1-t)+v(*F[j][k])*t for k in range(21)]
def save(path):
    json.dump({n:dict(cn=c['cn'],T=c['T'],loop=c['loop'],F=[[np.round(np.array(p),4).tolist(),f] for p,f in c['F']]) for n,c in OUT.items()},open(path,'w'))
