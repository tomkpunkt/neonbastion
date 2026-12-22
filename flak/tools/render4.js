/* ---------- WebGL-Renderer (Nacht) ----------
   Alle Grafiken liegen mit gleicher Auflösung und gleicher Strichstärke im Atlas; dazu gibt es Normal Maps
   (aus den Formen errechnet) für Sprites und Gelände.
   Ablauf je Bild:
   1. Szene als instanzierte Quads in drei Ausgaben: Farbe (unbeleuchtet), Selbstleuchten, Normalen.
   2. Lichtpuffer in halber Auflösung: jede Lichtquelle addiert Farbe und ihre Einfallsrichtung.
   3. Zusammensetzen: Farbe x (Mondlicht + Lichtpuffer, je nach Normale) + Selbstleuchten + Bloom, dann Tönung, Vignette, Korn.
   Quad-Arten (mode): 0 Sprite, 1 Feuer (leuchtet selbst), 2 Strich, 3 Ring, 4 Leuchtpunkt, 5 Rechteck (Anzeige),
   6 Scheinwerferkegel, 7 weiße Silhouette (Treffer), 8 Bodenkarte, 9 Schatten/Brandfleck, 10 Relief (nur Normalen, z. B. Krater), 11 Schildkuppel (Wabennetz). */
const ATLAS=/*@ATLAS@*/,AS=ATLAS.s,PARTS=ATLAS.p,ASZ=2048,MAP=1344,CAMP=/*@LIGHTS@*/;
const gl=cv.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'high-performance'});
let GLOK=!!gl,texReady=0;
const VS_Q=`#version 300 es
layout(location=0) in vec2 aQ;layout(location=1) in vec4 iPS;layout(location=2) in vec4 iUV;layout(location=3) in vec4 iCol;layout(location=4) in vec2 iRM;
uniform vec4 uView;out vec2 vQ;out vec2 vUV;out vec4 vCol;flat out float vMode;flat out vec4 vI;flat out vec2 vRot;
void main(){float c=cos(iRM.x),s=sin(iRM.x);vec2 p=aQ*iPS.zw;p=vec2(p.x*c-p.y*s,p.x*s+p.y*c)+iPS.xy;
 gl_Position=vec4(p*uView.xy+uView.zw,0.,1.);vQ=aQ;vUV=mix(iUV.xy,iUV.zw,aQ+.5);vCol=iCol;vMode=iRM.y;vI=iUV;vRot=vec2(c,s);}`;
const FS_Q=`#version 300 es
precision mediump float;in vec2 vQ;in vec2 vUV;in vec4 vCol;flat in float vMode;flat in vec4 vI;flat in vec2 vRot;uniform sampler2D uT,uGnd,uTN,uGN,uDet;
layout(location=0) out vec4 o;layout(location=1) out vec4 e;layout(location=2) out vec4 n;
void main(){float m=vMode;o=vec4(0.);e=vec4(0.);n=vec4(0.);
 if(m<.5){vec4 t=texture(uT,vUV,-.5);float a=t.a*vCol.a;o=vec4(t.rgb*vCol.rgb*a,a);e=vec4(0.,0.,0.,a);
  vec3 q=texture(uTN,vUV).xyz*2.-1.;q.xy=vec2(q.x*vRot.x-q.y*vRot.y,q.x*vRot.y+q.y*vRot.x);n=vec4((q*.5+.5)*a,a);}
 else if(m<1.5){vec4 t=texture(uT,vUV);float a=t.a*vCol.a;o=vec4(0.,0.,0.,a*.5);e=vec4(t.rgb*vCol.rgb*a,a*.5);}
 else if(m<2.5){float k=(1.-smoothstep(.12,.5,abs(vQ.y)))*(1.-smoothstep(.42,.5,abs(vQ.x)))*vCol.a;e=vec4(vCol.rgb*k,0.);}
 else if(m<3.5){float d=length(vQ)*2.,w=vI.x;float k=smoothstep(1.-2.*w,1.-w,d)*(1.-smoothstep(1.-w,1.,d))*vCol.a;e=vec4(vCol.rgb*k,0.);}
 else if(m<4.5){float d=clamp(1.-length(vQ)*2.,0.,1.);float k=d*d*vCol.a;e=vec4(vCol.rgb*k,0.);}
 else if(m<5.5){o=vec4(0.,0.,0.,vCol.a);e=vec4(vCol.rgb*vCol.a,vCol.a);}
 else if(m<6.5){float t=vQ.x+.5,w=mix(vI.x,1.,t);float k=(1.-smoothstep(.3*w,.5*w,abs(vQ.y)))*(1.-smoothstep(.6,1.,t))*smoothstep(0.,.04,t)*mix(1.,.4,t)*vCol.a;e=vec4(vCol.rgb*k,0.);}
 else if(m<7.5){float a=texture(uT,vUV).a*vCol.a;e=vec4(vCol.rgb*a,0.);}
 else if(m<8.5){vec3 d=texture(uDet,vUV*43.).rgb,d2=texture(uDet,vUV*137.+.37).rgb;o=vec4(texture(uGnd,vUV).rgb*(.83+.2*d.b+.14*d2.b)*vCol.rgb,1.);e=vec4(0.,0.,0.,1.);
  vec3 q=texture(uGN,vUV).xyz*2.-1.;q.xy=q.xy*.8+(d.rg-.5)*.2+(d2.rg-.5)*.22;n=vec4(normalize(q)*.5+.5,1.);}
 else if(m<9.5){float a=texture(uT,vUV).a*vCol.a;o=vec4(vCol.rgb*a,a);}
 else if(m<10.5){float a=texture(uT,vUV).a*vCol.a;vec3 q=texture(uTN,vUV).xyz*2.-1.;q.xy=vec2(q.x*vRot.x-q.y*vRot.y,q.x*vRot.y+q.y*vRot.x);n=vec4((q*.5+.5)*a,a);}
 else{vec2 p=vQ*2.;float r=length(p);if(r<1.){ // Schildkuppel von oben: Wabennetz, zum Rand hin gestaucht, Kanten leuchten, Waben flackern einzeln
  float z=sqrt(1.-r*r);vec2 g=p/(.55+z)*2.4;const vec2 s=vec2(1.,1.7320508);
  vec4 hc=floor(vec4(g,g-vec2(.5,1.))/s.xyxy)+.5;vec4 h=vec4(g-hc.xy*s,g-(hc.zw+.5)*s);
  bool A=dot(h.xy,h.xy)<dot(h.zw,h.zw);vec2 q=abs(A?h.xy:h.zw);vec2 id=A?hc.xy:hc.zw+.5;
  float d=max(dot(q,s*.5),q.x),ln=smoothstep(.33,.5,d),c2=smoothstep(.44,.5,d);
  float fl=.6+.4*sin(vI.x*2.+id.x*3.7+id.y*5.3),rim=smoothstep(.72,1.,r)*(1.-smoothstep(.97,1.,r));
  float k=(ln*.35*fl+c2*.9+rim*.5+.05)*(.45+.55*r)*vCol.a*(1.+vI.y*2.);
  e=vec4(mix(vCol.rgb,vec3(1.),c2*.6)*k,0.);}}
}`;
// Lichtquelle: weicher Kreis. Ausgabe 0 = Farbe (halbiert, damit Platz nach oben bleibt), Ausgabe 1 = Einfallsrichtung (+x,-x,+y,-y)
const FS_L=`#version 300 es
precision mediump float;in vec2 vQ;in vec4 vCol;flat in vec4 vI;layout(location=0) out vec4 l;layout(location=1) out vec4 d;
void main(){float r=length(vQ)*2.;float f=clamp(1.-r*r,0.,1.);f*=f;float k=f*vCol.a*.5;l=vec4(vCol.rgb*k,0.);
 vec2 dir=vI.z>.5?vI.xy:-normalize(vQ+1e-5)*min(1.,r*2.4);float w=k*dot(vCol.rgb,vec3(.3333));
 d=vec4(max(dir.x,0.),max(-dir.x,0.),max(dir.y,0.),max(-dir.y,0.))*w;}`;
