// Bộ vẽ WebGL2 gọn: cá có xương, vật vẽ hàng loạt (rong, đàn cá), nền biển, nước, bọt khí. Không dùng thư viện ngoài.
// Camera di chuyển trong thế giới: uCam = (x, y tâm khung, bề cao khung ở mặt phẳng z = 0), uD = khoảng cách từ mắt tới mặt phẳng đó.
const COMMON = `#version 300 es
precision highp float;
uniform float uT,uD,uUi; uniform vec2 uRes; uniform vec3 uCam; // uUi = 1: vật giao diện, không mờ và tối theo độ sâu
const vec3 L=normalize(vec3(-.34,.84,.42)); // nắng rọi từ trên xuống, hơi chếch
vec3 water(vec2 s){ float d=-(uCam.y+(s.y-.5)*uCam.z)-(s.y-.5)*3.2; // màu nước theo độ sâu: xanh ngọc trên rạn, xanh thẫm dần xuống vực
  vec3 c=mix(vec3(.155,.560,.660),vec3(.058,.345,.500),smoothstep(-1.6,1.2,d)); c=mix(c,vec3(.018,.185,.335),smoothstep(.8,5.,d)); c=mix(c,vec3(.008,.098,.215),smoothstep(4.,10.,d));
  c=mix(c,vec3(.0035,.040,.112),smoothstep(9.,18.,d)); return mix(c,vec3(.0012,.010,.036),smoothstep(16.,27.,d)); }
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
vec3 srgb(vec3 c){ c=max(c,0.)*1.18; c=c*(2.36*c+.05)/(c*(2.28*c+.62)+.13); return pow(clamp(c,0.,1.),vec3(1./2.2)); }
`;
const OBJ_VS = COMMON + `
layout(location=0) in vec4 aP; layout(location=1) in vec4 aN; layout(location=2) in vec4 aC; layout(location=3) in vec2 aUv;
layout(location=4) in uvec4 aJ; layout(location=5) in vec4 aW;
layout(location=6) in vec4 m0; layout(location=7) in vec4 m1; layout(location=8) in vec4 m2; layout(location=9) in vec4 m3;
layout(location=10) in vec4 n0; layout(location=11) in vec4 n1; layout(location=12) in vec4 n2; layout(location=13) in vec4 n3;
uniform vec4 uB[120]; uniform bool uSkin; uniform vec4 uM; uniform float uS,uMS; uniform mat4 uModel,uVP;
out vec3 vP,vN; out vec4 vC; out vec2 vUv;
void main(){
  vec3 p=aP.xyz*uS+(m0.xyz*uM.x+m1.xyz*uM.y+m2.xyz*uM.z+m3.xyz*uM.w)*uMS;
  vec3 n=aN.xyz+2.*(n0.xyz*uM.x+n1.xyz*uM.y+n2.xyz*uM.z+n3.xyz*uM.w);
  if(uSkin){ vec4 a=vec4(0),b=a,c=a; for(int i=0;i<4;i++){ int j=int(aJ[i])*3; a+=uB[j]*aW[i]; b+=uB[j+1]*aW[i]; c+=uB[j+2]*aW[i]; }
    vec4 q=vec4(p,1); p=vec3(dot(a,q),dot(b,q),dot(c,q)); n=vec3(dot(a.xyz,n),dot(b.xyz,n),dot(c.xyz,n)); }
  vec4 w=uModel*vec4(p,1); vP=w.xyz; vN=mat3(uModel)*n; vC=aC; vUv=aUv; gl_Position=uVP*w; }`;
