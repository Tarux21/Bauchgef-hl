import numpy as np, json, glob, os, sys
from scipy import sparse
D=os.path.dirname(os.path.abspath(__file__))+'/mhdata/'
# ---------- Grundnetz
V=[];F=[];g=None
for l in open(D+'3dobjs/base.obj'):
    if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=='g ': g=l.split()[1]
    elif l[:2]=='f ' and g=='body': F.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
V=np.array(V); NB=max(max(f) for f in F)+1
TRI=np.array([t for f in F for t in ([f[0],f[1],f[2]],[f[0],f[2],f[3]])[:len(f)-2]])
_c={}
def target(n):
    if n not in _c:
        d=np.zeros_like(V)
        for l in open(D+'targets/'+n+'.target'):
            if l[0]!='#' and l.strip():
                a=l.split(); d[int(a[0])]=[float(x) for x in a[1:4]]
        _c[n]=d
    return _c[n]
R=json.load(open(D+'rigs/default.mhskel')); B=R['bones']; J=R['joints']
order=[];todo=list(B)
while todo:
    for b in list(todo):
        if B[b]['parent'] is None or B[b]['parent'] in order: order.append(b); todo.remove(b)
WJ=json.load(open(D+'rigs/default_weights.mhw'))['weights']
rows=[];cols=[];vals=[]
for i,b in enumerate(order):
    for v,w in WJ.get(b,[]):
        if v<NB: rows.append(v);cols.append(i);vals.append(w)
W=sparse.csr_matrix((vals,(rows,cols)),shape=(NB,len(order))); s=np.asarray(W.sum(1)).ravel(); s[s==0]=1; W=sparse.diags(1/s)@W
E_=np.vstack([TRI[:,[0,1]],TRI[:,[1,2]],TRI[:,[2,0]]]); A=sparse.coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),shape=(NB,NB)); A=((A+A.T)>0).astype(float).tocsr()
L=sparse.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
def smooth(v,n,k=.6):
    for _ in range(n): v=v+k*(L@v-v)
    return v
def normals(v,tri=TRI):
    n=np.zeros_like(v); c=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])
    for i in range(3): np.add.at(n,tri[:,i],c)
    return n/np.maximum(1e-12,np.linalg.norm(n,axis=1,keepdims=True))
def rx(a): a=np.radians(a);c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): a=np.radians(a);c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): a=np.radians(a);c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def u(v): v=np.array(v,float); return v/np.linalg.norm(v)
def axis(a,t):
    a=u(a);t=np.radians(t);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def between(a,b):
    a,b=u(a),u(b);c=np.cross(a,b);s=np.linalg.norm(c);d=a@b
    return np.eye(3) if s<1e-8 else axis(c,np.degrees(np.arctan2(s,d)))
def frame(d,s): # Knochenrichtung d, Seitenrichtung s -> Basis
    d=u(d); s=np.array(s,float); s=u(s-d*(s@d)); return np.column_stack([d,s,np.cross(d,s)])
def shape(cfg):
    v=V.copy()
    for n,k in cfg.items():
        if k: v=v+k*target(n)
    return v
def joints(v): return {k:v[i].mean(0) for k,i in J.items()}
def pose(v,P,scale={}):
    """P: Knochen -> ('add',R) relativ zum Elternknochen oder ('abs',R) in Weltachsen. scale: Knochen -> Faktor (vererbt)"""
    j=joints(v); G={};p={};Sg={}
    for b in order:
        h=j[B[b]['head']]; pa=B[b]['parent']
        if pa is None: G0=np.eye(3);p0=h;S0=1.
        else: G0=G[pa];S0=Sg[pa];p0=p[pa]+S0*(G0@(h-j[B[pa]['head']]))
        k=P.get(b); 
        G[b]=G0 if k is None else (G0@k[1] if k[0]=='add' else k[1])
        Sg[b]=S0*scale.get(b,1.); p[b]=p0
    M=np.stack([Sg[b]*G[b] for b in order]); H=np.stack([j[B[b]['head']] for b in order]); T=np.stack([p[b] for b in order])
    t=T-np.einsum('bij,bj->bi',M,H)
    x=v[:NB]
    Mv=(W@M.reshape(len(order),9)).reshape(NB,3,3); tv=W@t
    out=np.einsum('vij,vj->vi',Mv,x)+tv
    return out,G,p,j,Sg
def deltamush(rest,posed,G,Sg,n=14):
    # Details der Ruhehaltung auf die geglaettete Pose zurueckuebertragen
    rs=smooth(rest[:NB].copy(),n); ps=smooth(posed.copy(),n)
    def fr(v):
        n_=normals(v); nb=np.array([A.indices[A.indptr[i]] if A.indptr[i]<A.indptr[i+1] else i for i in range(NB)])
        t=v[nb]-v; t-=n_*(t*n_).sum(1,keepdims=True); t/=np.maximum(1e-9,np.linalg.norm(t,axis=1,keepdims=True)); return np.stack([n_,t,np.cross(n_,t)],2)
    fa,fb=fr(rs),fr(ps); d=np.einsum('vji,vj->vi',fa,rest[:NB]-rs); sc=np.asarray(W@np.array([Sg[b] for b in order]))
    return ps+np.einsum('vij,vj->vi',fb,d)*sc[:,None]
