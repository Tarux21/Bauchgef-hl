import numpy as np
from skimage import measure
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r,rot=0):
    q=p-np.array(c); 
    if rot: c_,s_=np.cos(rot),np.sin(rot); q=np.stack([q[...,0]*c_+q[...,1]*s_,-q[...,0]*s_+q[...,1]*c_,q[...,2]],-1)
    r=np.array(r); k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,r,s):
    a=np.array(a,float);d=np.array(b,float)-a;q=p-a;h=np.clip((q@d)/(d@d),0,1); return np.linalg.norm(q-h[...,None]*d,axis=-1)-(r+(s-r)*h)
def w6(p):
    m=np.stack([p[...,0],p[...,1],np.abs(p[...,2])],-1)
    # Rueckenbogen als Spirale mit Schwanz
    pts=[];N=26
    for i in range(N+1):
        f=i/N; a=1.35-f*4.45; R=.50-.10*f**2; pts.append((.02+R*np.cos(a),-.06+R*1.08*np.sin(a),0,.205*(1-f)**.55+.035))
    d=np.full(p.shape[:-1],9.)
    for i in range(N): a,b=pts[i],pts[i+1]; d=smin(d,cap(p,a[:3],b[:3],a[3],b[3]),.05)
    # Ursegmente (Somiten)
    for i in range(3,24):
        a=pts[i]; n=np.array([a[0]-.02,(a[1]+.06),0]);n/=np.linalg.norm(n); c=np.array(a[:3])+n*a[3]*.72; c[2]=a[3]*.42; d=smin(d,np.linalg.norm(m-c,axis=-1)-a[3]*.27,.022)
    d=smin(d,ell(p,(-.12,.50,0),(.30,.27,.215),.35),.12)      # Kopf
    d=smin(d,ell(p,(-.36,.30,0),(.185,.20,.185),0),.10)        # Vorderhirn
    d=smin(d,ell(p,(.10,.52,0),(.20,.17,.17),0),.10)
    d=smax(d,-(np.linalg.norm(m-np.array([-.365,.335,.205]),axis=-1)-.05),.04); d=smin(d,np.linalg.norm(m-np.array([-.365,.335,.160]),axis=-1)-.052,.015)  # Auge
    for k,(x,y,r) in enumerate([(-.20,.12,.075),(-.11,.075,.068),(-.03,.05,.058)]): d=smin(d,ell(m,(x,y,.115),(r*.72,r*1.35,r),.55),.028)  # Kiemenboegen
    d=smin(d,ell(p,(-.17,-.10,0),(.17,.165,.165),0),.06)       # Herzwulst
    d=smin(d,ell(p,(-.08,-.29,0),(.17,.17,.15),0),.09)         # Leber
    d=smin(d,ell(m,(.13,-.06,.20),(.105,.075,.075),-.5),.045)  # Armknospe
    d=smin(d,ell(m,(.05,-.50,.125),(.075,.06,.06),.4),.045)    # Beinknospe
    return d
def w8(p):
    m=np.stack([p[...,0],p[...,1],np.abs(p[...,2])],-1)
    d=ell(p,(.02,.46,0),(.43,.37,.315),.25); d=smin(d,ell(p,(-.25,.30,0),(.21,.21,.215),0),.16); d=smin(d,ell(p,(.24,.40,0),(.21,.23,.22),0),.14)
    d=smin(d,ell(m,(-.30,.16,.07),(.10,.075,.085),0),.07)      # Oberkiefer
    d=smin(d,ell(p,(-.22,.075,0),(.125,.07,.12),.2),.05)       # Unterkiefer
    d=smin(d,ell(p,(-.435,.235,0),(.035,.05,.05),0),.05)       # Nase
    d=smax(d,-(ell(m,(-.36,.125,0),(.075,.012,.09),.1)),.018)  # Mundspalt
    d=smin(d,np.linalg.norm(m-np.array([-.262,.272,.225]),axis=-1)-.066,.03)     # Auge
    d=smin(d,ell(m,(.03,.13,.225),(.045,.055,.03),0),.03); d=smax(d,-(np.linalg.norm(m-np.array([.025,.13,.265]),axis=-1)-.022),.02) # Ohranlage
    P=[(.24,.27,.17),(.33,.08,.19),(.34,-.13,.20),(.27,-.34,.18),(.13,-.50,.13),(-.02,-.58,.065),(-.13,-.575,.030)]
    b=np.full(p.shape[:-1],9.)
    for a,c in zip(P,P[1:]): b=smin(b,cap(p,(a[0],a[1],0),(c[0],c[1],0),a[2],c[2]),.07)
    b=smin(b,ell(p,(.10,-.13,0),(.27,.25,.235),0),.12); d=smin(d,b,.10)
    d=smin(d,ell(p,(-.12,-.24,0),(.075,.075,.075),0),.06)       # Nabelansatz
    w=(-.18,-.075,.185); d=smin(d,smin(cap(m,(.19,.04,.19),(.02,-.13,.275),.078,.062),cap(m,(.02,-.13,.275),w,.060,.048),.03),.035)
    h=ell(m,(-.215,-.045,.165),(.062,.062,.028),.5)
    for k in range(5): t=.55+.42*(k-2)+1.75; c=(-.215+.095*np.cos(t),-.045+.095*np.sin(t),.158); h=smin(h,cap(m,(-.215,-.045,.165),c,.022,.018),.022)
    d=smin(d,h,.022)
    k=(-.13,-.36,.19); d=smin(d,smin(cap(m,(.14,-.43,.13),k,.082,.060),cap(m,k,(-.10,-.55,.13),.056,.042),.03),.035)
    f=ell(m,(-.155,-.60,.115),(.082,.038,.045),.25)
    for q in range(5): c=(-.225+.012*q,-.605-.012*q,.085+.016*q); f=smin(f,np.linalg.norm(m-np.array(c),axis=-1)-.019,.018)
    return smin(d,f,.025)
def mesh(fn,h=.0172):
    x=np.arange(-.82,.80,h);y=np.arange(-.95,1.0,h);z=np.arange(-.52,.5201,h); g=np.stack(np.meshgrid(x,y,z,indexing='ij'),-1); d=fn(g)
    v,f,_,_=measure.marching_cubes(d,0,spacing=(h,)*3); v+=[x[0],y[0],z[0]]
    # kleine Splitter entfernen
    import trimesh; t=trimesh.Trimesh(v,f,process=True); t=max(t.split(only_watertight=False),key=lambda q:len(q.faces)); 
    if t.volume<0: t.invert()
    v=np.array(t.vertices); f=np.array(t.faces); return np.stack([v[:,2],v[:,1],-v[:,0]],1),f
