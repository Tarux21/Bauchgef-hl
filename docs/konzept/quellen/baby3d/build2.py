from fetus import *
def aa(R0):
    a=np.degrees(np.arccos(np.clip((np.trace(R0)-1)/2,-1,1))); ax=np.array([R0[2,1]-R0[1,2],R0[0,2]-R0[2,0],R0[1,0]-R0[0,1]]); return (ax if np.linalg.norm(ax)>1e-9 else np.array([1.,0,0])),a
def part(R0,R1,t): ax,a=aa(R1@R0.T); return axis(ax,a*t)@R0
RACE=(('caucasian',.4),('asian',.35),('african',.25))
def fetus(hd=1.2,limb=.86,fat=.5,thin=0.,cheek=.6,curl=1.,extra={},hands=((.20,-.34,.20),(.30,-.62,.16)),trunk=1.):
    cfg={}
    for r_,k in RACE:
        cfg[f'macrodetails/{r_}-female-baby']=k
        for s_ in 'left','right': cfg[f'expression/units/{r_}/eye-{s_}-closure']=k*1.06
    if fat: cfg['macrodetails/universal-female-baby-averagemuscle-maxweight']=fat
    if thin: cfg['macrodetails/universal-female-baby-minmuscle-minweight']=thin
    for s_ in 'lr':
        cfg[f'ears/{s_}-ear-wing-decr']=.9; cfg[f'ears/{s_}-ear-scale-decr']=.3; cfg[f'cheek/{s_}-cheek-volume-incr']=cheek; cfg[f'cheek/{s_}-cheek-trans-down']=.3
    cfg.update({'nose/nose-scale-vert-decr':.3,'nose/nose-point-up':.4,'nose/nose-width3-decr':.25,'chin/chin-prominent-decr':.3,'mouth/mouth-scale-horiz-decr':.35,'mouth/mouth-upperlip-volume-incr':.4,'mouth/mouth-lowerlip-volume-incr':.3,'mouth/mouth-angles-up':.42,'mouth/mouth-laugh-lines-in':0,'forehead/forehead-trans-forward':.25,'head/head-round':.4})
    cfg.update(extra); v=shape(cfg)
    # Schaedel runder: obere Kopfhaelfte weich an ein Ellipsoid ziehen
    j=joints(v); hb=np.asarray(W[:,order.index('head')].todense()).ravel(); eye=(j['eye.L____head']+j['eye.R____head'])/2
    hv=v[:NB]; top=hv[hb>.9]; zc=(top[:,2].max()+top[:,2].min())/2-.06; yc=eye[1]+.28; c=np.array([0,yc,zc]); d=hv-c
    rad=np.array([.70,.72,.80])*(np.ptp(top[:,2])/1.62); q=np.linalg.norm(d/rad,axis=1); m=np.clip((hv[:,1]-eye[1]-.12)/.45,0,1); m=m*m*(3-2*m)*(hb>.35)*np.clip(hb*1.4,0,1)
    v[:NB]=c+d*(1+(1/np.maximum(q,1e-6)-1)*m*.8)[:,None]; v[:NB]=np.where((m>0)[:,None],smooth(v[:NB].copy(),3)*m[:,None]+v[:NB]*(1-m)[:,None],v[:NB])
    X=np.array([1.,0,0]); P={}; sc={'head':hd,'spine05':1.}
    add=lambda b,r: P.__setitem__(b,('add',r)); ab=lambda b,r:P.__setitem__(b,('abs',r))
    ab('root',rx(-52*curl))
    for b,a in dict(spine05=15,spine04=18,spine03=18,spine02=16,spine01=11,neck01=5,neck02=4,neck03=3,head=2).items(): add(b,rx(a*curl))
    for s,sg in ('L',1),('R',-1):
        th=u([.36*sg,.80 if s=='L' else .66,.80]); sh=u([-.46*sg,-.98,-.22 if s=='L' else .02])
        hip=j[f'upperleg01.{s}____head']; kn=j[f'lowerleg01.{s}____head']; an=j[f'foot.{s}____head']
        Rt=frame(th,X)@frame(kn-hip,X).T; Rs=frame(sh,X)@frame(an-kn,X).T
        ab('upperleg01.'+s,Rt);ab('upperleg02.'+s,Rt);ab('lowerleg01.'+s,Rs);ab('lowerleg02.'+s,Rs); ab('foot.'+s,axis(X,16)@Rs)
        sc['upperleg01.'+s]=limb; sc['upperarm01.'+s]=limb*1.03; sc['foot.'+s]=.94
        for t in range(1,6): add(f'toe{t}-1.{s}',rx(16))
    o,G,p,j,Sg=pose(v,P,sc)
    # Arme: Handgelenk per Zwei-Knochen-IK zum Mund bzw. Kinn
    jw='jaw____tail'; chin=p['head']+Sg['head']*(G['head']@(j[jw]-j[B['head']['head']]))
    for n,(s,sg) in enumerate((('L',1),('R',-1))):
        sh_=p['upperarm01.'+s]; k=Sg['upperarm01.'+s]; a0=j[f'upperarm01.{s}____head'];e0=j[f'lowerarm01.{s}____head'];w0=j[f'wrist.{s}____head']
        l1=np.linalg.norm(e0-a0)*k;l2=np.linalg.norm(w0-e0)*k; h=hands[n]; T=chin+np.array([h[0]*sg,h[1],h[2]]); d=T-sh_; D_=min(np.linalg.norm(d),(l1+l2)*.985); d=u(d)
        ca=(l1*l1+D_*D_-l2*l2)/(2*l1*D_); pole=np.array([.75*sg,-1.,.05]); pole=u(pole-d*(pole@d)); e=sh_+l1*(d*ca+pole*np.sqrt(max(0,1-ca*ca))); w=sh_+d*D_
        ua=u(e-sh_);fa=u(w-e); thumb0=j[f'finger1-2.{s}____head']-j[f'finger5-1.{s}____head']; bend=np.cross(ua,fa)
        f0=u(w0-e0); r0=u(e0-a0); b0=np.cross(r0,f0); b0=b0 if np.linalg.norm(b0)>.02 else np.cross(r0,[0,0,1.])
        Ru=frame(ua,bend)@frame(r0,b0).T; Rn=frame(fa,bend)@frame(f0,b0).T
        td=np.array([-.25*sg,.55,-.75]) if n==0 else np.array([-.5*sg,.65,-.45]); Rh=frame(fa,td)@frame(f0,thumb0).T
        ab('upperarm01.'+s,Ru);ab('upperarm02.'+s,part(Ru,part(Rn,Ru,1),1)); ab('lowerarm01.'+s,part(Rn,Rh,.35));ab('lowerarm02.'+s,part(Rn,Rh,.75))
        pn=u(np.cross(thumb0,f0)); wf=axis(u(np.cross(fa,Rh@pn)),0); ab('wrist.'+s,Rh)
        side=u(thumb0-f0*(thumb0@f0))
        cs=1 if s=='L' else -1; CU=[(24,34,22),(30,42,26)][n]
        for f in range(2,6):
            for q_,a in enumerate(CU,1): add(f'finger{f}-{q_}.{s}',axis(side,cs*(a+4*(f-2))))
        add(f'finger1-1.{s}',axis(f0,cs*18)); add(f'finger1-2.{s}',axis(side,cs*14))
    o,G,p,j,Sg=pose(v,P,sc)
    # Knie und Ellbogen: Drehung weich um den Gelenkpunkt fuehren statt Punkte zu mitteln (kein Knick, kein Volumenverlust)
    r0=v[:NB]
    for b in ['lowerleg01.L','lowerleg01.R','lowerarm01.L','lowerarm01.R']:
        par=B[b]['parent']; p1=par.replace('02','01'); b2=b.replace('01','02'); jj=j[B[b]['head']]; a0=u(u(j[B[b]['tail']]-jj)+u(jj-j[B[par]['head']]))
        wb=np.asarray(W[:,[order.index(x) for x in (b,b2,par,p1)]].sum(1)).ravel(); e=r0-jj; h=e@a0; R_=.46 if 'leg' in b else .30
        near=(np.linalg.norm(e,axis=1)<(1.35 if 'leg' in b else .95))&(wb>.35); t=np.clip(h/(2*R_*.85)+.5,0,1); t=t*t*(3-2*t)
        ax_,an_=aa(G[b]@G[par].T); ax_=u(ax_); idx=np.where(near)[0]; y=e[idx]@G[par].T; th=np.radians(an_)*t[idx]; c_,s_=np.cos(th)[:,None],np.sin(th)[:,None]
        rot=y*c_+np.cross(np.broadcast_to(ax_,y.shape),y)*s_+ax_*((y@ax_)[:,None])*(1-c_); neu=p[b]+Sg[b]*rot
        k=np.clip((wb[idx]-.35)/.5,0,1)*np.clip(((1.35 if 'leg' in b else .95)-np.linalg.norm(e[idx],axis=1))/.3,0,1); o[idx]=o[idx]*(1-k[:,None])+neu*k[:,None]
    m=deltamush(v,o,G,Sg,6)
    for b in ['lowerleg01.L','lowerleg01.R','lowerarm01.L','lowerarm01.R','upperleg01.L','upperleg01.R','upperarm01.L','upperarm01.R']:
        w_=np.clip(1.25-np.linalg.norm(m-p[b],axis=1)/(.5*Sg[b]),0,1)[:,None]; m=m*(1-w_)+smooth(m.copy(),6)*w_
    return v,m,G,Sg,p
def save(o,fn,s=None):
    c=(o.max(0)+o.min(0))/2; s=s or 2.0/np.linalg.norm((o.max(0)-o.min(0))[1:]); q=(o-c)*s; n=normals(q)
    np.concatenate([q.astype('f4').ravel(),n.astype('f4').ravel()]).tofile(fn+'.v'); TRI.astype('u4').tofile(fn+'.i')
if __name__=='__main__':
    v,m,G,Sg,p=fetus(); save(m,'b'); print(m.min(0),m.max(0))
