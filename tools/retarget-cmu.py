# CMU 动捕 → 本游戏 22 点骨骼（30 帧/秒）
import numpy as np,json,sys
sys.path.insert(0,'/tmp/w')
from bvh import load
RAW=json.load(open('/tmp/w/raw2.json'));R0=np.array(RAW['Punch_Jab'][0][:21])
MAP=['Hips','Spine','Spine1','Neck1','Head_e','LeftArm','LeftForeArm','LeftHand','LeftHandIndex1','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightArm','RightForeArm','RightHand','RightHandIndex1','RightUpLeg','RightLeg','RightFoot','RightToeBase']
PAR=[-1,0,1,2,3,2,5,6,7,0,9,10,11,2,13,14,15,0,17,18,19]
LEN=[0]+[np.linalg.norm(R0[i]-R0[PAR[i]]) for i in range(1,21)]
def rt(f,win=45,yaw=0):
    o=load(f,4);S=np.stack([o[n] for n in MAP],1);N=len(S)
    side=(S[:,9]-S[:,17]);side=side+ (S[:,5]-S[:,13])*.6
    fw=np.stack([-side[:,2],side[:,0]],1)  # x,z 平面里的朝向
    fw=np.cross(side,[0,1,0]);fw=fw[:,[0,2]];k=np.ones(2*win+1)
    fw/=np.linalg.norm(fw,axis=1,keepdims=True);f2=np.stack([np.convolve(np.pad(fw[:,i],win,mode='edge'),k,'valid') for i in(0,1)],1)
    a=np.arctan2(f2[:,0],f2[:,1])+yaw;c,s=np.cos(a),np.sin(a)
    X=S[:,:,0]*c[:,None]-S[:,:,2]*s[:,None];Z=S[:,:,0]*s[:,None]+S[:,:,2]*c[:,None];S=np.stack([X,S[:,:,1],Z],2)
    leg=np.linalg.norm(S[0,9]-S[0,10])+np.linalg.norm(S[0,10]-S[0,11]);sc=(LEN[10]+LEN[11])/leg
    P=np.zeros((N,22,3));g=np.percentile(np.minimum(S[:,12,1],S[:,20,1]),5)
    P[:,0]=S[:,0]*sc;P[:,0,1]=(S[:,0,1]-g)*sc
    for i in range(1,21):
        d=S[:,i]-S[:,PAR[i]];P[:,i]=P[:,PAR[i]]+d/np.linalg.norm(d,axis=1,keepdims=True)*LEN[i]
    low=np.minimum(P[:,12,1],P[:,20,1]);
    lo=np.array([low[max(0,i-8):i+9].min() for i in range(N)]);lo=np.convolve(np.pad(lo,4,mode='edge'),np.ones(9)/9,'valid')
    P[:,:21,1]-=(lo-.02)[:,None]
    # 剑的方向：拇指一侧（握把方向），再顺着小臂带一点
    h,t,ix=o['RightHand'],o['RThumb'],o['RightHandIndex1'];fw3=ix-h;fw3/=np.linalg.norm(fw3,axis=1,keepdims=True);t=t-h if np.abs(t-h).max()>1e-6 else o['RThumb_e']-h
    t=t-fw3*(t*fw3).sum(1,keepdims=True);t/=np.linalg.norm(t,axis=1,keepdims=True);w=t+fw3*.55;w/=np.linalg.norm(w,axis=1,keepdims=True)
    P[:,21]=np.stack([w[:,0]*c-w[:,2]*s,w[:,1],w[:,0]*s+w[:,2]*c],1)
    root=P[:,0,[0,2]].copy();P[:,:21,0]-=root[:,None,0];P[:,:21,2]-=root[:,None,1]
    return P,root
if __name__=='__main__':
    C={}
    for f in sys.argv[1].split(','):
        P,r=rt(f'/tmp/w/{f}.bvh');C['c'+f]=np.round(P,4).tolist();print(f,len(P))
    json.dump(C,open('/tmp/w/cmu.json','w'))