// uKind: 0 vật thường, 1 cát, 2 lá mỏng, 3 thân thịt, 4 đá, 5 kính, 6 san hô, 7 gỗ ngâm nước, 8 vật tự sáng (alpha của màu đỉnh là phần sáng)
const OBJ_FS = COMMON + `
in vec3 vP,vN; in vec4 vC; in vec2 vUv; out vec4 o;
uniform sampler2D uTex,uNrm,uCau,uTile,uGrain; uniform bool uUseTex; uniform int uKind; uniform float uPale; uniform vec3 uEye; uniform vec4 uSh[8],uTint; uniform float uAlpha,uGlow,uGrit; uniform int uNL; uniform vec4 uGl[6]; uniform vec3 uGc[6]; // uGl: đèn sinh vật gần đó (chỗ, độ mạnh)
void main(){
  vec3 N=normalize(vN),V=normalize(uEye-vP); if(uKind!=1){ if(!gl_FrontFacing) N=-N; float b=dot(N,V); if(b<.02) N=normalize(N+V*(.02-b)); } // theo mặt thật của tam giác, để mép bụng cá không bị lật lên đón nắng
  vec3 c=pow(vC.rgb,vec3(2.2)); float gloss=vC.a,al=1.,sh=1.,em=0.,yw=vP.y*(1.-uUi); if(uUseTex&&uKind==3){ em=1.-vC.r; c=vec3(1); } // da sinh vật: kênh đỏ của màu đỉnh giữ phần tự sáng
  if(uUseTex){ vec4 t=texture(uTex,vUv); vec3 d=texture(uNrm,vUv).rgb; c*=t.rgb; al=t.a; gloss*=d.b; vec2 n=d.rg*2.-1.; // độ gồ của vảy, da, gân lá
    vec3 p1=dFdx(vP),p2=dFdy(vP); vec2 u1=dFdx(vUv),u2=dFdy(vUv); vec3 a=cross(p2,N),b=cross(N,p1),T=a*u1.x+b*u2.x,B=a*u1.y+b*u2.y; float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); N=normalize(T*k*n.x+B*k*n.y+N*sqrt(max(1.-dot(n,n),.04))); }
  c*=mix(vec3(1),pow(uTint.rgb,vec3(2.2)),uTint.a);
  float far=smoothstep(-2.,-15.,vP.z);
  if(uKind==1){ vec3 r=texture(uTile,vP.xz*.2).rgb,g=texture(uGrain,vP.xz*.62).rgb; float m=noise(vP.xz*.45)*.6+noise(vP.xz*1.7)*.4; N=normalize(N+vec3((r.x-.5)*2.6+(g.x-.5)*1.1,0.,(r.y-.5)*2.6+(g.y-.5)*1.1)*(1.-.6*far));
    c=mix(vec3(.42,.320,.200),vec3(.76,.610,.415),clamp(r.b*1.05+.20*(m-.5),0.,1.))*(.55+.90*g.b)*(.84+.32*m)*vC.r*vC.r; c=mix(c,c*vec3(.55,.62,.78),smoothstep(-20.,34.,vP.x)); gloss=.12;
    for(int i=0;i<8;i++){ vec2 d=(vP.xz-uSh[i].xy)/vec2(1.,.62); sh*=1.-uSh[i].w*exp(-dot(d,d)/(uSh[i].z*uSh[i].z+1e-4)); } }
  if(uKind==4||uKind==6||uKind==7){ vec3 w=pow(abs(N),vec3(5.)); w/=w.x+w.y+w.z; vec3 q=vP*uGrit*(uKind==4?.62:uKind==6?1.45:.72),x=texture(uTile,q.zy).rgb,y=texture(uTile,q.xz).rgb,z=texture(uTile,q.xy).rgb; vec2 a=x.xy*2.-1.,b=y.xy*2.-1.,e=z.xy*2.-1.; N=normalize(N+.85*(vec3(0.,a.y,a.x)*w.x+vec3(b.x,0.,b.y)*w.y+vec3(e.x,e.y,0.)*w.z)); float k=x.b*w.x+y.b*w.y+z.b*w.z; c*=uKind==4?.30+1.35*k:uKind==6?.42+1.16*k:.22+1.55*k; gloss=uKind==6?gloss*.7:.16; }
  if(uKind==8){ em=gloss; gloss=.45; }
  if(uPale>0.){ float g=dot(c,vec3(.3,.5,.2)); c=mix(mix(c,vec3(g),.55*uPale),vec3(.42,.46,.46),.22*uPale); }
  float d=dot(N,L),w=clamp((d+.22)/1.22,0.,1.),up=N.y*.5+.5; vec3 absorb=mix(vec3(1.),exp(min(yw+2.5,0.)*vec3(.078,.036,.024)),1.-uUi);
  vec2 cp=uUi>.5?vP.xy*.35:(vP.xz-vP.y*L.xz/L.y)*.30; float near=uUi>.5?.5:smoothstep(-17.,-3.,yw)*(1.-.75*far), I=texture(uCau,cp).r*3.6, ca=mix(1.,.42+.86*I,near*smoothstep(-.25,.55,N.y));
  vec3 sky=mix(vec3(.50,.64,.68),vec3(.30,.58,.74),smoothstep(-5.,-16.,yw)),bed=mix(vec3(.27,.27,.21),vec3(.05,.12,.17),smoothstep(-4.,-20.,yw)); vec3 li=mix(bed,sky,up*up*(3.-2.*up))*.82+vec3(1.62,1.50,1.24)*w*w*ca; li*=absorb*mix(1.,.15,smoothstep(-15.,-24.,yw)); // xuống vực gần như tối đen, chỉ còn đèn của sinh vật
  for(int i=0;i<uNL;i++){ vec3 q=uGl[i].xyz-vP; float r2=dot(q,q); li+=uGc[i]*uGl[i].w*(.30+.70*max(dot(N,q)*inversesqrt(r2+1e-4),0.))/(1.+2.6*r2+1.4*r2*r2); }
  vec3 H=normalize(L+V),Rf=reflect(-V,N); float nv=max(dot(N,V),0.),e=mix(10.,900.,gloss*gloss*gloss),sp=pow(max(dot(N,H),0.),e)*(e+8.)*.012*gloss,F=.04+.96*pow(1.-nv,5.);
  vec3 env=mix(vec3(.02,.09,.14),vec3(.55,.86,.95),smoothstep(-.35,.85,Rf.y))*absorb; vec3 col=c*li*sh+vec3(1.,.97,.90)*absorb*min(sp,6.)*ca*.55*sh+env*F*(.10+.75*gloss)*(uKind==1?.15:1.);
  if(uKind==3) col+=env*c*gloss*gloss*.55; // da cá và vảy bạc hắt lại màu nước
  if(uKind==6) col+=c*c*absorb*ca*.35*max(-d+.35,0.); // thịt san hô hơi thấu sáng
  if(uKind==2||al<.985){ float t=max(-d,0.)*.75+.25*max(L.y*.5+.5*dot(V,-L),0.); col+=c*vec3(1.35,1.30,.80)*t*absorb*ca*(uKind==2?.95:.70); } // nắng xuyên qua lá và màng vây
  col+=c*uGlow+c*em*(.55+1.05*smoothstep(-6.,-18.,yw)); vec2 s=gl_FragCoord.xy/uRes;
  if(uKind==5){ float e=pow(1.-nv,2.),g=pow(max(dot(N,H),0.),90.),a=clamp(.10+.55*e+g,0.,1.); o=vec4(srgb(mix(vec3(.45,.78,.92),vec3(.95,1.,1.),e)+g),1.)*a; return; }
  float z=min(vP.z-.3,0.); vec3 fog=(1.-exp(z*vec3(.062,.046,.040)-z*z*vec3(.0150,.0118,.0100)))*(1.-uUi); o=vec4(srgb(mix(col,water(s),fog)),1.)*al*uAlpha; }`;
