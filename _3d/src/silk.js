// "Silk": an endless sheet of liquid gold that flows behind the site.
// Waves are built in the vertex shader (domain-warped noise), shading is a custom metallic
// silk model with an iridescent rim. The pointer drags ripples through it, a click sends a
// shockwave, and each section of the page sets a new mood (flow, height, light, tint).
import { WebGLRenderer, Scene, PerspectiveCamera, PlaneGeometry, Mesh, ShaderMaterial, Vector2, Vector3, Color, MathUtils } from 'three';

const { clamp, lerp, damp } = MathUtils;

const NOISE = `
vec3 mod289(vec3 x){return x-floor(x*(1./289.))*289.;}vec4 mod289(vec4 x){return x-floor(x*(1./289.))*289.;}
vec4 perm(vec4 x){return mod289(((x*34.)+1.)*x);}vec4 tis(vec4 r){return 1.79284291400159-.85373472095314*r;}
float snoise(vec3 v){const vec2 C=vec2(1./6.,1./3.);const vec4 D=vec4(0.,.5,1.,2.);
vec3 i=floor(v+dot(v,C.yyy));vec3 x0=v-i+dot(i,C.xxx);vec3 g=step(x0.yzx,x0.xyz);vec3 l=1.-g;vec3 i1=min(g.xyz,l.zxy);vec3 i2=max(g.xyz,l.zxy);
vec3 x1=x0-i1+C.xxx;vec3 x2=x0-i2+C.yyy;vec3 x3=x0-D.yyy;i=mod289(i);
vec4 p=perm(perm(perm(i.z+vec4(0.,i1.z,i2.z,1.))+i.y+vec4(0.,i1.y,i2.y,1.))+i.x+vec4(0.,i1.x,i2.x,1.));
float n_=.142857142857;vec3 ns=n_*D.wyz-D.xzx;vec4 j=p-49.*floor(p*ns.z*ns.z);vec4 x_=floor(j*ns.z);vec4 y_=floor(j-7.*x_);
vec4 x=x_*ns.x+ns.yyyy;vec4 y=y_*ns.x+ns.yyyy;vec4 h=1.-abs(x)-abs(y);vec4 b0=vec4(x.xy,y.xy);vec4 b1=vec4(x.zw,y.zw);
vec4 s0=floor(b0)*2.+1.;vec4 s1=floor(b1)*2.+1.;vec4 sh=-step(h,vec4(0.));vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy;vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
vec3 p0=vec3(a0.xy,h.x);vec3 p1=vec3(a0.zw,h.y);vec3 p2=vec3(a1.xy,h.z);vec3 p3=vec3(a1.zw,h.w);
vec4 norm=tis(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));p0*=norm.x;p1*=norm.y;p2*=norm.z;p3*=norm.w;
vec4 m=max(.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.);m=m*m;return 42.*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));}
`;

// moods: [flow speed, wave height, frequency, fold sharpness, hue tilt (-1 rose .. +1 champagne), light angle]
const MOODS = {
  calm: [0.16, 0.9, 0.07, 0.25, 0.2, 0.0],
  flow: [0.26, 1.25, 0.085, 0.5, 0.0, 0.6],
  surge: [0.36, 1.45, 0.09, 0.7, -0.25, 1.2],
  deep: [0.2, 1.3, 0.06, 0.6, 0.45, -0.6],
  silk: [0.22, 1.05, 0.12, 0.4, -0.15, 0.3]
};