const VS_P=`#version 300 es
void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(p*2.-1.,0.,1.);}`;
const FS_DOWN=`#version 300 es
precision mediump float;uniform sampler2D uS;uniform vec2 uPx;uniform float uKnee;out vec4 o;
void main(){vec2 uv=gl_FragCoord.xy*uPx;vec2 d=uPx*.5;o=(texture(uS,uv+vec2(-d.x,-d.y))+texture(uS,uv+vec2(d.x,-d.y))+texture(uS,uv+vec2(-d.x,d.y))+texture(uS,uv+vec2(d.x,d.y)))*.25;
 if(uKnee>0.){float m=max(o.r,max(o.g,o.b));o.rgb*=smoothstep(.12,.75,m);}}`;
const FS_BLUR=`#version 300 es
precision mediump float;uniform sampler2D uS;uniform vec2 uPx;uniform vec2 uDir;out vec4 o;
void main(){vec2 uv=gl_FragCoord.xy*uPx;vec2 d=uDir*uPx;
 o=texture(uS,uv)*.227+(texture(uS,uv+d*1.385)+texture(uS,uv-d*1.385))*.316+(texture(uS,uv+d*3.231)+texture(uS,uv-d*3.231))*.0703;}`;
const FS_COMP=`#version 300 es
precision mediump float;uniform sampler2D uS,uE,uN,uL,uD,uB1,uB2;uniform vec2 uPx,uSh;uniform float uDim,uTime;uniform vec3 uAmb;out vec4 o;
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec2 uv=gl_FragCoord.xy*uPx;vec2 su=uv+uSh;
 vec3 alb=texture(uS,su).rgb;vec3 n=normalize(texture(uN,su).xyz*2.-1.);
 vec3 L=texture(uL,su).rgb*2.;vec4 D=texture(uD,su);vec2 dv=vec2(D.r-D.g,D.b-D.a)*2./(dot(L,vec3(.3333))+.03);
 float moon=max(0.,dot(n,normalize(vec3(-.6,-.45,.66))))/.66;
 float sh=clamp(n.z+dot(n.xy,dv)*1.5,0.,1.8);
 vec3 c=alb*(uAmb*(.3+.7*moon)+L*sh)*uDim+texture(uE,su).rgb+texture(uB1,su).rgb*.55+texture(uB2,su).rgb*.5;
 float l=dot(c,vec3(.299,.587,.114));c=mix(c,vec3(l),.12);c=c/(1.+c*.18);
 vec2 q=uv-.5;c*=1.-dot(q,q)*.8;
 c+=(hash(gl_FragCoord.xy+fract(uTime)*91.7)-.5)*.035;
 o=vec4(c,1.);}`;
function mkProg(vs,fs){const p=gl.createProgram();for(const [t,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));gl.attachShader(p,s)}
 gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const u={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const nm=gl.getActiveUniform(p,i).name;u[nm]=gl.getUniformLocation(p,nm)}return{p,u}}
const NF=14,MAXI=12000,ib=new Float32Array(MAXI*NF);let ni=0;
const MAXL=320,lb=new Float32Array(MAXL*NF);let nl=0;
let pQ,pL,pDown,pBlur,pComp,vao,ibuf,atlasTex,gndTex,atlasN,gndN,detTex,fb={};
function mkTex(w,h){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
 for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t}
function mkTarget(w,h,n){const f=gl.createFramebuffer(),ts=[];gl.bindFramebuffer(gl.FRAMEBUFFER,f);
 for(let i=0;i<(n||1);i++){ts.push(mkTex(w,h));gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,ts[i],0)}
 if(n>1)gl.drawBuffers(ts.map((_,i)=>gl.COLOR_ATTACHMENT0+i));
 return{t:ts[0],ts,f,w,h}}
function loadTex(src,tile){const t=gl.createTexture(),img=new Image();
 img.onload=()=>{gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  const wr=tile?gl.REPEAT:gl.CLAMP_TO_EDGE;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,wr);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,wr);texReady++};
 img.src=src;return t}
function glInit(){
 try{
  pQ=mkProg(VS_Q,FS_Q);pL=mkProg(VS_Q,FS_L);pDown=mkProg(VS_P,FS_DOWN);pBlur=mkProg(VS_P,FS_BLUR);pComp=mkProg(VS_P,FS_COMP);
  vao=gl.createVertexArray();gl.bindVertexArray(vao);
  const q=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,q);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-.5,-.5,.5,-.5,-.5,.5,.5,.5]),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  ibuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,ibuf);gl.bufferData(gl.ARRAY_BUFFER,ib.byteLength,gl.DYNAMIC_DRAW);
  [[1,4,0],[2,4,16],[3,4,32],[4,2,48]].forEach(([loc,n,off])=>{gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,n,gl.FLOAT,false,NF*4,off);gl.vertexAttribDivisor(loc,1)});
  gl.bindVertexArray(null);
  texReady=0;atlasTex=loadTex('atlas.png');gndTex=loadTex('ground.jpg');atlasN=loadTex('atlas_n.jpg');gndN=loadTex('ground_n.jpg');detTex=loadTex('detail.png',1);
  cv.addEventListener('webglcontextlost',e=>{e.preventDefault();GLOK=false});
  cv.addEventListener('webglcontextrestored',()=>{GLOK=true;glInit();glResize()});
 }catch(e){GLOK=false;console.error(e)}
}
function glResize(){
 if(!GLOK)return;for(const k in fb){for(const t of fb[k].ts)gl.deleteTexture(t);gl.deleteFramebuffer(fb[k].f)}
 const w=cv.width,h=cv.height,d=n=>[Math.max(2,w>>n),Math.max(2,h>>n)];
 fb={s:mkTarget(w,h,3),l:mkTarget(...d(1),2),h:mkTarget(...d(1)),q:mkTarget(...d(2)),qa:mkTarget(...d(2)),e:mkTarget(...d(3)),ea:mkTarget(...d(3))};
}
// ---- Quads sammeln (Reihenfolge = Zeichenreihenfolge)
const COLC={},FXC={};
function rgb(c){let v=COLC[c];if(!v){const n=parseInt(c.slice(1),16);v=COLC[c]=[(n>>16&255)/255,(n>>8&255)/255,(n&255)/255]}return v}
// Effektfarben aus der Spiellogik sind kräftig; hier werden sie entsättigt und warm getönt
function fx(c){let v=FXC[c];if(!v){const k=rgb(c),l=k[0]*.3+k[1]*.59+k[2]*.11;v=FXC[c]=[(k[0]*.5+l*.5)*1.05,(k[1]*.5+l*.5),(k[2]*.5+l*.5)*.86]}return v}
function put(x,y,w,h,rot,mode,u0,v0,u1,v1,c,a){if(ni>=MAXI)return;const i=ni++*NF,k=typeof c==='string'?rgb(c):c;
 ib[i]=x;ib[i+1]=y;ib[i+2]=w;ib[i+3]=h;ib[i+4]=u0;ib[i+5]=v0;ib[i+6]=u1;ib[i+7]=v1;ib[i+8]=k[0];ib[i+9]=k[1];ib[i+10]=k[2];ib[i+11]=a;ib[i+12]=rot;ib[i+13]=mode}