const BG_VS = COMMON + `void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,1.,1.); }`;
// uPass 0: nền nước và mặt nước nhìn từ dưới lên, 1: phủ tia nắng lên trên, 2: tính tia nắng vào ảnh nhỏ, 3: tính vân sáng dưới đáy vào ô lặp
const BG_FS = COMMON + `out vec4 o; uniform int uPass; uniform sampler2D uTex,uCau; uniform float uAr;
const vec4 WV[8]=vec4[8](vec4(1,2,.52,.0),vec4(2,-1,.47,1.7),vec4(-3,1,.21,4.1),vec4(1,-3,.20,2.2),vec4(3,3,.110,.6),vec4(-4,2,.098,5.2),vec4(5,1,.062,3.3),vec4(-2,-5,.060,1.1));
void main(){ vec2 s=gl_FragCoord.xy/uRes;
  if(uPass==3){ vec2 p=s,g=vec2(0.); for(int i=0;i<8;i++){ vec4 k=WV[i]; float a=6.28319*dot(k.xy,p)+uT*(.55+.13*length(k.xy))*(i%2==0?1.:-1.)+k.w; g+=k.xy*k.z*cos(a); }
    p-=g*.030; vec3 J=vec3(0.); for(int i=0;i<8;i++){ vec4 k=WV[i]; float a=6.28319*dot(k.xy,p)+uT*(.55+.13*length(k.xy))*(i%2==0?1.:-1.)+k.w,q=-k.z*sin(a)*.19; J+=vec3(k.x*k.x,k.y*k.y,k.x*k.y)*q; }
    float f=.105/(abs((1.+J.x)*(1.+J.y)-J.z*J.z)+.10); o=vec4(f*1.05,0.,0.,1.); return; } // mặt sóng cong như thấu kính, nắng dồn lại thành vân
  vec2 q=(s-.5)*vec2(uCam.z*uAr,uCam.z); float y=uCam.y+q.y;
  if(uPass==2){ vec2 v=(s-vec2(.34,1.75))*vec2(uAr,1.); float a=atan(v.x,-v.y)*7.+uCam.x*.09,r=smoothstep(.42,.92,noise(vec2(a*1.5+uT*.03,uT*.13)))*.62+smoothstep(.46,.95,noise(vec2(a*4.3-uT*.05,uT*.19+7.)))*.42+smoothstep(.5,1.,noise(vec2(a*11.,uT*.27+3.)))*.18; o=vec4(r*exp(min(y,0.)*.150)*smoothstep(1.55,.55,length(v))/1.25); return; }
  float r=texture(uTex,s).r*1.25; if(uPass==1){ o=vec4(vec3(.62,.90,.92)*r*.12,0.); return; }
  vec3 c=water(s); c*=1.+.10*(noise(vec2(q.x*.25+uCam.x*.2+uT*.02,y*.6))-.5);
  if(q.y>0.){ float t=-uCam.y/q.y,d=uD*t; vec2 p=vec2(uCam.x+q.x*t,uD*(1.-t)); float f=exp(-d*.060),a=texture(uCau,p*vec2(.050,.085)+uT*.004).r,b=texture(uCau,p*vec2(.115,.190)+vec2(.3,-uT*.006)).r,e=texture(uCau,p*vec2(.31,.47)-uT*.010).r; float m=a*.9+b*.6+e*.35; // mặt nước gợn: chỗ hắt trời sáng, chỗ hắt lại lòng biển
    c=mix(c,mix(vec3(.075,.36,.47),vec3(.42,.80,.86),smoothstep(.25,1.15,m)),f*.86); c+=vec3(.85,.98,1.)*f*pow(clamp(m-.62,0.,1.6),2.)*.85; }
  c+=vec3(.55,.84,.88)*r*.105; o=vec4(srgb(c),1.); }`;
