/* Drehbares 3D-Baby. Grundnetz: MakeHuman (CC0), in Embryohaltung gebracht und je Woche geformt. */
function createBaby(cv,D){
 const g=cv.getContext("webgl2",{alpha:true,antialias:true,premultipliedAlpha:true,powerPreference:"low-power"});if(!g)return null;
 const dec=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
 /* Feinteilung nach Loop: aus 27.000 werden 107.000 Dreiecke */
 const topo=(I,n)=>{const E=new Map(),T=I.length/3,N=new Uint32Array(T*12),ed=[];const key=(a,b)=>a<b?a*65536+b:b*65536+a;
  const e=(a,b,c)=>{const k=key(a,b);let x=E.get(k);if(x===undefined){x=ed.length;E.set(k,x);ed.push([a,b,c,-1])}else ed[x][3]=c;return n+x};
  for(let t=0;t<T;t++){const a=I[t*3],b=I[t*3+1],c=I[t*3+2],x=e(a,b,c),y=e(b,c,a),z=e(c,a,b);N.set([a,x,z,x,b,y,z,y,c,x,y,z],t*12)}
  return{I:N,ed,n,m:n+ed.length}};
 const subdiv=(Q,A,tp)=>{const{ed,n,m}=tp,P=new Float32Array(m*3),B=new Uint8Array(m*4),S=new Float32Array(n*3),K=new Uint16Array(n);
  for(const[a,b]of ed){K[a]++;K[b]++;for(let k=0;k<3;k++){S[a*3+k]+=Q[b*3+k];S[b*3+k]+=Q[a*3+k]}}
  for(let i=0;i<n;i++){const c=K[i],w=c?.375:0;for(let k=0;k<3;k++)P[i*3+k]=c?Q[i*3+k]*(1-w)+S[i*3+k]/c*w:Q[i*3+k]}B.set(A);
  ed.forEach(([a,b,c,d],x)=>{const i=n+x;for(let k=0;k<3;k++)P[i*3+k]=d<0?(Q[a*3+k]+Q[b*3+k])/2:(Q[a*3+k]+Q[b*3+k])*.375+(Q[c*3+k]+Q[d*3+k])*.125;for(let k=0;k<4;k++)B[i*4+k]=(A[a*4+k]+A[b*4+k])/2});return[P,B]};
 const norm=(P,I)=>{const N=new Float32Array(P.length);for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,c=I[t+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const i of[a,b,c]){N[i]+=x;N[i+1]+=y;N[i+2]+=z}}
  for(let i=0;i<N.length;i+=3){const l=Math.hypot(N[i],N[i+1],N[i+2])||1;N[i]/=l;N[i+1]/=l;N[i+2]/=l}return N};
 const prog=(v,f)=>{const p=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){const o=g.createShader(t);g.shaderSource(o,"#version 300 es\nprecision highp float;\n"+s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.log(g.getShaderInfoLog(o));g.attachShader(p,o)}
  ["p0","n0","a0","p1","n1","a1"].forEach((n,i)=>g.bindAttribLocation(p,i,n));g.linkProgram(p);const u={};for(let i=0,k=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<k;i++){const n=g.getActiveUniform(p,i).name;u[n]=g.getUniformLocation(p,n)}return{p,u}};
 const VS=`in vec3 p0,n0,p1,n1;in vec4 a0,a1;uniform mat3 M;uniform mat4 S;uniform float K,Z,T,H;uniform vec3 hp;uniform bool sh;out vec3 P,N,O;out vec4 A;out vec4 L;
void main(){vec3 p=mix(p0,p1,K);vec3 n=normalize(mix(n0,n1,K));A=mix(a0,a1,K);O=p;
 float b=exp(-dot(p-hp,p-hp)*9.);p+=n*(b*(sin(T*1.5)*.008+H*.006));
 P=M*p;N=M*n;L=S*vec4(P+N*.012,1.);gl_Position=sh?S*vec4(P,1.):vec4(P.xy*Z,-P.z*.4,1.-P.z*.16);}`;
 const FS=`in vec3 P,N,O;in vec4 A;in vec4 L;uniform float G,H,T,cord,al,hs,ey,emb;uniform vec3 hp,mid,hx,hu,cw;uniform mat3 M;uniform highp sampler2DShadow sm;out vec4 o;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return ns(p)*.55+ns(p*2.1+3.)*.28+ns(p*4.3+7.)*.17;}
float vein(vec3 p){vec3 q=p*5.+2.2*vec3(fb(p*3.),fb(p*3.+5.),fb(p*3.+9.));return pow(1.-abs(fb(q)*2.-1.),14.);}
float ggx(float nh,float r){float a=r*r,d=nh*nh*(a*a-1.)+1.;return a*a/(3.1416*d*d);}
void main(){vec3 n=normalize(N),v=vec3(0,0,1);
 // feine Hautstruktur
 float e=.0035;vec3 q=O*150.;float b0=fb(q*.9)+.5*fb(O*62.);vec3 gr=vec3(fb((O+vec3(e,0,0))*135.)+.5*fb((O+vec3(e,0,0))*62.)-b0,fb((O+vec3(0,e,0))*135.)+.5*fb((O+vec3(0,e,0))*62.)-b0,fb((O+vec3(0,0,e))*135.)+.5*fb((O+vec3(0,0,e))*62.)-b0);
 vec3 nd=normalize(n-M*gr*mix(.20,.13,G)*(1.-cord*.6));
 vec3 l=normalize(vec3(-.45,.72,.62)),r=normalize(vec3(.75,.25,-.62)),f=normalize(vec3(.6,-.35,.7));
 // weicher Schatten
 vec3 s=L.xyz*.5+.5;float sd=0.;float an=h3(vec3(gl_FragCoord.xy,1.))*6.28;for(int i=0;i<12;i++){float t=float(i)*2.4+an,d=sqrt((float(i)+.5)/12.)*.013;sd+=texture(sm,vec3(s.xy+vec2(cos(t),sin(t))*d,s.z-.004));}sd/=12.;
 float ao=A.x,th=A.y;ao=pow(clamp(ao*1.25,0.,1.),1.15);
 // Hautfarbe
 vec3 al0=mix(vec3(.80,.43,.37),vec3(.88,.62,.53),G);float mo=fb(O*4.5+11.);al0*=mix(vec3(1.05,1.02,1.),vec3(.95,.82,.80),smoothstep(.35,.7,mo)*.8);
 al0=mix(al0,al0*vec3(1.05,.66,.62),clamp(A.z*1.15,0.,1.)*.75);
 float ve=vein(O*1.15)*mix(.55,.05,smoothstep(0.,.75,G));al0=mix(al0,vec3(.52,.16,.20),ve*(1.-cord));
 float ha=0.;if(emb>.5&&cord<.5)al0=mix(al0,vec3(.07,.05,.08),A.w*.93);if(cord<.5&&emb<.5){vec3 hf=cross(hx,hu),dc=O-cw,ca=normalize(hu*.8-hf*.6),cx=hx,cy=cross(ca,cx);float ra=length(dc)/hs,an2=atan(dot(dc,cx),dot(dc,cy))+ra*.55;
  float s1=ns(vec3(cos(an2)*70.,sin(an2)*70.,ra*7.)),s2=ns(vec3(cos(an2)*170.,sin(an2)*170.,ra*14.));float st=s1*.5+s2*.5;ha=A.w*smoothstep(.30,1.,G);al0=mix(al0,al0*vec3(.42,.32,.30),ha*(.42+.58*smoothstep(.36,.62,st))*(.55+.35*fb(O*9.)));
  // Brauen und Lidspalt
  vec3 ed=(O-mid)/hs;float X=abs(dot(ed,hx))-ey,Y=dot(ed,hu),Zf=dot(ed,hf);float bw=smoothstep(.042,.0,abs(Y-.165+X*X*1.5))*smoothstep(.20,.08,abs(X-.04))*step(0.,Zf);bw*=(.45+.55*smoothstep(.3,.7,ns(vec3(X*150.+Y*60.,Y*40.,3.))))*smoothstep(.25,.8,G);al0*=1.-bw*vec3(.26,.32,.34);
  float ls=smoothstep(.030,.004,abs(Y+.062-X*X*1.5))*smoothstep(.20,.14,abs(X))*step(.0,Zf);al0*=1.-ls*vec3(.45,.55,.55)*(.55+.45*G);}
 float hel=0.;if(cord>.5){float w=A.w;al0=mix(vec3(.84,.70,.67),vec3(.60,.20,.24),smoothstep(.55,.9,w)*.6);al0=mix(al0,vec3(.42,.30,.48),smoothstep(.25,.05,w)*.35);}
 // Licht mit Streuung unter der Haut (rot streut am weitesten)
 float d=dot(nd,l),dm=dot(n,l);vec3 wr=vec3(.42,.20,.13);vec3 df=clamp((mix(vec3(d),vec3(dm),vec3(.75,.3,.15))+wr)/(1.+wr),0.,1.);df*=df;
 vec3 shc=mix(vec3(.42,.16,.12),vec3(1.),vec3(sd,sd*sd*.4+sd*.6,sd*sd*.6+sd*.4));
 vec3 aoc=pow(vec3(ao),vec3(.75,1.12,1.22));
 vec3 c=al0*df*shc*vec3(1.58,1.44,1.34)*mix(vec3(1.),aoc,.55);
 c+=al0*aoc*mix(vec3(.27,.105,.10),vec3(.42,.255,.22),n.y*.5+.5);          // Umgebungslicht im Bauch
 c+=al0*max(0.,dot(nd,f)*.6+.4)*vec3(.17,.09,.075)*aoc;
 float tr=exp(-th*mix(3.4,4.6,G))*(.35+.65*max(0.,dot(-n,r)*.5+.5));c+=vec3(1.05,.22,.10)*tr*.34*(.4+.6*ao);  // Durchleuchtung
 float nv=max(0.,dot(nd,v)),fr=pow(1.-nv,4.);
 c+=vec3(1.,.46,.30)*max(0.,dot(nd,r))*.55*al0*ao+vec3(1.,.42,.28)*fr*.50*(.3+.7*ao);
 float fz=pow(1.-max(0.,dot(n,v)),2.2)*fb(O*110.);c+=vec3(1.,.66,.52)*fz*.16*smoothstep(.2,.6,G)*ao; // Flaum
 vec3 h=normalize(l+v),h2=normalize(f+v);float nh=max(0.,dot(nd,h)),F=.028+.5*pow(1.-max(0.,dot(h,v)),5.);
 c+=vec3(1.,.9,.82)*(ggx(nh,.40)*.42+ggx(nh,.62)*.62)*F*max(0.,d)*sd*1.75*ao+vec3(1.,.8,.7)*ggx(max(0.,dot(n,h2)),.5)*.028*.35*ao;
 c+=vec3(1.,.13,.07)*exp(-dot(O-hp,O-hp)*15.)*H*.55*(1.-cord);            // Herz
 c=mix(c,vec3(.42,.10,.09),smoothstep(.35,-1.3,P.z)*.42);                   // Tiefe im Fruchtwasser
 c=c*(1.+c*.12)/(1.+c*.52);c=pow(clamp(c,0.,1.),vec3(.80));c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,1.06);
 o=vec4(c*al,al);if(cord>.5){float x=smoothstep(1.35,.75,length(P.xy));o*=x;}}`;
 const A=prog(VS,FS),B=prog(VS,"out vec4 o;void main(){o=vec4(1.);}");
 const buf=(t,d)=>{const b=g.createBuffer();g.bindBuffer(t,b);g.bufferData(t,d,g.STATIC_DRAW);return b};
 const mesh=(P,At,I)=>{const N=norm(P,I);return{p:buf(g.ARRAY_BUFFER,P),n:buf(g.ARRAY_BUFFER,N),a:buf(g.ARRAY_BUFFER,At)}};
 // D: mehrere Netze (Embryo Woche 6, Embryo Woche 8, Fetus ab Woche 10 mit Wachstumsstufen)
 const sets=D.map(d=>{const tp=topo(new Uint16Array(dec(d.i)),d.n),ib=buf(g.ELEMENT_ARRAY_BUFFER,tp.I);return{e:d.e,ib,k:tp.I.length,st:d.s.map(s=>{const q=Float32Array.from(new Int16Array(dec(s.p)),x=>x/20000),[P,a]=subdiv(q,new Uint8Array(dec(s.a)),tp);return Object.assign({w:s.w,h:s.h,s,c:tube(s)},mesh(P,a,tp.I))})}});
 function tube(s){const n=s.nav,d=s.nn,pts=[[n[0]-d[0]*.05,n[1]-d[1]*.05,n[2]-d[2]*.05],[n[0],n[1]+d[1]*.12,n[2]+.15],[.02,n[1]-.03,n[2]+.38],[-.06,n[1]-.24,n[2]+.62],[-.22,n[1]-.58,n[2]+.74],[-.40,n[1]-.95,n[2]+.66],[-.44,n[1]-1.35,n[2]+.45]];
  const cr=(t)=>{const m=pts.length-1,x=Math.min(m-1e-6,t*m),i=Math.floor(x),f=x-i,p=k=>pts[Math.max(0,Math.min(m,k))];return[0,1,2].map(k=>{const a=p(i-1)[k],b=p(i)[k],c=p(i+1)[k],e=p(i+2)[k];return.5*(2*b+(c-a)*f+(2*a-5*b+4*c-e)*f*f+(3*b-a-3*c+e)*f*f*f)})};
  const R=150,K=18,P=[],a=[],I=[],r0=.036+.012*(1-Math.min(1,(s.w-10)/18));let u=[1,0,0];
  for(let i=0;i<=R;i++){const t=i/R,c=cr(t),e=cr(Math.min(1,t+.004)),b=cr(Math.max(0,t-.004)),T=e.map((x,k)=>x-b[k]),l=Math.hypot(...T);T.forEach((x,k)=>T[k]=x/l);const dt=u.reduce((z,x,k)=>z+x*T[k],0);u=u.map((x,k)=>x-dt*T[k]);const ul=Math.hypot(...u);u=u.map(x=>x/ul);const v=[T[1]*u[2]-T[2]*u[1],T[2]*u[0]-T[0]*u[2],T[0]*u[1]-T[1]*u[0]];
   for(let j=0;j<K;j++){const th=j/K*6.2832,ph=th*2-t*62,bu=Math.cos(ph),r=r0*(1+.16*bu+.05*Math.sin(t*40))*(i<5?1.25-.05*i:1);P.push(...[0,1,2].map(k=>c[k]+(u[k]*Math.cos(th)+v[k]*Math.sin(th))*r));a.push(Math.min(255,150+i*4),40,0,Math.round((bu*.5+.5)*255));if(i<R){const x=i*K+j,y=i*K+(j+1)%K;I.push(x,y,x+K,y,y+K,x+K)}}}
  const II=new Uint32Array(I);return Object.assign({i:buf(g.ELEMENT_ARRAY_BUFFER,II),k:II.length},mesh(new Float32Array(P),new Uint8Array(a),II))}
 const SZ=1024,tx=g.createTexture();g.bindTexture(g.TEXTURE_2D,tx);g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,SZ,SZ,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);
 const fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,tx,0);g.drawBuffers([g.NONE]);g.bindFramebuffer(g.FRAMEBUFFER,null);
 const bind=(a,b,i)=>{[[a.p,3,0],[a.n,3,1],[a.a,4,2],[b.p,3,3],[b.n,3,4],[b.a,4,5]].forEach(([x,s,k])=>{g.bindBuffer(g.ARRAY_BUFFER,x);g.enableVertexAttribArray(k);g.vertexAttribPointer(k,s,s===4?g.UNSIGNED_BYTE:g.FLOAT,s===4,0,0)});g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,i)};
 // Lichtansicht fuer den Schatten
 const nz=a=>{const l=Math.hypot(...a);return a.map(x=>x/l)},cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];const lz=nz([-.45,.72,.62]),lx=nz(cr([0,1,0],lz)),ly=cr(lz,lx),k=1/1.35;
 const SM=new Float32Array([lx[0]*k,ly[0]*k,-lz[0]*k,0,lx[1]*k,ly[1]*k,-lz[1]*k,0,lx[2]*k,ly[2]*k,-lz[2]*k,0,0,0,0,1]);
 g.enable(g.DEPTH_TEST);g.clearColor(0,0,0,0);
 return{gl:g,draw(o){const{w=20,yaw=0,pitch=0,t=0,heart=0,zoom=.86,cord=1}=o;const se=sets[w<7.4?0:w<9.5?1:2],st=se.st;let i=0;while(i<st.length-2&&w>st[i+1].w)i++;const a=st[i],b=st[i+1]||a,K=a===b?0:Math.max(0,Math.min(1,(w-a.w)/(b.w-a.w))),G=Math.max(0,Math.min(1,(w-10)/28));
  const c=Math.cos(yaw),s=Math.sin(yaw),d=Math.cos(pitch),e=Math.sin(pitch);const M=new Float32Array([c,e*s,-d*s,0,d,e,s,-e*c,d*c]);const hp=a.h.map((x,j)=>x+(b.h[j]-x)*K);
  for(const pass of[0,1]){const q=pass?A:B;g.useProgram(q.p);if(pass){g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,cv.width,cv.height)}else{g.bindFramebuffer(g.FRAMEBUFFER,fb);g.viewport(0,0,SZ,SZ)}
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);const u=q.u;g.uniformMatrix3fv(u.M,false,M);g.uniformMatrix4fv(u.S,false,SM);g.uniform1f(u.K,K);g.uniform1f(u.Z,zoom);g.uniform1f(u.T,t);g.uniform1f(u.H,heart);g.uniform3fv(u.hp,hp);g.uniform1i(u.sh,pass?0:1);if(pass){g.uniform1f(u.G,G);g.uniform1i(u.sm,0);g.uniform1f(u.al,1);g.uniform1f(u.cord,0);const L=n=>a.s[n].map((x,j)=>x+(b.s[n][j]-x)*K);g.uniform3fv(u.mid,L('mid'));g.uniform3fv(u.hx,L('hx'));g.uniform3fv(u.hu,L('hu'));g.uniform3fv(u.cw,L('cr'));g.uniform1f(u.hs,a.s.hs+(b.s.hs-a.s.hs)*K);g.uniform1f(u.ey,a.s.ey+(b.s.ey-a.s.ey)*K)}
   if(pass)g.uniform1f(u.emb,se.e);bind(a,b,se.ib);g.drawElements(g.TRIANGLES,se.k,g.UNSIGNED_INT,0);if(cord){if(pass){g.uniform1f(u.cord,1);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA)}bind(a.c,b.c,a.c.i);g.drawElements(g.TRIANGLES,a.c.k,g.UNSIGNED_INT,0);g.disable(g.BLEND)}}}}
}
