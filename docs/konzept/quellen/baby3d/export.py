from build2 import *
import trimesh, base64
from trimesh.ray.ray_pyembree import RayMeshIntersector
rng=np.random.default_rng(3)
ST={10:dict(hd=1.72,limb=.60,fat=0,thin=.75,cheek=-0.,hands=((.16,-.36,.22),(.26,-.62,.18))),
    14:dict(hd=1.52,limb=.72,fat=0,thin=.75,cheek=.1),
    20:dict(hd=1.34,limb=.84,fat=0,thin=.55,cheek=.2,hands=((.13,-.27,.20),(.30,-.60,.16))),
    28:dict(hd=1.24,limb=.86,fat=.15,thin=.1,cheek=.35),
    40:dict(hd=1.17,limb=.84,fat=.8,thin=0,cheek=.55,hands=((.17,-.30,.20),(.32,-.60,.16)))}
def cone(n,k,spread):
    # k Strahlen je Punkt, cosinusverteilt
    N=len(n); a=rng.random((N,k))*2*np.pi; z=np.sqrt(1-rng.random((N,k))*spread); r_=np.sqrt(np.maximum(0,1-z*z))
    t=np.cross(n,np.where(np.abs(n[:,:1])>.8,[[0,1.,0]],[[1.,0,0]])); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(n,t)
    return (t[:,None]*(r_*np.cos(a))[...,None]+b[:,None]*(r_*np.sin(a))[...,None]+n[:,None]*z[...,None])
out={}
for w,c in ST.items():
    v,m,G,Sg,p=fetus(**c); C=(m.max(0)+m.min(0))/2; s=2./np.linalg.norm((m.max(0)-m.min(0))[1:]); q=(m-C)*s; n=normals(q)
    I=RayMeshIntersector(trimesh.Trimesh(q,TRI,process=False)); K=48
    d=cone(n,K,1.); o=np.repeat(q+n*.004,K,0); loc,ir,_=I.intersects_location(o,d.reshape(-1,3),multiple_hits=False); ds=np.full(NB*K,9.); ds[ir]=np.linalg.norm(loc-o[ir],axis=1)
    ao=np.clip(ds/.55,0,1).reshape(NB,K).mean(1); ao=smooth(ao[:,None],2)[:,0]
    d=cone(-n,24,.6); o=np.repeat(q-n*.004,24,0); loc,ir,_=I.intersects_location(o,d.reshape(-1,3),multiple_hits=False); ds=np.full(NB*24,.0); ds[ir]=np.linalg.norm(loc-o[ir],axis=1)
    th=np.median(ds.reshape(NB,24),axis=1); th=np.clip(smooth(th[:,None],2)[:,0]/.7,0,1)
    P=lambda b:(p[b]-C)*s; red=np.zeros(NB)
    def spot(c_,r_,k=1): 
        global red; red=np.maximum(red,k*np.exp(-(np.linalg.norm(q-c_,axis=1)/r_)**2))
    v0=joints(v); H=lambda x:((p['head']+Sg['head']*(G['head']@(x-v0[B['head']['head']])))-C)*s
    eL,eR=H(v0['eye.L____head']),H(v0['eye.R____head']); hs=s*Sg['head']; up=G['head']@np.array([0,1.,0]); fw=G['head']@np.array([0,0,1.])
    for e in (eL,eR): spot(e-up*.34*hs+fw*.1*hs,.17*hs,.7); spot(e+fw*.12*hs,.10*hs,.22); th=np.maximum(th,1.1*np.exp(-(np.linalg.norm(q-e,axis=1)/(.24*hs))**2)); ao=np.maximum(ao,.62*np.exp(-(np.linalg.norm(q-e-fw*.1*hs,axis=1)/(.15*hs))**2))
    mid=(eL+eR)/2; spot(mid-up*.26*hs+fw*.35*hs,.10*hs,.7); spot(mid-up*.44*hs+fw*.22*hs,.085*hs,1.)
    for S in 'LR':
        for b,r_ in (('lowerleg01',.13),('lowerarm01',.10),('foot',.10)): spot(P(b+'.'+S),r_,.55)
        for f in range(1,6): spot(P(f'finger{f}-3.{S}'),.035,.8); spot(P(f'finger{f}-1.{S}'),.03,.45); spot(P(f'toe{f}-1.{S}'),.045,.7)
    ear=np.zeros(NB); xl=np.abs((q-mid)@(G['head']@np.array([1.,0,0]))); 
    hb=np.asarray(W[:,order.index('head')].todense()).ravel(); yy=(q-mid)@up/hs; zz=(q-mid)@fw/hs
    red=np.maximum(red,.6*np.clip((xl/hs-.60)/.08,0,1)*(np.abs(yy+.12)<.30)*(zz<-.2)*(hb>.3))
    hair=np.clip((yy-.42+np.clip(-zz-.15,0,.6)*1.05)/.28,0,1)*(hb>.25); hair=smooth(hair[:,None],4)[:,0]
    ni=int(np.argmax(np.abs(target('stomach/stomach-navel-out')[:NB]).sum(1)))
    heart=(P('spine02')+fw*0)*.5+P('spine01')*.5+ (G['spine02']@np.array([.10,0,.45]))*s
    out[w]=dict(q=q,a=np.stack([ao,th,red,hair],1),nav=q[ni],nn=n[ni],heart=heart,mid=mid,hx=G['head']@np.array([1.,0,0]),hu=up,hs=hs,cr=mid+up*.62*hs-fw*.62*hs,ey=(eL-mid)@(G['head']@np.array([1.,0,0]))/hs); print(w,'Nabel',q[ni].round(2),n[ni].round(2),'Herz',heart.round(2),'ao',ao.min().round(2),ao.mean().round(2),'dick',th.mean().round(2))