// Vẽ hàng loạt: mỗi vật chỉ tốn 8 số (vị trí, cỡ, hướng, chúi, pha, biên độ đung đưa)
const IN_VS = COMMON + `
layout(location=0) in vec4 aP; layout(location=1) in vec4 aN; layout(location=2) in vec4 aC; layout(location=3) in vec4 iA; layout(location=4) in vec4 iB; layout(location=5) in vec2 aUv;
layout(location=6) in vec4 m0; layout(location=7) in vec4 m1; layout(location=10) in vec4 n0; layout(location=11) in vec4 n1;
uniform float uS,uMS,uW; uniform mat4 uVP; out vec3 vP,vN; out vec4 vC; out vec2 vUv;
vec3 turn(vec3 v){ float c=cos(iB.y),s=sin(iB.y); v.xy=vec2(c*v.x-s*v.y,s*v.x+c*v.y); c=cos(iB.x); s=sin(iB.x); return vec3(c*v.x-s*v.z,v.y,s*v.x+c*v.z); }
void main(){ float a=uW*uT+iB.z; vec2 k=vec2(cos(a),sin(a))*iB.w; vec3 p=aP.xyz*uS+(m0.xyz*k.x+m1.xyz*k.y)*uMS, n=aN.xyz+2.*(n0.xyz*k.x+n1.xyz*k.y);
  vP=turn(p)*iA.w+iA.xyz; vN=turn(n); vC=aC; vUv=aUv; gl_Position=uVP*vec4(vP,1); }`;
// Hạt là ô vuông luôn quay về người xem (không dùng gl.POINTS vì máy giới hạn cỡ điểm, bong bóng to sẽ bị cắt nhỏ)
const PT_VS = COMMON + `layout(location=0) in vec4 aA; layout(location=1) in vec4 aB; uniform mat4 uVP; uniform float uPx; out vec4 vB; out vec2 vQ;
void main(){ vQ=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vec4 c=uVP*vec4(aA.xyz,1.); float r=max(aA.w,.5*c.w/uPx); gl_Position=uVP*vec4(aA.xyz+vec3(vQ*r,0.),1.); vB=aB; }`;
const PT_FS = COMMON + `in vec4 vB; in vec2 vQ; out vec4 o;
void main(){ vec2 p=vQ; float r2=dot(p,p); if(r2>1.) discard; float z=sqrt(1.-r2); vec3 n=vec3(p,z); float e=smoothstep(1.,.86,r2);
  if(vB.w<.5){ float rim=pow(1.-z,1.7); float h=smoothstep(.93,.97,dot(n,normalize(vec3(-.5,.6,.65))))+.5*smoothstep(.96,.985,dot(n,normalize(vec3(.5,-.55,.65))));
    float a=clamp(rim*.75+.06,0.,1.); vec3 c=vec3(.82,.97,1.)*a+vec3(1.)*h; o=vec4(c,max(a*.6,h))*e*vB.x; }
  else if(vB.w<1.5){ float d=.55+.45*max(dot(n,normalize(vec3(-.4,.8,.5))),0.); o=vec4(vec3(.60,.60,.40)*d,1.)*e*vB.x*.85; }
  else if(vB.w>5.5){ float a=(1.-r2)*(1.-r2)*vB.x; o=vec4(vec3(1.,.92,.78)*vB.y*a,a); }
  else if(vB.w>4.5){ float a=(1.-sqrt(r2)); a*=a; o=vec4(vec3(vB.y,vB.z,1.)*a*vB.x,0.); }
  else if(vB.w>2.5){ o=vec4(vec3(.72,.92,1.)*(1.-sqrt(r2))*vB.x,0.); }
  else { float s=max(0.,1.-abs(p.x*p.y)*14.)*(1.-sqrt(r2)); o=vec4(vec3(1.,.93,.55)*s,s*.3)*vB.x*1.5; } }`;

