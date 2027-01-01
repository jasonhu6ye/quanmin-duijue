import json,base64,numpy as np
R=json.load(open('raw2.json'));C=json.load(open('cmu.json'))
U=dict(RA=('Sword_Regular_A',3,13),RB=('Sword_Regular_B',2,13),RC=('Sword_Regular_C',0,27),HC=('Sword_Heavy_Combo',3,86),SA=('Sword_Attack',6,32),RD=('Sword_Dash',2,13),BK=('Sword_Block',2,20),PJ=('Punch_Jab',0,20),PC=('Punch_Cross',0,24),MH=('Melee_Hook',0,14),MR=('Melee_Hook_Rec',0,18),SD=('Shield_Dash',0,24),OT=('OverhandThrow',3,30),HK=('Hit_Knockback',0,25),JG=('Jog_Fwd_Loop',0,28),SP=('Sprint_Loop',0,20),WK=('Walk_Loop',0,40),NJ=('NinjaJump_Start',0,10),NL=('NinjaJump_Land',0,24),
SI=('Sword_Idle',0,50),HH=('Hit_Head',0,13),HB=('Hit_Chest',0,10),
LG=('LayToIdle',2,46),BI=('c13_17',904,977),BT=('c13_17',294,306),BJ=('c13_17',638,668),BC=('c13_17',256,284),BB=('c13_17',588,628),BL=('c13_17',1148,1168),BR=('c13_17',148,172),BH=('c14_03',1003,1032),BU=('c17_10',522,558),
SWa=('c02_08',190,222),SWb=('c02_08',232,262),SWc=('c02_07',204,234),SWd=('c02_07',446,474),SWu=('c02_08',274,304),SWl=('c02_09',172,206),SWw=('c02_07',386,436),ST=('c16_57',18,50))
m=[];o=[]
for k,(n,a,b) in U.items():
    F=(C if n[0]=='c' else R)[n][a:b+1];m.append(f'{k},{a},{len(F)}');o+=[np.array(f)[:22] for f in F]
D=np.load('dog.npy',allow_pickle=True).item();dm=[];do=[]
for k,(n,a,b,st) in dict(I=('Idle',0,100,4),W=('Walk',0,32,1),G=('Gallop',0,17,1),A=('Attack',0,36,1),J=('Gallop_Jump',0,28,1),H=('Idle_HitReact1',0,20,1),K=('Idle_HitReact2',0,20,1),D=('Death',0,32,1)).items():
    F=D[n][a:b+1:st];dm.append(f'{k},{len(F)}');do.append(np.stack([F[:,:,2]*.96+F[:,:,0]*.28,F[:,:,1]],2).reshape(len(F),-1))
d=base64.b64encode(np.round(np.concatenate(do)*1000).astype('<i2').tobytes()).decode()
x=np.round(np.array(o)*1000).astype('<i2');b=base64.b64encode(x.tobytes()).decode();open('pack19.txt','w').write(json.dumps([';'.join(m),b]));open('dogpack.txt','w').write(json.dumps([';'.join(dm),d]));print(len(b),x.shape,len(d))