function sprWH(n,x,y,w,h,rot,c,a,mode){const r=AS[n];put(x,y,w,h,rot,mode||0,r[0]/ASZ,r[1]/ASZ,(r[0]+r[2])/ASZ,(r[1]+r[3])/ASZ,c,a)}
const spr=(n,x,y,s,rot,c,a,mode)=>sprWH(n,x,y,s,s,rot,c,a,mode);
function line(x0,y0,x1,y1,w,c,a){const dx=x1-x0,dy=y1-y0;put((x0+x1)/2,(y0+y1)/2,Math.hypot(dx,dy)+w*2,w*3.2,Math.atan2(dy,dx),2,0,0,0,0,c,a)}
function ring(x,y,r,w,c,a){const R=r+w;put(x,y,R*2,R*2,0,3,Math.min(.5,w/R),0,0,0,c,a)}
const dot=(x,y,r,c,a)=>put(x,y,r*2,r*2,0,4,0,0,0,0,c,a);
const rect=(x,y,w,h,c,a)=>put(x,y,w,h,0,5,0,0,0,0,c,a);
function arc(x,y,r,a0,a1,w,c,a){const n=Math.max(2,Math.ceil(Math.abs(a1-a0)/.26));let px=x+Math.cos(a0)*r,py=y+Math.sin(a0)*r;for(let i=1;i<=n;i++){const t=a0+(a1-a0)*i/n,qx=x+Math.cos(t)*r,qy=y+Math.sin(t)*r;line(px,py,qx,qy,w,c,a);px=qx;py=qy}}
const BLK=[0,0,0];
// Flugobjekt mit Schlagschatten auf dem Gelände (h = Flughöhe)
function plane(n,x,y,s,rot,c,a,h){spr(n,x+h*.6,y+h,s*.94,rot,BLK,.3*a,9);spr(n,x,y,s,rot,c,a)}
// ---- Bild ausgeben
function post(prog,target,setup){gl.bindFramebuffer(gl.FRAMEBUFFER,target?target.f:null);gl.viewport(0,0,target?target.w:cv.width,target?target.h:cv.height);gl.useProgram(prog.p);setup(prog.u,target?target.w:cv.width,target?target.h:cv.height);gl.drawArrays(gl.TRIANGLES,0,3)}
function tex(unit,t,loc){gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(loc,unit)}
// Lichtquelle anmelden: Ort, Radius, Farbe, Stärke; optional feste Einfallsrichtung (Scheinwerfer)
function lite(x,y,r,c,a,dx,dy){if(nl>=MAXL||a<=0)return;const i=nl++*NF,k=typeof c==='string'?rgb(c):c;
 lb[i]=x;lb[i+1]=y;lb[i+2]=lb[i+3]=r*2;lb[i+4]=dx||0;lb[i+5]=dy||0;lb[i+6]=dx===undefined?0:1;lb[i+7]=0;lb[i+8]=k[0];lb[i+9]=k[1];lb[i+10]=k[2];lb[i+11]=a;lb[i+12]=0;lb[i+13]=0}
const AMB=[.56,.72,1.02];
function flush(sx,sy,dim){
 gl.bindFramebuffer(gl.FRAMEBUFFER,fb.s.f);gl.viewport(0,0,fb.s.w,fb.s.h);
 gl.clearBufferfv(gl.COLOR,0,[.1,.11,.1,1]);gl.clearBufferfv(gl.COLOR,1,[0,0,0,1]);gl.clearBufferfv(gl.COLOR,2,[.5,.5,1,1]);
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
 gl.useProgram(pQ.p);gl.bindVertexArray(vao);gl.uniform4f(pQ.u.uView,2*SC/W,-2*SC/H,0,0);
 tex(0,atlasTex,pQ.u.uT);tex(1,gndTex,pQ.u.uGnd);tex(2,atlasN,pQ.u.uTN);tex(3,gndN,pQ.u.uGN);tex(4,detTex,pQ.u.uDet);
 gl.bindBuffer(gl.ARRAY_BUFFER,ibuf);gl.bufferSubData(gl.ARRAY_BUFFER,0,ib,0,ni*NF);
 gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,ni);
 // Lichtpuffer
 gl.bindFramebuffer(gl.FRAMEBUFFER,fb.l.f);gl.viewport(0,0,fb.l.w,fb.l.h);gl.clearBufferfv(gl.COLOR,0,[0,0,0,0]);gl.clearBufferfv(gl.COLOR,1,[0,0,0,0]);
 gl.blendFunc(gl.ONE,gl.ONE);gl.useProgram(pL.p);gl.uniform4f(pL.u.uView,2*SC/W,-2*SC/H,0,0);
 gl.bufferSubData(gl.ARRAY_BUFFER,0,lb,0,nl*NF);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,nl);
 gl.bindVertexArray(null);gl.disable(gl.BLEND);
 const down=(src,dst,knee)=>post(pDown,dst,(u,w,h)=>{gl.uniform2f(u.uPx,1/w,1/h);gl.uniform1f(u.uKnee,knee||0);tex(0,src,u.uS)});
 const blur=(a,b)=>{post(pBlur,b,(u,w,h)=>{gl.uniform2f(u.uPx,1/w,1/h);gl.uniform2f(u.uDir,1,0);tex(0,a.t,u.uS)});post(pBlur,a,(u,w,h)=>{gl.uniform2f(u.uPx,1/w,1/h);gl.uniform2f(u.uDir,0,1);tex(0,b.t,u.uS)})};
 down(fb.s.ts[1],fb.h,1);down(fb.h.t,fb.q);blur(fb.q,fb.qa);down(fb.q.t,fb.e);blur(fb.e,fb.ea);
 post(pComp,null,(u,w,h)=>{gl.uniform2f(u.uPx,1/w,1/h);gl.uniform2f(u.uSh,sx*SC*DPR/w,-sy*SC*DPR/h);gl.uniform1f(u.uDim,dim);gl.uniform1f(u.uTime,S.t);gl.uniform3fv(u.uAmb,AMB);
  tex(0,fb.s.t,u.uS);tex(1,fb.s.ts[1],u.uE);tex(2,fb.s.ts[2],u.uN);tex(3,fb.l.ts[0],u.uL);tex(4,fb.l.ts[1],u.uD);tex(5,fb.q.t,u.uB1);tex(6,fb.e.t,u.uB2)});
}
if(GLOK)glInit();
if(!GLOK)$('nogl').style.display='';

