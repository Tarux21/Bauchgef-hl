precision highp float;
uniform vec2 R,Q; uniform float T,G,E,C,H; uniform vec3 L1,L2,SK; // G 0..1 Reife, E 0..1 Embryo-Form
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float ell(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float cap(vec3 p,vec3 a,vec3 b,float r,float s){vec3 q=p-a,d=b-a;float h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h)-mix(r,s,h);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float cordD;
float embryo(vec3 p){
  p.xy*=rot(-.15); float d=ell(p-vec3(-.17,.36,0.),vec3(.40,.34,.27)); d=smin(d,ell(p-vec3(-.38,.12,0.),vec3(.2,.19,.18)),.14);
  vec3 a=vec3(.15,.3,0.); 
  for(int i=0;i<9;i++){float f=float(i+1)/9.,q=1.15-f*3.55;vec3 b=vec3(.0+.42*cos(q),-.14+.48*sin(q),0.);float r=mix(.22,.05,f*f)*(1.+.05*sin(float(i)*3.14));d=smin(d,cap(p,a,b,r,mix(.22,.045,f*f)),.07);a=b;}
  d=smin(d,length(p-vec3(-.06,-.06,0.))-.2-.012*sin(T*7.),.12);
  vec3 q=vec3(p.xy,abs(p.z)); float w=sin(T*.9)*.02;
  d=smin(d,cap(q,vec3(.16,-.02,.17),vec3(-.05,-.1+w,.29),.075,.07),.05); d=smin(d,cap(q,vec3(.12,-.45,.12),vec3(-.08,-.42-w,.24),.075,.065),.05);
  float cd=1e3;vec3 pr=vec3(-.02,-.25,0.); for(int i=1;i<8;i++){float f=float(i)/7.;vec3 c=vec3(-.02-1.*f,-.25-1.35*f*f+.04*sin(f*7.+T*.5),.0+.1*sin(f*4.));cd=min(cd,cap(p,pr,c,.06,.05));pr=c;}
  cordD=cd-d; return smin(d,cd,.05);
}
float map(vec3 p){
  if(E>.5) return embryo(p);
  float br=sin(T*1.6)*.012+H*.01;
  float plump=mix(.76,1.16,G), hd=mix(1.2,.97,G);
  // Kopf
  vec3 h=p-vec3(-.13,.5,0.); h.xy*=rot(-.30+sin(T*.5)*.03); h/=hd;
  float sz=abs(h.z);vec3 m=vec3(h.xy,sz);
  float d=ell(h-vec3(.07,.09,0.),vec3(.43,.385,.335));
  d=smin(d,ell(h-vec3(-.2,-.07,0.),vec3(.225,.25,.215)),.17);
  d=smin(d,length(m-vec3(-.265,-.165,.105))-.115*plump,.1);           // Wange
  d=smin(d,length(h-vec3(-.325,-.255,0.))-.062,.09);                    // Kinn
  d=smax(d,-(length(m-vec3(-.445,.0,.125))-.062),.09);                  // Augenhoehle
  d=smin(d,ell(m-vec3(-.355,-.005,.118),vec3(.058,.05,.066)),.025);     // Lid
  d=smin(d,cap(h,vec3(-.405,.02,0.),vec3(-.462,-.075,0.),.02,.034),.05);// Nase
  d=smin(d,length(m-vec3(-.437,-.083,.03))-.021,.022);
  d=smin(d,ell(m-vec3(-.424,-.146,.0),vec3(.036,.018,.058)),.02);       // Lippen
  d=smin(d,ell(m-vec3(-.41,-.186,.0),vec3(.034,.019,.048)),.02);
  vec3 e=m-vec3(.085,-.075,.305); e.xy*=rot(-.25); e.yz*=rot(.12); e.xz*=rot(.28);
  float ear=ell(e,vec3(.062,.096,.03)); ear=smax(ear,-ell(e-vec3(-.008,.0,.024),vec3(.036,.066,.024)),.018);
  d=smin(d,ear,.04); d*=hd;
  // Rumpf
  float b=cap(p,vec3(.1,.27,0.),vec3(.3,-.02,0.),.17*plump,.235*plump);
  b=smin(b,ell(p-vec3(.22,-.24,0.),vec3((.29+br)*plump,.33,(.27+br)*plump)),.34);
  b=smin(b,ell(vec3(p.xy,abs(p.z))-vec3(.2,-.56,.09),vec3(.25,.235,.2)*plump),.14);
  d=smin(d,b,.15);
  // Gliedmassen
  vec3 q=vec3(p.xy,abs(p.z)); float side=p.z>0.?1.:0.; float w=sin(T*.7+side*2.)*.025;
  vec3 el=vec3(-.03,-.2+w,.34),wr=vec3(-.3,.0+w*1.4,.17); 
  float a=cap(q,vec3(.16,.1,.215),el,.1*plump,.078*plump); a=smin(a,cap(q,el,wr,.077*plump,.05*plump),.05);
  vec3 hn=q-wr; hn.xy*=rot(-.5);
  float ha=ell(hn-vec3(-.03,.055,0.),vec3(.036,.055,.05)*mix(.85,1.05,G));
  for(int i=0;i<4;i++){float f=float(i);vec3 o=vec3(-.035,.1,-.036+f*.024);ha=smin(ha,cap(hn,o,o+vec3(-.045,.045-abs(f-1.3)*.008,0.),.0145,.012),.012);}
  ha=smin(ha,cap(hn,vec3(-.05,.03,-.03),vec3(-.095,.07,-.045),.016,.013),.018);
  a=smin(a,ha,.03);
  vec3 kn=vec3(-.3,-.33-w,.2),an=vec3(-.12,-.77+w*.5,.12);
  float l=cap(q,vec3(.2,-.62,.15),kn,.165*plump,.108*plump); l=smin(l,cap(q,kn,an,.105*plump,.058*plump),.05);
  vec3 fo=q-an; fo.xy*=rot(.25);
  float ft=smin(length(fo-vec3(.02,-.015,0.))-.05,ell(fo-vec3(-.09,-.045,0.),vec3(.115,.037,.052)),.05);
  for(int i=0;i<5;i++){float f=float(i);ft=smin(ft,length(fo-vec3(-.205+f*.007+step(3.5,f)*.012,-.05,-.04+f*.02))-(.0185-f*.0015),.012);}
  l=smin(l,ft,.035);
  d=smin(d,smin(a,l,.02),.035);
  // Nabelschnur
  if(C<.5){cordD=9.;return d;}
  float cd=1e3; vec3 pr=vec3(.0,-.18,0.),c=pr;
  for(int i=1;i<12;i++){float f=float(i)/11.;
    c=vec3(-.88*sin(min(f*2.5,1.57))+.10*sin(max(0.,f-.5)*9.),-.17-1.5*smoothstep(.12,1.1,f)*1.05+.03*sin(f*9.+T*.4),-.02+.13*sin(f*5.));
    cd=min(cd,cap(p,pr,c,.04,.04));pr=c;}
  float tw=atan(p.y+.4,p.z)*2.+p.x*46.+p.y*40.; cd+=sin(tw)*.006;
  cordD=cd-d; return smin(d,cd,.03);
}
vec3 nrm(vec3 p){vec2 e=vec2(.0015,-.0015);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 a=vec4(0,1,57,58)+dot(i,vec3(1,57,113));vec4 h0=fract(sin(a)*43758.5),h1=fract(sin(a+113.)*43758.5);vec4 h=mix(h0,h1,f.z);vec2 g=mix(h.xz,h.yw,f.x);return mix(g.x,g.y,f.y);}
vec3 rr(vec3 p){p.xy*=rot(-.15);return p;}
void main(){
  vec2 uv=(gl_FragCoord.xy*2.-R)/min(R.x,R.y)*1.24; uv+=vec2(-.04,-.06);
  vec3 ro=vec3(uv,3.),rd=vec3(0.,0.,-1.); float ay=Q.x+sin(T*.32)*.16, ax=Q.y+sin(T*.23)*.04;
  ro.yz*=rot(ax);rd.yz*=rot(ax);ro.xz*=rot(ay);rd.xz*=rot(ay);
  float t=1.7,d; float mn=1.; bool hit=false;
  for(int i=0;i<64;i++){d=map(ro+rd*t);mn=min(mn,d);if(d<.0016){hit=true;break;}t+=d*.92;if(t>4.6)break;}
  if(!hit){float g=exp(-mn*7.)*.16+smoothstep(.007,.0,mn)*.5;gl_FragColor=vec4(L2*g,g);return;}
  vec3 p=ro+rd*t; map(p); float cord=smoothstep(.02,-.02,cordD);
  vec3 n=nrm(p); n=normalize(n+(vec3(n3(p*42.),n3(p*42.+9.),n3(p*42.+17.))-.5)*.10);
  vec3 l1=vec3(-.5,.75,.55),l2=vec3(.9,.1,-.55); l1.yz*=rot(ax);l2.yz*=rot(ax);l1.xz*=rot(ay);l2.xz*=rot(ay); l1=normalize(l1);l2=normalize(l2);
  float w1=max(0.,(dot(n,l1)+.45)/1.45),rim=pow(1.-max(0.,dot(n,-rd)),2.6);
  float ao=1.;for(int i=1;i<5;i++){float h=.045*float(i);ao-=(h-map(p+n*h))*(1.5/float(i));}ao=clamp(ao,.18,1.);
  float th=0.;for(int i=1;i<4;i++){th+=max(0.,.09*float(i)+map(p+l2*.09*float(i)));}float sss=exp(-max(0.,.55-th)*3.2);
  float sh=1.,st=.04;for(int i=0;i<14;i++){float q=map(p+l1*st);sh=min(sh,4.5*q/st);st+=clamp(q,.03,.14);if(sh<.02)break;}sh=mix(.42,1.,clamp(sh,0.,1.));
  vec3 skin=mix(SK,SK*vec3(1.04,.74,.68),n3(p*5.)*.55+.12); 
  float bl=smoothstep(.62,.9,n3(p*vec3(9.,5.,9.)+3.))*mix(.30,.1,G); skin=mix(skin,vec3(.62,.24,.27),bl*.5);
  skin=mix(skin,vec3(.93,.80,.79),cord*.75);
  float eye=E>.5?smoothstep(.075,.05,length(vec3(rr(p).xy,abs(p.z))-vec3(-.42,.27,.17))):0.; skin=mix(skin,vec3(.10,.08,.12),eye*.85); vec3 c=skin*(L1*1.08*w1*w1*sh+vec3(.30,.15,.14))*ao;
  c+=skin*L2*max(0.,dot(n,l2))*.55*ao; c+=vec3(1.,.36,.24)*sss*.17*(1.-cord*.6); c+=L2*rim*.62*ao;
  vec3 hc=E>.5?vec3(-.06,-.06,.12):vec3(.05,.0,.13); float hg=exp(-dot(p-hc,p-hc)*(E>.5?34.:17.))*H*(1.-cord); c+=vec3(1.,.16,.10)*hg*.85; float sp=pow(max(0.,dot(reflect(rd,n),l1)),24.);c+=L1*sp*.16*sh;
  c=c/(c*.32+.80);c=pow(clamp(c,0.,1.),vec3(.88)); gl_FragColor=vec4(c,1.);
}