/** Gỡ cách xếp byte của tools/pack.py ngay trong bộ nhớ: ghép lại các hàng byte rồi cộng dồn hiệu số. */
export function unmix(meta, bin) {
  const out = new Uint8Array(bin); let tmp = new Uint8Array(1 << 16);
  const fix = (at, w, c, n) => {
    const len = w * c * n; if (tmp.length < len) tmp = new Uint8Array(len * 1.5 | 0); tmp.set(out.subarray(at, at + len)); let p = 0;
    for (let j = 0; j < c; j++) {
      if (w === 1) { let v = 0; for (let i = 0, o = at + j; i < n; i++, o += c) { v = v + tmp[p++] & 255; out[o] = v; } }
      else if (w === 2) { let v = 0; const h = p + n; for (let i = 0, o = at + 2 * j; i < n; i++, o += 2 * c) { v = v + tmp[p + i] + (tmp[h + i] << 8) & 65535; out[o] = v; out[o + 1] = v >> 8; } p += 2 * n; }
      else { let v = 0; for (let i = 0, o = at + 4 * j; i < n; i++, o += 4 * c) { v = v + (tmp[p + i] | tmp[p + n + i] << 8 | tmp[p + 2 * n + i] << 16 | tmp[p + 3 * n + i] << 24) | 0; out[o] = v; out[o + 1] = v >> 8; out[o + 2] = v >> 16; out[o + 3] = v >> 24; } p += 4 * n; }
    }
  };
  for (const m of Object.values(meta.meshes)) { for (const [k, w, c] of [['pos', 2, 4], ['nor', 1, 4], ['col', 1, 4], ['uv', 2, 2], ['joints', 1, 4], ['weights', 1, 4], ...Array.from({ length: m.morphs }, (_, i) => [['m' + i, 2, 4], ['mn' + i, 1, 4]]).flat()]) if (m[k] !== undefined) fix(m[k], w, c, m.n); fix(m.idx, m.i32 ? 4 : 2, 1, m.count); }
  if (meta.anim) fix(meta.anim, 4, meta.stride, Math.max(...Object.values(meta.clips).map((c) => c.at + c.frames)) + 1);
}