export function start(stage, opt = {}) {
  const mobile = !!opt.mobile, html = document.documentElement;
  let dpr = Math.min(window.devicePixelRatio || 1, mobile ? 1.5 : 1.75);
  const renderer = new WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(dpr); renderer.setClearColor('#050507', 1);
  stage.appendChild(renderer.domElement);
  const scene = new Scene();
  const camera = new PerspectiveCamera(mobile ? 60 : 44, 1, 0.1, 200);

  const seg = mobile ? 140 : 240;
  const geo = new PlaneGeometry(64, 44, seg, Math.round(seg * 0.7));
  geo.rotateX(-Math.PI / 2);

  const U = {
    uT: { value: 0 }, uFlow: { value: 0.3 }, uAmp: { value: 0.8 }, uFreq: { value: 0.28 }, uFold: { value: 0.5 },
    uHue: { value: 0 }, uLight: { value: new Vector3(0.4, 0.8, 0.3).normalize() },
    uMouse: { value: new Vector2(0, 0) }, uMouseAmp: { value: 0 }, uShock: { value: new Vector3(0, 0, -1) },
    uScroll: { value: 0 }, uCam: { value: new Vector3() },
    uGoldA: { value: new Color('#3b2a0e') }, uGoldB: { value: new Color('#c99a4a') }, uGoldC: { value: new Color('#fff0c8') },
    uRose: { value: new Color('#d48a7a') }, uChamp: { value: new Color('#f3e2b0') }, uFog: { value: new Color('#050507') }
  };

  const mat = new ShaderMaterial({
    uniforms: U,
    extensions: { derivatives: true },
    vertexShader: NOISE + `
      uniform float uT,uFlow,uAmp,uFreq,uFold,uMouseAmp,uScroll; uniform vec2 uMouse; uniform vec3 uShock;
      varying vec3 vW; varying float vH; varying float vD; varying vec3 vN;
      float field(vec2 p){
        float t=uT*uFlow;
        vec2 q=vec2(snoise(vec3(p*uFreq*.6,t*.5)),snoise(vec3(p*uFreq*.6+7.3,t*.5)));
        vec2 r=p*uFreq+q*1.6+vec2(t*.9,t*.35);
        float h=snoise(vec3(r,t*.4));
        float rn=snoise(vec3(r*1.05+4.,t*.6)); float f=1.-sqrt(rn*rn+.09);   // soft ridged folds = silk creases
        h=h*.85+pow(max(f,0.),2.)*uFold*.55-uFold*.2;
        h+=sin(p.x*.16+t*1.2+p.y*.05)*.4;                     // long swell running across the sheet
        return h;
      }
      float H(vec2 xz){
        float h=field(xz)*uAmp;
        float md=length(xz-uMouse);                              // pointer drags a ripple trail
        h+=sin(md*1.9-uT*4.)*exp(-md*.38)*.45*uMouseAmp;
        if(uShock.z>=0.){float sd=length(xz-uShock.xy),r=uShock.z*14.;h+=sin((sd-r)*1.3)*exp(-abs(sd-r)*.7)*1.2*exp(-uShock.z*1.3);}
        return h;
      }
      void main(){
        vec3 p=position;
        float h=H(p.xz); float e=.3;
        vec3 n=normalize(vec3(H(p.xz-vec2(e,0.))-H(p.xz+vec2(e,0.)),2.*e,H(p.xz-vec2(0.,e))-H(p.xz+vec2(0.,e))));
        vN=normalize((modelMatrix*vec4(n,0.)).xyz);
        p.y+=h; vH=h;
        vec4 w=modelMatrix*vec4(p,1.); vW=w.xyz;
        vec4 mv=viewMatrix*w; vD=-mv.z; gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader: `
      uniform float uHue,uT; uniform vec3 uLight,uCam,uGoldA,uGoldB,uGoldC,uRose,uChamp,uFog;
      varying vec3 vW; varying float vH; varying float vD; varying vec3 vN;
      void main(){
        vec3 n=normalize(vN);
        vec3 v=normalize(uCam-vW); vec3 l=normalize(uLight); vec3 h=normalize(l+v);
        float diff=max(dot(n,l),0.);
        float nh=max(dot(n,h),0.);
        vec3 tg=normalize(cross(n,vec3(0.,0.,1.))); float th=dot(tg,h); float aniso=pow(sqrt(max(0.,1.-th*th)),24.);
        float spec=pow(nh,48.)*.9+aniso*.45+pow(nh,8.)*.18;   // tight highlight + silk sheen along the weave
        float fres=pow(1.-max(dot(n,v),0.),4.);
        vec3 tint=uHue<0.?mix(uGoldB,uRose,-uHue):mix(uGoldB,uChamp,uHue);
        vec3 base=mix(uGoldA,tint,smoothstep(-.9,1.2,vH)*.85+diff*.35);
        vec3 irid=.5+.5*cos(6.2831*(fres*.9+vH*.15+vec3(0.,.33,.67))+uT*.2);
        vec3 col=base*(.04+diff*.34)+uGoldC*spec*.95+mix(uGoldC,irid,.45)*fres*.5;
        col=col/(1.+col*.55);                                   // soft tone map
        float fog=clamp(exp(-pow(vD*.032,2.)),0.,1.);
        col=mix(uFog,col,fog);
        gl_FragColor=vec4(pow(col,vec3(.92)),1.);
      }`
  });
  const silk = new Mesh(geo, mat); silk.frustumCulled = false; scene.add(silk);

  // ---------- section moods ----------
  const secs = [].slice.call(document.querySelectorAll('[data-mood]'));
  const target = MOODS.flow.slice(), cur = MOODS.flow.slice();
  function activeMood() {
    const mid = innerHeight * 0.5; let k = null;
    for (const s of secs) if (s.getBoundingClientRect().top < mid) k = s;
    return MOODS[(k || secs[0] || { getAttribute: () => 'flow' }).getAttribute('data-mood')] || MOODS.flow;
  }

  // ---------- input ----------
  const m = { x: 0, y: 0, tx: 0, ty: 0, amp: 0, tamp: 0, last: 0 };
  let shock = -1, shockAt = new Vector2();
  const toSheet = (cx, cy) => {
    // approximate pointer -> sheet coordinates (plane y=0) by intersecting the camera ray
    const ndc = new Vector3(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1, 0.5).unproject(camera);
    const dir = ndc.sub(camera.position).normalize(); const t = -camera.position.y / dir.y;
    return t > 0 ? new Vector2(camera.position.x + dir.x * t, camera.position.z + dir.z * t) : new Vector2(0, 0);
  };
  addEventListener('pointermove', (e) => { m.tx = e.clientX; m.ty = e.clientY; m.tamp = 1; m.last = performance.now(); }, { passive: true });
  addEventListener('pointerdown', (e) => {
    if (e.target.closest && e.target.closest('a,button,input,select,textarea,label,summary,video')) return;
    shockAt = toSheet(e.clientX, e.clientY); shock = 0;
  }, { passive: true });

  function resize() { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight, false); }
  addEventListener('resize', resize); resize();

  let t = 0, last = performance.now(), running = true, frames = 0, slow = 0, shown = false, sc = 0, vel = 0, lastY = scrollY;
  const theme = opt.theme || 0;
  function frame(now) {
    if (!running) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now; t += dt; frames++;
    if (frames > 30 && frames < 230) { if (dt > 1 / 34) slow++; if (frames === 229 && slow > 110) degrade(); }

    const want = activeMood(); for (let i = 0; i < 6; i++) { target[i] = want[i]; cur[i] = damp(cur[i], target[i], 1.4, dt); }
    const mx = document.documentElement.scrollHeight - innerHeight; const s = mx > 0 ? scrollY / mx : 0;
    sc = damp(sc, s, 3, dt);
    const y = scrollY; vel = lerp(vel, clamp((y - lastY) / Math.max(dt, 1e-3) / 2000, -1.5, 1.5), 0.1); lastY = y;

    U.uT.value = t; U.uFlow.value = cur[0] * (1 + Math.abs(vel) * 1.5); U.uAmp.value = cur[1]; U.uFreq.value = cur[2]; U.uFold.value = cur[3];
    U.uHue.value = clamp(cur[4] + theme, -1, 1);
    const la = cur[5] + Math.sin(t * 0.07) * 0.4; U.uLight.value.set(Math.sin(la) * 0.7, 0.75, Math.cos(la) * 0.5 - 0.3).normalize();

    // camera glides over the sheet: low and raking at the top, rising and turning as you scroll
    const ang = sc * Math.PI * 0.9 - 0.25;
    const height = (mobile ? 8.5 : 7.4) + sc * 3.5;
    const dist = 11;
    m.x = damp(m.x, m.tx, 6, dt); m.y = damp(m.y, m.ty, 6, dt);
    const px = (m.x / innerWidth - 0.5), py = (m.y / innerHeight - 0.5);
    camera.position.set(Math.sin(ang) * dist + px * 1.2, height - py * 0.8, Math.cos(ang) * dist);
    camera.lookAt(Math.sin(ang) * 1.5, -1.8, Math.cos(ang) * 1.5 - 4.5);
    camera.rotateZ(-vel * 0.05 + Math.sin(t * 0.1) * 0.02);
    U.uCam.value.copy(camera.position);

    if (performance.now() - m.last > 1800) m.tamp = 0;
    m.amp = damp(m.amp, m.tamp, 2, dt); U.uMouseAmp.value = m.amp;
    const sp = toSheet(m.x, m.y); U.uMouse.value.lerp(sp, 0.25);
    if (shock >= 0) { shock += dt * 0.9; U.uShock.value.set(shockAt.x, shockAt.y, shock); if (shock > 2.5) { shock = -1; U.uShock.value.z = -1; } }

    renderer.render(scene, camera);
    if (!shown) { shown = true; stage.classList.add('live'); }
    requestAnimationFrame(frame);
  }
  function degrade() {
    if (dpr > 1) { dpr = 1; renderer.setPixelRatio(1); resize(); frames = 0; slow = 0; return; }
    running = false; stage.classList.remove('live'); html.classList.remove('v5-3d'); html.classList.add('v5-static');
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) running = false; else if (!running && html.classList.contains('v5-3d')) { running = true; last = performance.now(); requestAnimationFrame(frame); } });
  requestAnimationFrame(frame);
  window.__lmg3d = {
    renderAt(sec) { running = true; t = sec; const w = activeMood(); for (let i = 0; i < 6; i++) cur[i] = w[i]; const mx = document.documentElement.scrollHeight - innerHeight; sc = mx > 0 ? scrollY / mx : 0; last = performance.now(); frame(last); running = false; },
    settle() {}, resume() { running = true; last = performance.now(); requestAnimationFrame(frame); }
  };
}