b64=lambda a:base64.b64encode(a.tobytes()).decode()
from embryo import w6,w8,mesh
from scipy import sparse as sp
em=[]
for w,fn in ((6,w6),(8,w8)):
    q,f=mesh(fn); C=(q.max(0)+q.min(0))/2; s=(1.75 if w==6 else 1.95)/np.linalg.norm((q.max(0)-q.min(0))[1:]); off=C; q=(q-C)*s; N=len(q); n=normals(q,f)
    E2=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A2=sp.coo_matrix((np.ones(len(E2)),(E2[:,0],E2[:,1])),shape=(N,N)); A2=((A2+A2.T)>0).astype(float).tocsr(); L2=sp.diags(1/np.asarray(A2.sum(1)).ravel())@A2
    I=RayMeshIntersector(trimesh.Trimesh(q,f,process=False))
    def shoot(n_,K,spr,sg):
        d=cone(n_,K,spr); o=np.repeat(q+n_*.004,K,0); loc,ir,_=I.intersects_location(o,d.reshape(-1,3),multiple_hits=False); ds=np.full(N*K,sg); ds[ir]=np.linalg.norm(loc-o[ir],axis=1); return ds.reshape(N,K)
    ao=np.clip(shoot(n,48,1.,9.)/.45,0,1).mean(1); th=np.median(shoot(-n,24,.6,0.),1)
    for _ in range(3): ao=L2@ao; th=L2@th
    T=lambda x,y,z=0:(np.array([z,y,-x])-off)*s
    red=np.zeros(N); dk=np.zeros(N)
    for sgn in (1,-1):
        e=T(-.368,.335,.215*sgn) if w==6 else T(-.268,.270,.290*sgn); dk=np.maximum(dk,np.clip(1-(np.linalg.norm(q-e,axis=1)/s-(.030 if w==6 else .036))/.016,0,1))
    h=T(-.17,-.10) if w==6 else T(.02,-.02); red=np.maximum(red,np.exp(-(np.linalg.norm(q-h,axis=1)/(.19*s))**2)*(1. if w==6 else .35)); lv=T(-.08,-.27) if w==6 else T(.0,-.16); red=np.maximum(red,.8*np.exp(-(np.linalg.norm(q-lv,axis=1)/(.17*s))**2))
    nav=T(-.22,-.33) if w==6 else T(-.17,-.24); em.append(dict(n=N,i=b64(f.astype('<u2')),e=1,s=[dict(w=w,p=b64((q*20000).round().astype('<i2')),a=b64((np.clip(np.stack([ao,np.clip(th/.75,0,1),red,dk],1),0,1)*255).round().astype('u1')),nav=nav.round(4).tolist(),nn=[0,-.25,.97],h=h.round(3).tolist(),mid=[0,0,0],hx=[1,0,0],hu=[0,1,0],hs=1,cr=[0,0,0],ey=0)])); print('Embryo',w,N,len(f),'ao',ao.mean().round(2),'dick',th.mean().round(2))
js=[*em,{'n':NB,'e':0,'i':b64(TRI.astype('<u2')),'s':[dict(w=w,p=b64((o['q']*20000).round().astype('<i2')),a=b64((np.clip(o['a'],0,1)*255).round().astype('u1')),nav=o['nav'].round(4).tolist(),nn=o['nn'].round(3).tolist(),h=o['heart'].round(3).tolist(),mid=o['mid'].round(4).tolist(),hx=o['hx'].round(4).tolist(),hu=o['hu'].round(4).tolist(),hs=round(float(o['hs']),4),cr=o['cr'].round(4).tolist(),ey=round(float(o['ey']),4)) for w,o in out.items()]}]
t=json.dumps(js,separators=(',',':')); open('babydata.json','w').write(t); print('KB',len(t)//1024)