/* ---------- Effekte: Rauch, Explosionen, Trümmer, Brandflecken ---------- */
function fadeOld(){if(scorch.length<40)return;if(scorch.length>90)scorch.shift();for(const k of scorch){const f=k.crater?16:3;if(k.l>f){k.l=f;break}}}
let FDT=0,smoke=[],booms=[],debris=[],scorch=[],falls=[];
const SL=[{x:-88,y:0,tx:-300,ty:-200,ph:2.4,e:null},{x:88,y:0,tx:300,ty:200,ph:.6,e:null}];
const SPR={drone:'drone',runner:'runner',weaver:'weaver',tank:'tank',splitter:'splitter',shooter:'heli',mini:'mini',boss:'airship',bossB:'bomber',bossH:'gunship',bossC:'carrier'};
const DROP={heal:'p_heal',bomb:'p_bomb',boost:'p_boost',ice:'p_ice'};
const fog=Array.from({length:13},()=>({x:(R()*2-1)*520,y:(R()*2-1)*420,s:230+R()*220,k:R()*3|0,r:R()*TAU,v:5+R()*7,vr:(R()-.5)*.05}));
const shade=Array.from({length:5},()=>({x:R()*2-1,y:R()*2-1,s:420+R()*380,k:R()*3|0,r:R()*TAU,v:5+R()*7}));
const sstep=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
// Rauchwolke: blendet weich ein und wieder aus
function puff(x,y,s,l,dark,vx,vy){if(smoke.length<260)smoke.push({x,y,vx:(vx||0)+(R()-.5)*18,vy:(vy||0)+(R()-.5)*18-5,s,l,m:l,r:R()*TAU,vr:(R()-.5)*.8,k:'puff'+(R()*3|0),d:dark})}
// Explosion in Stufen: Blitz, Feuerball mit zweitem Schub, Übergang in Rauch, dazu versetzte Nachexplosionen und ein Brandfleck
function boom(x,y,s,small){
 if(booms.length>70)return;
 booms.push({x,y,t:0,d:.85+s*.0012,s,r:R()*TAU,k:R()*3|0});
 const n=s>250?6:s>120?3:1;
 for(let i=0;i<n;i++){const a=R()*TAU,r=s*(.15+R()*.3);booms.push({x:x+Math.cos(a)*r,y:y+Math.sin(a)*r,t:-(.1+R()*.35),d:.55+R()*.2,s:s*(.3+R()*.3),r:R()*TAU,k:R()*3|0})}
 if(small)return;
 fadeOld();scorch.push({x,y,s:s*.8,r:R()*TAU,l:9,k:R()*3|0});
}
// Trümmer: zufällige Teile eines Flugzeugs (Tragflächen, Bug, Rumpf, Heck), die auseinanderfliegen und zu Boden trudeln
// Teile wegschleudern: entweder 'count' zufällige oder genau die in 'list' genannten
function scatter(n,x,y,rot,sz,col,count,alt,speed,heading,list){
 const P=PARTS[n];if(!P)return;const c=Math.cos(rot),s=Math.sin(rot),idx=list||P.map((_,i)=>i).sort(()=>R()-.5).slice(0,count);
 for(const i of idx){if(debris.length>150)break;const p=P[i],lx=p.ox*sz,ly=p.oy*sz,dx=lx*c-ly*s,dy=lx*s+ly*c,a=Math.atan2(dy,dx)+(R()-.5)*1.1,v=(40+R()*110)*speed,l=.7+R()*.8;
  debris.push({k:p.k,x:x+dx,y:y+dy,vx:Math.cos(a)*v+Math.cos(heading)*30,vy:Math.sin(a)*v+Math.sin(heading)*30,w:p.fw*sz,h:p.fh*sz,rot,vr:(R()-.5)*11,l,m:l,c:col,alt,sm:R()<.5})}
}
// Abschuss: Das Flugzeug explodiert nicht sofort. Es verliert ein Teil, fängt Feuer, trudelt, wird beim Fallen kleiner
// und schlägt schließlich auf dem Boden ein (Explosion, Krater, restliche Trümmer).
// Jedes Flugzeug besteht aus genau seinen Teilen: was beim Abschuss abbricht, fehlt dem stürzenden Rumpf,
// und beim Einschlag fliegt jedes übrige Teil entweder weg oder bleibt als Wrack liegen – nie beides.
function wreck(e){
 const T=e.T,n=SPR[e.k]||'drone',sz=T.r*(T.boss?3.4:3.7),ha=e.ha===undefined?Math.atan2(-e.y,-e.x):e.ha,v=T.v*(S.vM||1)*(T.boss?.7:.95)+18,alt=T.boss?26:10+T.r*.5;
 const sk=!!AS[n+'_sk'],np=(PARTS[n]||[]).length;
 if(falls.length>60){boom(e.x,e.y,T.r*4.4);if(!sk)scatter(n,e.x,e.y,ha+Math.PI/2,sz,T.c,np,alt,1,ha);return} // zu viel los: das Flugzeug zerlegt sich sofort vollständig
 const f={n,x:e.x,y:e.y,vx:Math.cos(ha)*v,vy:Math.sin(ha)*v,rot:ha+Math.PI/2,vr:(R()<.5?-1:1)*(1.2+R()*2.2),turn:(R()-.5)*1.6,sz,t:0,d:T.boss?2.8:1+R()*.7,c:T.c,alt,ph:R()*TAU,boss:!!T.boss,r:T.r};
 if(sk){ // Luftschiff: langsames Absacken mit wenig Drehung; die Hülle brennt von einem Ende her Stück für Stück weg
  for(let i=0;i<2;i++)boom(e.x+(R()-.5)*T.r*1.6,e.y+(R()-.5)*T.r*1.6,T.r*1.2,1);
  f.vr=(R()<.5?-1:1)*(.12+R()*.16);f.turn*=.25;f.d=4;f.vx*=.6;f.vy*=.6;
  const dir=R()<.5?1:-1,ps=PARTS[n];f.burn=ps.map(p=>Math.max(.03,.08+.74*(.5+dir*p.oy)+(R()-.5)*.14));
 }else{ // Flugzeug: oft bricht eine Tragfläche (Teil 0 oder 1) ab, beim Boss auch beide
  boom(e.x,e.y,T.r*(T.boss?3:2.3),1);
  const lost=[0,1].sort(()=>R()-.5).slice(0,T.boss?1+(R()*2|0):R()<.6?1:0);
  f.has=Array.from({length:np},(_,i)=>!lost.includes(i));
  if(lost.length)scatter(n,e.x,e.y,ha+Math.PI/2,sz,T.c,0,alt,1,ha,lost);
 }
 falls.push(f);
}
function impact(f){
 boom(f.x,f.y,f.r*(f.boss?6:3.6));
 const sk=AS[f.n+'_sk']?f.n+'_sk':'',sc=f.burn?.74:.58;let stay=null;
 if(!sk){ // übrige Teile: ein Teil bleibt immer liegen, die anderen fliegen mit halber Wahrscheinlichkeit weg
  const rem=f.has.map((h,i)=>h?i:-1).filter(i=>i>=0),keep=rem.includes(3)?3:rem[0],fly=rem.filter(i=>i!==keep&&R()<.5);
  stay=rem.filter(i=>!fly.includes(i));
  if(fly.length)scatter(f.n,f.x,f.y,f.rot,f.sz*sc,f.c,0,3,f.boss?1.2:.7,Math.atan2(f.vy,f.vx),fly);
 }
 fadeOld();scorch.push({x:f.x,y:f.y,s:f.r*(f.boss?5.5:3),r:R()*TAU,l:30,k:R()*3|0,crater:1,hulk:sk||f.n,hp:stay,hr:f.rot,hs:f.sz*sc,ph:R()*TAU});
 for(let i=0;i<(f.boss?8:3);i++)puff(f.x+(R()-.5)*f.r,f.y+(R()-.5)*f.r,f.r*(.9+R()*.8),1+R()*.6,0,(R()-.5)*50,(R()-.5)*50);
 S.trauma=Math.min(1,S.trauma+(f.boss?.5:.05));snd(f.boss?'big':'blast',f.x);
}
const tcv=$('tx'),tctx=tcv.getContext('2d');
function draw(){
 if(!GLOK||texReady<5||!fb.s)return;
 ni=0;nl=0;const hw=W/2/SC,hh=H/2/SC,dt=FDT,od=S.od>0;
 // Gelände, darauf Brandflecken und Wolkenschatten
 put(0,0,MAP,MAP,0,8,0,0,1,1,od?[1.1,1.04,.88]:[1,1,1],1);
 // Brandflecken und Krater. Ein Krater verschwindet in zwei Stufen: erst verblasst die Schwärzung, dann ebnet sich das Relief ein.
 for(const k of scorch){k.l-=dt;
  if(k.crater){const aB=Math.max(0,Math.min(1,(k.l-8)/8)),aN=Math.max(0,Math.min(1,k.l/8));
   spr('black'+k.k,k.x,k.y,k.s,k.r,BLK,.6*aB,9);spr('crater',k.x,k.y,k.s*.42,k.r,BLK,.55*aB,9);
   spr('crater',k.x,k.y,k.s*.62,k.r,BLK,aN,10);
   if(k.hulk){const ha=Math.max(0,Math.min(1,(k.l-12)/5)),HC=[.3,.28,.25];
    if(k.hp){const c=Math.cos(k.hr),s=Math.sin(k.hr);for(const i of k.hp){const q=PARTS[k.hulk][i];sprWH(q.k,k.x+(q.ox*c-q.oy*s)*k.hs,k.y+(q.ox*s+q.oy*c)*k.hs,q.fw*k.hs,q.fh*k.hs,k.hr,HC,ha)}}
    else spr(k.hulk,k.x,k.y,k.hs,k.hr,HC,ha);
    const b=Math.max(0,Math.min(1,(k.l-19)/3)); // das Wrack brennt die ersten Sekunden
    if(b>0){spr('exp'+(1+((S.t*11+k.ph*5)|0)%5),k.x,k.y,k.hs*.42*(.8+.2*b),k.ph+S.t,'#ffffff',.85*b,1);lite(k.x,k.y,k.hs*1.3,[1,.56,.22],.7*b*(.85+.15*Math.sin(S.t*23+k.ph)));if(R()<dt*3)puff(k.x,k.y,k.hs*.3,1.2,1,0,-16)}}}
  else spr('black'+k.k,k.x,k.y,k.s,k.r,BLK,.5*Math.min(1,k.l/3),9)}
 scorch=scorch.filter(k=>k.l>0);
 // Lager: warmes Fensterlicht, leicht flackernd; Stellung: Lampen an den vier Platten
 CAMP.forEach(([x,y,D],i)=>{const fl=.9+.1*Math.sin(S.t*3+i*2.1);lite(x,y+D*.2,D*.95,[1,.7,.36],.6*fl);dot(x-D*.12,y+D*.18,2.6,[1,.75,.4],.9);dot(x+D*.14,y+D*.2,2.6,[1,.75,.4],.9)});
 for(const [x,y] of [[-124,0],[124,0],[0,-124],[0,124]]){lite(x,y,58,[1,.68,.3],.75);rect(x,y,x?3:16,x?16:3,[1,.72,.32],.95)}
 lite(0,0,150,[1,.8,.55],od?.9:.3);
 for(const c of shade){c.x+=c.v*dt/hw*.5;if(c.x>1.9){c.x=-1.9;c.y=R()*2-1}spr('puff'+c.k,c.x*hw,c.y*hh,c.s,c.r,BLK,.16,9)}
 for(const c of fog){c.x+=c.v*dt;c.r+=c.vr*dt;if(c.x>560){c.x=-560;c.y=(R()*2-1)*420}spr('puff'+c.k,c.x,c.y,c.s,c.r,[.6,.67,.78],.13)}
 for(const r of rings){const f=1-r.l/r.m;ring(r.x,r.y,r.r+(r.R-r.r)*f,2.2,fx(r.c),(1-f)*.35)}
 // Trümmer, die schon fast am Boden sind, und ihr Rauch liegen unter den Fliegern
 for(const d of debris){
  d.l-=dt;d.x+=d.vx*dt;d.y+=d.vy*dt;d.vx*=1-1.6*dt;d.vy*=1-1.6*dt;d.rot+=d.vr*dt;
  const f=1-d.l/d.m,h=d.alt*(1-f*f),a=Math.min(1,d.l*4),k=1-f*.45,col=rgb(d.c),sc=1-f*.25;
  sprWH(d.k,d.x+h*.6,d.y+h,d.w*sc*.94,d.h*sc*.94,d.rot,BLK,.3*a,9);
  sprWH(d.k,d.x,d.y,d.w*sc,d.h*sc,d.rot,[col[0]*k,col[1]*k,col[2]*k],a);
  if(d.sm&&R()<dt*14)puff(d.x,d.y,9+R()*8,.7,1);if(d.sm)lite(d.x,d.y,26,[1,.6,.25],.5*a);
  if(d.l<=0){puff(d.x,d.y,16,.8,0);if(scorch.length<40)scorch.push({x:d.x,y:d.y,s:Math.max(d.w,d.h)*.9,r:R()*TAU,l:5,k:R()*3|0})}
 }
 debris=debris.filter(d=>d.l>0);
 // abstürzende Flugzeuge
 for(const f of falls){
  f.t+=dt;const q=Math.min(1,f.t/f.d),a=Math.atan2(f.vy,f.vx)+f.turn*dt,sp=Math.hypot(f.vx,f.vy)*(1-.35*dt);
  f.vx=Math.cos(a)*sp;f.vy=Math.sin(a)*sp;f.x+=f.vx*dt;f.y+=f.vy*dt;f.rot+=f.vr*dt*(1+q*(f.burn?.5:3));
  const sc=1-(f.burn?.26:.42)*q*q,sk=AS[f.n+'_sk']?f.n+'_sk':'',roll=sk?1:.72+.28*Math.cos(f.t*10+f.ph),h=f.alt*(1-q*q),k=1-q*.4,col=rgb(f.c),w=f.sz*sc*roll,hh2=f.sz*sc;
  const pc=Math.cos(f.rot),psn=Math.sin(f.rot),PP=PARTS[f.n];
  if(f.has){for(let i=0;i<PP.length;i++)if(f.has[i]){const q=PP[i];sprWH(q.k,f.x+h*.6+(q.ox*w*pc-q.oy*hh2*psn)*.94,f.y+h+(q.ox*w*psn+q.oy*hh2*pc)*.94,q.fw*w*.94,q.fh*hh2*.94,f.rot,BLK,.32,9)}}
  else sprWH(f.n,f.x+h*.6,f.y+h,w*.94,hh2*.94,f.rot,BLK,.32,9);
  if(sk){
   sprWH(sk,f.x,f.y,w,hh2,f.rot,[.9,.84,.76],1);sprWH(sk,f.x,f.y,w,hh2,f.rot,[1,.42,.12],.3*(1-q),7); // Gerippe, anfangs glühend
   const cr=Math.cos(f.rot),sr=Math.sin(f.rot),ps=PARTS[f.n];
   for(let i=0;i<3;i++){ // Restfeuer und Rauch am Gerippe, bis zum Einschlag
    const o=(((i*.37+f.ph)%1)-.5)*.6,px=f.x-o*hh2*sr,py=f.y+o*hh2*cr,fs=f.sz*sc*(.2+.06*Math.sin(f.t*9+i*2));
    spr('exp'+(1+((f.t*12+i*3)|0)%5),px,py,fs,i*2.3+f.t,'#ffffff',.75,1);lite(px,py,fs*2,[1,.55,.22],.45);
    if(R()<dt*4)puff(px,py,f.r*sc*(.3+R()*.25),.9+R()*.5,1,-f.vx*.2,-f.vy*.2-14)}
   for(let i=0;i<ps.length;i++){ // Hüllenstücke: erst verkohlen, dann wegbrennen; an der Brandkante Flammen
    const p=ps[i],b=f.burn[i],u=(q-b)/.16;if(u>=1)continue;
    const px=f.x+(p.ox*w*cr-p.oy*hh2*sr),py=f.y+(p.ox*w*sr+p.oy*hh2*cr),ch=u>0?1-u*.75:1,al=u>0?1-u*u:1;
    sprWH(p.k,px,py,p.fw*w,p.fh*hh2,f.rot,[col[0]*k*ch,col[1]*k*ch*ch,col[2]*k*ch*ch],al);
    if(u>-.25){const fl=Math.min(1,(u+.25)*3)*(1-Math.max(0,u)*.6),fs=Math.max(p.fw*w,p.fh*hh2)*(.9+.5*Math.max(0,u));
     spr('exp'+(1+((f.t*13+i*2)|0)%5),px,py,fs,i*1.7+f.t*1.5,'#ffffff',.85*fl,1);lite(px,py,fs*1.6,[1,.58,.24],.5*fl);
     if(R()<dt*5)puff(px,py,f.r*sc*(.35+R()*.3),.8+R()*.5,1,-f.vx*.2,-f.vy*.2-14)}
   }
  }else if(f.has){for(let i=0;i<PP.length;i++)if(f.has[i]){const q=PP[i];sprWH(q.k,f.x+q.ox*w*pc-q.oy*hh2*psn,f.y+q.ox*w*psn+q.oy*hh2*pc,q.fw*w,q.fh*hh2,f.rot,[col[0]*k,col[1]*k,col[2]*k],1)}}
  else sprWH(f.n,f.x,f.y,w,hh2,f.rot,[col[0]*k,col[1]*k,col[2]*k],1);
  if(!sk)spr('exp'+(1+((f.t*16+f.ph*3)|0)%5),f.x,f.y,f.sz*sc*.55,f.ph+f.t*3,'#ffffff',.9,1);
  if(!sk&&R()<dt*(f.boss?40:24))puff(f.x,f.y,f.r*sc*(f.boss?.9:1.3),.9+R()*.5,1,-f.vx*.15,-f.vy*.15);
  if(!sk)lite(f.x,f.y,f.sz*1.7,[1,.58,.24],.8+.3*Math.sin(f.t*31+f.ph));
  if(q>=1)impact(f);
 }
 falls=falls.filter(f=>f.t<f.d);
 for(const p of smoke){p.l-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=1-.8*dt;p.vy*=1-.8*dt;p.r+=p.vr*dt;const f=1-p.l/p.m,a=sstep(0,.22,f)*(1-sstep(.45,1,f));spr(p.k,p.x,p.y,p.s*(.7+f*1.5),p.r,p.d?[.27,.25,.22]:[.8,.78,.72],a*(p.d?.5:.4))}
 smoke=smoke.filter(p=>p.l>0);
 // Gegner: Nase in Flugrichtung, Schatten je nach Flughöhe
 for(const e of en){
  const T=e.T,dx=e.x-(e.px===undefined?e.x:e.px),dy=e.y-(e.py===undefined?e.y:e.py);e.px=e.x;e.py=e.y;
  const toCore=Math.atan2(-e.y,-e.x);
  if(e.ha===undefined)e.ha=toCore;
  if(T.boss||T.shoot)e.ha=toCore+(T.tan&&Math.hypot(e.x,e.y)<T.orbit+4?Math.PI/2:0);
  else if(dx*dx+dy*dy>1e-5){const d=((Math.atan2(dy,dx)-e.ha+Math.PI*3)%TAU)-Math.PI;e.ha+=d*Math.min(1,dt*9)}
  const sz=T.r*(T.boss?3.4:3.7),col=e.frz>0?'#dfeaf0':T.c,rot=e.ha+Math.PI/2,alt=T.boss?26:10+T.r*.5,nm=SPR[e.k]||'drone';
  spr(nm,e.x,e.y,sz*1.07,rot,[.45,.55,.8],.11,7);
  plane(nm,e.x,e.y,sz,rot,col,1,alt);
  if(((S.t*1.1+e.ph)%1)<.14){const bx=e.x-Math.cos(e.ha)*sz*.37,by=e.y-Math.sin(e.ha)*sz*.37;dot(bx,by,5,[1,.14,.08],1);lite(bx,by,15,[1,.2,.12],.5)}
  if(T.shoot||T.rotor)spr('blades',e.x,e.y,sz*.95,S.t*22+e.ph,'#d9d6c8',.7);
  if(e.fl>0)spr(nm,e.x,e.y,sz,rot,'#ffffff',.5,7);
  if(T.el){ // vier Ecken mit fester Schenkellänge, nur ihr Abstand pulsiert
   const h=sz*.5+2+Math.sin(S.t*6)*4,L=Math.min(7,sz*.2),cs=Math.cos(S.t*1.2),sn=Math.sin(S.t*1.2),M=[.85,.64,.25];
   const P=(u,v)=>[e.x+u*cs-v*sn,e.y+u*sn+v*cs];
   for(const [sx,sy] of [[1,1],[1,-1],[-1,1],[-1,-1]]){
    const c=P(sx*h,sy*h),p1=P(sx*(h-L),sy*h),p2=P(sx*h,sy*(h-L));
    line(c[0],c[1],p1[0],p1[1],.9,M,.95);line(c[0],c[1],p2[0],p2[1],.9,M,.95);
   }
  }
  if(e.slowT>0)ring(e.x,e.y,T.r+7,1.3,[.8,.9,.95],.45);
  if(e.vulnT>0)dot(e.x,e.y,6,fx('#3dff9a'),.7);
  if(e.hp<e.max&&T.r>14){const w=T.r*1.8,f=clamp(e.hp/e.max,0,1);rect(e.x,e.y-T.r-13,w+2,4.5,'#14130d',.75);rect(e.x-w/2+w*f/2,e.y-T.r-13,w*f,2.5,'#d9a441',1)}
  const tail=[e.x-Math.cos(e.ha)*T.r*.9,e.y-Math.sin(e.ha)*T.r*.9];
  if(e.hp<e.max*.5&&R()<dt*(T.boss?24:9))puff(tail[0],tail[1],T.r*(T.boss?.9:1.1),1,1);
  if(e.burnT>0){spr('exp'+(1+(S.t*14+e.ph*3|0)%4),tail[0],tail[1],T.r*1.5,e.ph+S.t,'#ffffff',.85,1);if(R()<dt*8)puff(tail[0],tail[1],T.r,.7,1);lite(tail[0],tail[1],T.r*4,[1,.6,.25],.6)}
 }
 for(const b of eb){plane('rocket',b.x,b.y,26,Math.atan2(b.vy,b.vx)+Math.PI/2,'#b9b4a4',1,8);dot(b.x-b.vx*.05,b.y-b.vy*.05,8,[1,.7,.35],.7);lite(b.x,b.y,34,[1,.65,.3],.6);if(R()<dt*20)puff(b.x-b.vx*.06,b.y-b.vy*.06,7,.5,0)}
 for(const d of dr){const c=fx(ITEMS[d.k].c);plane(DROP[d.k],d.x,d.y,32+Math.sin(S.t*8)*3,Math.sin(S.t*3)*.25,[c[0]*1.25,c[1]*1.25,c[2]*1.25],1,6);ring(d.x,d.y,19,1.2,c,.45);lite(d.x,d.y,46,c,.7)}
 // Ausbau der Stellung, je nach Welle: Sandsäcke, Munitionskisten, Radar, Zusatzgeschütze, Kommandoturm
 {const w=S.st==='menu'?0:S.wave,G='#b7ae96';
  for(let i=0;i<12;i++){if(i%3===1&&w<5)continue;const a=i*TAU/12+.26,rr=i%3===1?49:47;spr('sandbag',Math.cos(a)*rr,Math.sin(a)*rr,22,a+Math.PI/2,i%2?'#bdb298':'#aaa089',1)}
  if(w>=5){plane('crate',-58,-52,22,.3,G,1,2);plane('crate2',-70,-40,27,-.5,G,1,2);plane('crate',62,50,22,1.1,G,1,2)}
  if(w>=10){plane('radar',0,-88,44,S.t*.9,'#b3b7a8',1,4);plane('crate2',60,-56,27,.9,G,1,2);plane('crate',-64,56,22,2,G,1,2)}
  if(w>=15)for(const sy of [-1,1]){ // Zusatzgeschütze: richten sich auf den nächsten Flieger (Zierde)
   const gx=sy*40,gy=sy*88;let t=null,bd=1e9;for(const e of en){const d=(e.x-gx)**2+(e.y-gy)**2;if(d<bd){bd=d;t=e}}
   const ga=t?Math.atan2(t.y-gy,t.x-gx):S.t*.2*sy;spr('lamp',gx,gy,30,0,'#8f927f',1);plane('aa',gx,gy,38,ga+Math.PI/2,'#c4bfae',1,3);
   if(t&&bd<300*300&&((S.t*3+sy)%1)<.12){const c=Math.cos(ga),s2=Math.sin(ga);line(gx+c*18,gy+s2*18,gx+c*70,gy+s2*70,1.6,[1,.8,.45],.9);lite(gx+c*14,gy+s2*14,60,[1,.74,.4],.7)}}
  if(w>=20){plane('tower',-84,-84,58,0,'#a9a592',1,6);lite(-84,-78,50,[1,.7,.36],.6);dot(-84,-76,3,[1,.75,.4],.9)}
 }
 // Begleitjäger
 const no=u('orb');for(let k=0;k<(EV.orb?2:1);k++)for(let i=0;i<no;i++){const dir=k?-1:1,a=dir*core.orb+i*TAU/no,or=orbRad(k);plane('wing',Math.cos(a)*or,Math.sin(a)*or,EV.orb?36:31,a+(dir>0?Math.PI:0),EV.orb?'#cdb277':'#93a6b5',1,9)}
 // Geschütz
 if(S.st!=='menu'){
  const cc=core.hit>0?'#c9705f':od?'#d9b45c':'#b9b4a4',ca=Math.cos(core.ang),sa=Math.sin(core.ang);
  spr('base',0,0,66,0,cc,1);
  // Rückstoß: das Rohr fährt beim Schuss kurz zurück
  const rec=Math.max(0,core.mz||0)/.07*3;
  plane('barrel',ca*(6-rec),sa*(6-rec),60,core.ang+Math.PI/2,'#cfcabb',1,3);
  core.mz=(core.mz||0)-dt;if(core.mz>0){spr('muzzle',ca*47,sa*47,46,core.ang+Math.PI/2,'#ffffff',1,1);dot(ca*43,sa*43,34,[1,.75,.4],.5);lite(ca*34,sa*34,190,[1,.74,.4],1.5*Math.min(1,core.mz/.05))}
  if(S.boost>0)arc(0,0,52,-Math.PI/2,-Math.PI/2+TAU*S.boost/8,1.4,[.9,.7,.3],.9);
  // Schild: Wabenkuppel über dem Geschütz; beim Brechen blitzt sie kurz auf und dehnt sich aus
  if(u('shield')){const up=core.sh<=0;if(!up&&core.shUp)core.shF=.4;core.shUp=up;core.shF=(core.shF||0)-dt;
   if(up){put(0,0,150,150,0,11,S.t,0,0,0,[.25,.68,1],.72+.08*Math.sin(S.t*3));lite(0,0,95,[.3,.7,1],.3)}
   else if(core.shF>0){const f=core.shF/.4;put(0,0,150*(1.3-.3*f),150*(1.3-.3*f),0,11,S.t*4,1.5*f,0,0,[.4,.8,1],f);lite(0,0,140,[.4,.8,1],f)}}
  if(od&&pa.length<PMAX)burst(0,0,R()<.5?'#fff23d':'#ff7a1a',2,300);
 }
 {const warn=(x,y,boss)=>{const d=Math.hypot(x,y)||1,c=x/d,s=y/d,k=Math.min((hw-16)/Math.abs(c||1e-6),(hh-30)/Math.abs(s||1e-6)),px=c*k,py=s*k,a=.55+.45*Math.sin(S.t*9),col=boss?[1,.3,.2]:[1,.72,.25];
   for(let i=0;i<2;i++){const q=-i*7,tx=px+c*q,ty=py+s*q;line(tx,ty,tx-c*7-s*7,ty-s*7+c*7,2.4,col,a);line(tx,ty,tx-c*7+s*7,ty-s*7-c*7,2.4,col,a)}};
  if(S.st==='play'){for(const e of en)if((e.T.boss||e.T.el)&&(Math.abs(e.x)>hw||Math.abs(e.y)>hh))warn(e.x,e.y,e.T.boss);
   for(const q of S.queue){if(q.t-S.wt>2.5)break;if(q.el||ET[q.k].boss)warn(Math.cos(q.a),Math.sin(q.a),ET[q.k].boss)}}}
 // Zwei Suchscheinwerfer: verfolgen Elite-Flugzeuge und Bosse, sonst den nächsten Gegner; ohne Ziel schwenken sie
 SL.forEach((s,i)=>{
  const o=SL[1-i];
  if(S.st==='play'&&en.length){
   if(!s.e||s.e.hp<=0||!en.includes(s.e)){let best=null,bv=1e9;for(const e of en){if(e===o.e&&!e.T.boss)continue;const v=Math.hypot(e.x,e.y)-(e.T.boss?900:e.T.el?600:0)+Math.hypot(e.x-s.x,e.y-s.y)*.3;if(v<bv){bv=v;best=e}}s.e=best}
  }else s.e=null;
  let gx,gy;
  if(s.e){gx=s.e.x;gy=s.e.y}else{const a=s.ph+S.t*.16*(i?-1:1),rr=230+70*Math.sin(S.t*.07+i*2);gx=s.x+Math.cos(a)*rr;gy=s.y+Math.sin(a)*rr*.8}
  // träge Bewegung: gefederte Beschleunigung zum Ziel, gedämpft, mit begrenzter Schwenkgeschwindigkeit
  s.vx=(s.vx||0)+((gx-s.tx)*2.6-(s.vx||0)*3.2)*dt;s.vy=(s.vy||0)+((gy-s.ty)*2.6-(s.vy||0)*3.2)*dt;
  const sv=Math.hypot(s.vx,s.vy),vm=s.e?190:100;if(sv>vm){s.vx*=vm/sv;s.vy*=vm/sv}
  s.tx+=s.vx*dt;s.ty+=s.vy*dt;
  const bx=s.tx-s.x,by=s.ty-s.y,len=Math.hypot(bx,by)||1,ang=Math.atan2(by,bx),spot=s.e?Math.max(70,s.e.T.r*5):78;
  s.sr=spot*.95;
  put(s.x+bx*.68,s.y+by*.68,len*1.36,spot*1.9,ang,6,5/spot,0,0,0,[.72,.84,1],(s.e?.2:.3)*Math.min(1,len/150));
  lite(s.tx,s.ty,spot*1.25,[.78,.88,1],(s.e?.6:1.1)*Math.min(1,len/150),-bx/len,-by/len);
  spr('lamp',s.x,s.y,30,ang,'#aeb3a6',1);dot(s.x+bx/len*6,s.y+by/len*6,7,[.85,.93,1],1);lite(s.x,s.y,40,[.8,.88,1],.35);
 });
 // Leuchtspur, Funken, Blitze
 for(const p of pa){if(p.sh)continue;line(p.x,p.y,p.x-p.vx*.03-.01,p.y-p.vy*.03,(p.z||2)*.65,fx(p.c),Math.min(1,p.l*2.5)*.7)}
 let pl=0;for(const p of pr){line(p.x-p.vx*.032,p.y-p.vy*.032,p.x,p.y,2,fx(p.c),1);dot(p.x,p.y,4.5,[1,.95,.8],.55);if(pl++<70)lite(p.x,p.y,30,[1,.8,.5],.35)}
 for(const b of bolts)for(let i=1;i<b.pts.length;i++){const A=b.pts[i-1],B=b.pts[i];line(A[0],A[1],B[0],B[1],6,[.1,.55,1],.4);line(A[0],A[1],B[0],B[1],1.7,[.6,.97,1],1);if(i%2)lite(B[0],B[1],80,[.35,.85,1],.9)}
 // Explosionen
 for(const b of booms){
  b.t+=dt;if(b.t<0)continue;const f=Math.min(1,b.t/b.d);
  // Größe: schnelles Aufblähen, bei etwa 40 % ein zweiter Schub, dann ruhiges Auslaufen
  const grow=1-Math.pow(1-f,3),kick=.3*Math.exp(-Math.pow((f-.4)/.1,2)),sz=b.s*(.3+.72*grow+kick);
  // Rauch blendet ein, während das Feuer ausgeht
  const sa=sstep(.18,.5,f)*(1-sstep(.72,1,f));
  if(sa>0){spr('puff'+b.k,b.x,b.y,sz*1.15,b.r+f*.5,[.24,.22,.2],sa*.6);spr('puff'+(b.k+1)%3,b.x+sz*.08,b.y-sz*.06,sz*.95,-b.r-f*.7,[.36,.33,.29],sa*.45)}
  // Feuer: zwei benachbarte Bilder weich überblenden statt hart umschalten
  const fa=1-sstep(.4,.78,f);
  if(fa>0){const ff=Math.min(.999,f/.8)*8,i0=ff|0,fr=ff-i0;spr('exp'+i0,b.x,b.y,sz,b.r,'#ffffff',fa*(1-fr),1);spr('exp'+(i0+1),b.x,b.y,sz*1.03,b.r,'#ffffff',fa*fr,1);dot(b.x,b.y,sz*.75,[1,.6,.25],fa*.35);lite(b.x,b.y,sz*2.3,[1,.62,.28],fa*1.5)}
  if(f<.14){const k=1-f/.14;spr('flash0',b.x,b.y,b.s*(.5+f*3),b.r,'#ffffff',k,1);dot(b.x,b.y,b.s*.9,[1,.9,.7],k*.6);lite(b.x,b.y,b.s*3,[1,.9,.7],k*1.6)}
  if(f>.45&&!b.sm){b.sm=1;puff(b.x+(R()-.5)*sz*.3,b.y+(R()-.5)*sz*.3,sz*.4,1.5,1,0,-8)}
 }
 booms=booms.filter(b=>b.t<b.d);
 const sh=S.trauma*S.trauma*14;
 flush((R()-.5)*sh,(R()-.5)*sh,S.st==='menu'?.6:1);
 // Krit-Zahlen als dünne 2D-Schicht über dem WebGL-Bild
 tctx.setTransform(1,0,0,1,0,0);tctx.clearRect(0,0,tcv.width,tcv.height);
 if(txt.length){tctx.setTransform(DPR*SC,0,0,DPR*SC,tcv.width/2,tcv.height/2);tctx.font="700 14px 'Saira Semi Condensed',sans-serif";tctx.textAlign='center';tctx.lineWidth=3;tctx.strokeStyle='rgba(16,15,10,.85)';tctx.fillStyle='#e9d9a6';
  for(const t of txt){tctx.globalAlpha=Math.min(1,t.l*2);tctx.strokeText(t.s,t.x,t.y);tctx.fillText(t.s,t.x,t.y)}tctx.globalAlpha=1}
}

