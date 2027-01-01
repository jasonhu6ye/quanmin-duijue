import numpy as np,sys,json
def load(f,step):
    L=open(f).read().split('\n');st=[];J=[];i=0
    while 'MOTION' not in L[i]:
        t=L[i].split();i+=1
        if not t:continue
        if t[0] in('ROOT','JOINT','End'):
            J.append(dict(n=t[1] if t[0]!='End' else J[st[-1]]['n']+'_e',p=st[-1] if st else -1,c=[]));st.append(len(J)-1)
        elif t[0]=='OFFSET':J[st[-1]]['o']=np.array(list(map(float,t[1:4])))
        elif t[0]=='CHANNELS':J[st[-1]]['c']=t[2:]
        elif t[0]=='}':st.pop()
    n=int(L[i+1].split()[1]);D=np.array([list(map(float,x.split())) for x in L[i+3:i+3+n] if x.strip()])[::step]
    N=len(D);P={};R={};k=0;out={}
    for j,b in enumerate(J):
        r=np.tile(np.eye(3),(N,1,1));pos=np.tile(b['o'],(N,1))
        for c in b['c']:
            v=D[:,k];k+=1
            if 'position' in c:pos[:,'XYZ'.index(c[0])]=v
            else:
                a=np.radians(v);C,S=np.cos(a),np.sin(a);m=np.tile(np.eye(3),(N,1,1));q='XYZ'.index(c[0]);x,y=[(1,2),(2,0),(0,1)][q];m[:,x,x]=C;m[:,y,y]=C;m[:,x,y]=-S;m[:,y,x]=S;r=r@m
        if b['p']<0:P[j]=pos;R[j]=r
        else:P[j]=P[b['p']]+np.einsum('nij,nj->ni',R[b['p']],pos);R[j]=R[b['p']]@r
        out[b['n']]=P[j]
    return out
if __name__=='__main__':
    o=load(sys.argv[1],4);print(list(o),len(o['Hips']))