const NONE = new Float32Array(4);
export class Renderer {
  constructor(canvas) {
    const gl = this.gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
    if (!gl) throw new Error('webgl2');
    this.canvas = canvas; this.quality = 1; this.meshes = {}; this.lamps = { n: 0, at: new Float32Array(24), col: new Float32Array(18) };
    this.obj = this.program(OBJ_VS, OBJ_FS); this.bg = this.program(BG_VS, BG_FS); this.pt = this.program(PT_VS, PT_FS); this.ins = this.program(IN_VS, OBJ_FS); this.ibuf = gl.createBuffer(); this.tex = {};
    const small = (n, levels, wrap, min) => { const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, levels, gl.RGBA8, n, n); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, min], [gl.TEXTURE_WRAP_S, wrap], [gl.TEXTURE_WRAP_T, wrap]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return { t, f, n }; };
    this.ray = small(480, 1, gl.CLAMP_TO_EDGE, gl.LINEAR); this.cau = small(256, 9, gl.REPEAT, gl.LINEAR_MIPMAP_LINEAR); this.aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    for (const q of [this.obj, this.ins, this.bg]) { gl.useProgram(q.p); for (const [n, k] of [['uTex', 0], ['uNrm', 1], ['uCau', 2], ['uTile', 3], ['uGrain', 4]]) if (q.u[n]) gl.uniform1i(q.u[n], k); }
    this.empty = gl.createVertexArray(); this.pvao = gl.createVertexArray(); this.pbuf = gl.createBuffer();
    gl.bindVertexArray(this.pvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.pbuf);
    for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(i, 1); }
    gl.bindVertexArray(null); gl.enable(gl.DEPTH_TEST);
    gl.vertexAttribI4ui(4, 0, 0, 0, 0); // lưới không có xương vẫn cần giá trị số nguyên ở đây, nếu không WebGL bỏ qua lệnh vẽ
  }
  program(vs, fs) {
    const gl = this.gl, p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a.replace('[0]', '')] = gl.getUniformLocation(p, a); }
    return { p, u };
  }
  load(meta, bin) {
    const gl = this.gl;
    for (const [name, m] of Object.entries(meta.meshes)) {
      const bufs = new Map(), idx = gl.createBuffer(); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, idx); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(bin, m.idx, m.count * (m.i32 ? 4 : 2)), gl.STATIC_DRAW);
      const build = (uvAt) => { // mỗi lưới có hai cách gắn dữ liệu: vẽ từng vật và vẽ hàng loạt, vì hai lượt dùng chung ô số 3 và 4
        const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
        const attr = (loc, at, size, type, norm, bytes, int) => {
          if (at === undefined) return; let b = bufs.get(at); if (b) gl.bindBuffer(gl.ARRAY_BUFFER, b); else { bufs.set(at, b = gl.createBuffer()); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(bin, at, m.n * bytes), gl.STATIC_DRAW); } gl.enableVertexAttribArray(loc);
          int ? gl.vertexAttribIPointer(loc, size, type, 0, 0) : gl.vertexAttribPointer(loc, size, type, norm, 0, 0);
        };
        attr(0, m.pos, 4, gl.SHORT, true, 8); attr(1, m.nor, 4, gl.BYTE, true, 4); attr(2, m.col, 4, gl.UNSIGNED_BYTE, true, 4); attr(uvAt, m.uv, 2, gl.UNSIGNED_SHORT, true, 4);
        attr(4, m.joints, 4, gl.UNSIGNED_BYTE, false, 4, true); attr(5, m.weights, 4, gl.UNSIGNED_BYTE, true, 4);
        for (let k = 0; k < m.morphs; k++) { attr(6 + k, m['m' + k], 4, gl.SHORT, true, 8); attr(10 + k, m['mn' + k], 4, gl.BYTE, true, 4); }
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, idx); gl.bindVertexArray(null); return vao;
      };
      this.meshes[name] = { ...m, vao: build(3), many: m.joints === undefined ? build(5) : null, type: m.i32 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT };
    }
  }
  /** Lưới dựng ngay trên trình duyệt (nền biển). */
  mesh(name, pos, nor, idx, col) {
    const gl = this.gl, vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    for (const [loc, data] of [[0, pos], [1, nor]]) { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 3, gl.FLOAT, false, 0, 0); }
    if (col) { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, col, gl.STATIC_DRAW); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 0, 0); }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW); gl.bindVertexArray(null); this.meshes[name] = { vao, count: idx.length, type: gl.UNSIGNED_SHORT, scale: 1, mscale: 1 };
  }
  /** Bỏ một lưới không dùng nữa, trả bộ nhớ. */
  drop(name) { const gl = this.gl, m = this.meshes[name]; gl.bindVertexArray(m.vao); const b = [gl.getVertexAttrib(0, gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING), gl.getVertexAttrib(1, gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING), gl.getVertexAttrib(2, gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING), gl.getParameter(gl.ELEMENT_ARRAY_BUFFER_BINDING)]; gl.bindVertexArray(null); gl.deleteVertexArray(m.vao); b.forEach((x) => gl.deleteBuffer(x)); delete this.meshes[name]; }
  /** srgb: ảnh màu; tile: vân lặp lại vô hạn. */
  texture(name, img, { srgb = true, tile = false } = {}) {
    const gl = this.gl; this.tex[name] = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex[name]); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (!tile) for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); if (this.aniso) gl.texParameterf(gl.TEXTURE_2D, this.aniso.TEXTURE_MAX_ANISOTROPY_EXT, tile ? 2 : 3);
  }
  bind(unit, t) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); if (unit) gl.activeTexture(gl.TEXTURE0); }
  /** Ảnh màu và ảnh độ gồ của một loài; tile: vân cát hoặc đá. */
  skin(u, tex) { this.gl.uniform1i(u.uUseTex, tex ? 1 : 0); if (tex) { this.bind(0, this.tex[tex]); this.bind(1, this.tex[tex + '_n']); } }
  resize() {
    const c = this.canvas, dpr = Math.min(devicePixelRatio || 1, 2), d = Math.min(dpr, Math.max(1, Math.sqrt(4.9e6 / Math.max(1, c.clientWidth * c.clientHeight)))) * this.quality, w = Math.max(1, Math.round(c.clientWidth * d)), h = Math.max(1, Math.round(c.clientHeight * d));
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } return w / h;
  }
  /** Đặt camera: tâm khung (cx, cy), bề cao khung H ở mặt phẳng z = 0. */
  look(cx, cy, H) {
    const c = this.canvas, ar = c.width / c.height, D = 2.4 * H + 2, n = D * 0.3, f = D + 40, sx = 2 * D / (H * ar), sy = 2 * D / H, A = -(f + n) / (f - n), B = -2 * f * n / (f - n);
    this.vp = new Float32Array([sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, A, -1, -sx * cx, -sy * cy, -A * D + B, D]); this.eye = [cx, cy, D]; this.D = D; this.cam = [cx, cy, H];
    this.view = { w: H * ar, h: H, cx, cy, top: cy + H / 2, bottom: cy - H / 2, left: cx - H * ar / 2, right: cx + H * ar / 2 }; this.px = c.height / H * D; this.tris = this.calls = 0; return this.view;
  }
  toWorld(px, py, z = 0) { const r = this.canvas.getBoundingClientRect(), v = this.view, k = (this.D - z) / this.D; return [v.cx + ((px - r.left) / r.width - 0.5) * v.w * k, v.cy + (0.5 - (py - r.top) / r.height) * v.h * k]; }
  toScreen(x, y, z = 0) { const r = this.canvas.getBoundingClientRect(), v = this.view, k = this.D / (this.D - z); return [((x - v.cx) * k / v.w + 0.5) * r.width, (0.5 - (y - v.cy) * k / v.h) * r.height]; }
  /** Vật tâm (x, y, z) bán kính r có lọt vào khung nhìn không. */
  sees(x, y, z, r) { const v = this.view, k = (this.D - z) / this.D; return Math.abs(x - v.cx) < v.w / 2 * k + r && Math.abs(y - v.cy) < v.h / 2 * k + r; }
  /** Bề cao trên màn hình (điểm ảnh) của vật cao s ở độ sâu z. */
  pixels(s, z) { return s * this.px / (this.D - z); }
  use(prog, t, w = this.canvas.width, h = this.canvas.height) { const gl = this.gl; gl.useProgram(prog.p); gl.uniform1f(prog.u.uT, t); gl.uniform2f(prog.u.uRes, w, h); gl.uniform3fv(prog.u.uCam, this.cam); gl.uniform1f(prog.u.uD, this.D); if (prog.u.uVP) gl.uniformMatrix4fv(prog.u.uVP, false, this.vp); if (prog.u.uNL) { gl.uniform1i(prog.u.uNL, this.lamps.n); gl.uniform4fv(prog.u.uGl, this.lamps.at); gl.uniform3fv(prog.u.uGc, this.lamps.col); gl.uniform1f(prog.u.uGrit, 1); } }
  /** Tia nắng và vân sáng tính trên ảnh nhỏ rồi trải ra, đỡ gần hết công vẽ trên màn hình lớn. */
  pass(to, id, t) { const gl = this.gl, u = this.bg.u; gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.f : null); gl.viewport(0, 0, to ? to.n : this.canvas.width, to ? to.n : this.canvas.height); this.use(this.bg, t, ...(to ? [to.n, to.n] : [])); gl.uniform1i(u.uPass, id); gl.uniform1f(u.uAr, this.canvas.width / this.canvas.height); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  begin(t) {
    const gl = this.gl; this.t = t; gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.depthMask(false); this.bind(0, null); this.bind(2, null); this.pass(this.cau, 3, t); this.bind(2, this.cau.t); gl.activeTexture(gl.TEXTURE2); gl.generateMipmap(gl.TEXTURE_2D); gl.activeTexture(gl.TEXTURE0); this.pass(this.ray, 2, t);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.depthMask(true); gl.viewport(0, 0, this.canvas.width, this.canvas.height); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); this.bind(4, this.tex.grain); this.solid();
  }
  /** Nền nước. Gọi sau khi vẽ xong cát, đá, cây: chỗ nào đã bị che thì khỏi tính, nhẹ máy hơn vẽ nền trước. */
  backdrop() { const gl = this.gl; gl.depthMask(false); gl.depthFunc(gl.LEQUAL); this.bind(0, this.ray.t); this.pass(null, 0, this.t); gl.depthFunc(gl.LESS); gl.depthMask(true); }
  /** Quay lại lượt vẽ từng vật. */
  solid() { const gl = this.gl; this.use(this.obj, this.t); gl.uniform3fv(this.obj.u.uEye, this.eye); gl.uniform1f(this.obj.u.uUi, 0); }
  draw(name, model, { kind = 0, morph = [0, 0, 0, 0], bones, tex = null, pale = 0, alpha = 1, shadows, tint, glow = 0, glass, tile, grit = 1 } = {}) {
    const gl = this.gl, m = this.meshes[name], u = this.obj.u;
    gl.uniform4fv(u.uTint, tint || NONE); gl.uniform1f(u.uGlow, glow); gl.uniform1f(u.uGrit, grit); gl.uniform1i(u.uKind, glass ? 5 : kind); gl.uniformMatrix4fv(u.uModel, false, model); gl.uniform4fv(u.uM, morph); gl.uniform1f(u.uS, m.scale); gl.uniform1f(u.uMS, m.mscale); gl.uniform1f(u.uPale, pale); gl.uniform1f(u.uAlpha, alpha);
    gl.uniform1i(u.uSkin, bones ? 1 : 0); if (bones) gl.uniform4fv(u.uB, bones); this.skin(u, tex); if (shadows) gl.uniform4fv(u.uSh, shadows); if (tile) this.bind(3, this.tex[tile]);
    if (alpha < 1 || glass || (tex && kind === 3)) { // màng vây trong mờ
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
    gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.count, m.type, 0); gl.disable(gl.BLEND); this.tris += m.count / 3; this.calls++;
  }
  /** Mở lượt vẽ hàng loạt, rồi gọi many() cho từng loại, xong gọi use(obj) lại nếu cần. */
  batch() { const gl = this.gl, u = this.ins.u; this.use(this.ins, this.t); gl.uniform3fv(u.uEye, this.eye); gl.uniform1f(u.uPale, 0); gl.uniform1f(u.uAlpha, 1); }
  many(name, data, n, { kind = 0, speed = 0, tex = null, tile = null } = {}) {
    if (!n) return; const gl = this.gl, m = this.meshes[name], u = this.ins.u; gl.uniform1i(u.uKind, kind); gl.uniform1f(u.uS, m.scale); gl.uniform1f(u.uMS, m.mscale); gl.uniform1f(u.uW, speed); this.skin(u, tex); if (tile) this.bind(3, this.tex[tile]); const thin = tex && kind === 3; if (thin) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
    gl.bindVertexArray(m.many); gl.bindBuffer(gl.ARRAY_BUFFER, this.ibuf); gl.bufferData(gl.ARRAY_BUFFER, data.subarray(0, n * 8), gl.DYNAMIC_DRAW);
    for (const i of [0, 1]) { gl.enableVertexAttribArray(3 + i); gl.vertexAttribPointer(3 + i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(3 + i, 1); }
    gl.drawElementsInstanced(gl.TRIANGLES, m.count, m.type, 0, n); if (thin) gl.disable(gl.BLEND); this.tris += m.count / 3 * n; this.calls++;
  }
  /** Mở lượt vẽ giao diện: 1 đơn vị = 100 điểm ảnh CSS, gốc giữa màn hình. (ex, ey): mắt lệch nhẹ theo con trỏ cho thấy khối. */
  ui(ex, ey) {
    const gl = this.gl, c = this.canvas, w = c.clientWidth / 100, h = c.clientHeight / 100, D = 2.2 * Math.max(w, h), n = D * 0.5, f = D + 10, A = -(f + n) / (f - n), B = -2 * f * n / (f - n);
    this.vp = new Float32Array([2 * D / w, 0, 0, 0, 0, 2 * D / h, 0, 0, -2 * ex / w, -2 * ey / h, A, -1, 0, 0, -A * D + B, D]); this.uipx = c.height / h * D; gl.clear(gl.DEPTH_BUFFER_BIT); this.use(this.obj, this.t); gl.uniform3f(this.obj.u.uEye, ex, ey, D); gl.uniform1f(this.obj.u.uUi, 1); gl.uniform1i(this.obj.u.uNL, 0);
  }
  uiEnd(points, glass) { const gl = this.gl; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); glass(); gl.enable(gl.BLEND); this.dots(points, this.uipx); gl.depthMask(true); gl.disable(gl.BLEND); }
  dots(points, px) { const gl = this.gl; if (!points.length) return; this.use(this.pt, this.t); gl.uniform1f(this.pt.u.uPx, px); gl.bindVertexArray(this.pvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.pbuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.DYNAMIC_DRAW); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, points.length / 8); }
  end(points) {
    const gl = this.gl; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    this.dots(points, this.px);
    gl.disable(gl.DEPTH_TEST); this.bind(0, this.ray.t); this.pass(null, 1, this.t); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND);
  }
}
