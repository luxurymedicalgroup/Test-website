// Luxury Medical Group 3D world. Bundled by _3d/build.sh into assets/3d/scene.min.js
// A fixed WebGL stage behind the page. The camera flies down a corridor of floating
// structures as the visitor scrolls: a gold peptide double helix, a holographic
// icosahedron with orbit rings, a gold knot, a particle "molecule" that bursts
// around the camera, drifting shards and gold dust.
import {
  WebGLRenderer, Scene, PerspectiveCamera, FogExp2, Color, Group, Object3D, Vector3, Vector2,
  InstancedMesh, SphereGeometry, CylinderGeometry, IcosahedronGeometry, OctahedronGeometry,
  TorusGeometry, TorusKnotGeometry, EdgesGeometry, BufferGeometry, BufferAttribute,
  MeshPhysicalMaterial, MeshStandardMaterial, LineBasicMaterial, ShaderMaterial,
  LineSegments, Mesh, Points, PointLight, DirectionalLight, AmbientLight, PMREMGenerator,
  AdditiveBlending, ACESFilmicToneMapping, SRGBColorSpace, MathUtils, Quaternion, Raycaster, Plane
} from 'three';
import { buildShowroom } from './showroom.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const GOLD = new Color('#C9A45C'), GOLD_L = new Color('#F3DFA6');
const { clamp, lerp, damp } = MathUtils;

export function start(stage, opt = {}) {
  const mobile = !!opt.mobile;
  const home = opt.page === 'home';
  const html = document.documentElement;
  let dpr = Math.min(window.devicePixelRatio || 1, mobile ? 1.25 : 1.6);

  const renderer = new WebGLRenderer({ antialias: !mobile, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(dpr);
  renderer.setClearColor('#0B0B0C', 1);
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = SRGBColorSpace;
  stage.appendChild(renderer.domElement);

  const scene = new Scene();
  scene.fog = new FogExp2('#0B0B0C', 0.068);
  const pm = new PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  pm.dispose();

  const camera = new PerspectiveCamera(mobile ? 58 : 46, 1, 0.1, 140);
  scene.add(new AmbientLight('#3a2f1c', 0.6));
  const key = new DirectionalLight('#fff1d0', 2.2); key.position.set(4, 6, 5); scene.add(key);
  const cursorLight = new PointLight('#F3DFA6', 22, 14, 1.6); scene.add(cursorLight);

  // ---------- materials ----------
  const gold = new MeshPhysicalMaterial({ color: GOLD, metalness: 1, roughness: 0.22, clearcoat: 0.6, clearcoatRoughness: 0.2, envMapIntensity: 1.25 });
  const goldBright = new MeshPhysicalMaterial({ color: GOLD_L, metalness: 1, roughness: 0.14, envMapIntensity: 1.5 });
  const obsidian = new MeshPhysicalMaterial({ color: '#121110', metalness: 0.65, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05,
    iridescence: 1, iridescenceIOR: 1.6, envMapIntensity: 1.6 });
  const lineGold = new LineBasicMaterial({ color: GOLD_L, transparent: true, opacity: 0.55, blending: AdditiveBlending, depthWrite: false });

  // Corridor length scales with the page so every section has something floating by
  const travel = () => clamp((html.scrollHeight / Math.max(1, window.innerHeight)) * 7.5, 70, 140);
  let L = travel();
  const side = () => (mobile ? 1.15 : clamp(camera.aspect * 1.7, 1.6, 3.6));

  const world = new Group(); scene.add(world);
  const anims = [];

  // ---------- 1. Peptide double helix (instanced, fully dynamic) ----------
  const helix = (() => {
    const N = mobile ? 26 : 34, BEADS = 3;
    const node = new InstancedMesh(new SphereGeometry(0.15, mobile ? 14 : 22, mobile ? 10 : 16), gold, N * 2);
    const glass = new InstancedMesh(new SphereGeometry(0.075, 10, 8), obsidian, N * 2 * BEADS);
    const rung = new InstancedMesh(new CylinderGeometry(0.028, 0.028, 1, 8, 1, true), goldBright, N);
    const g = new Group(); g.add(node, glass, rung);
    const o = new Object3D(), a = new Vector3(), b = new Vector3(), up = new Vector3(0, 1, 0), q = new Quaternion();
    const burst = new Float32Array(N * 2 * 3); const bv = new Float32Array(N * 2 * 3);
    let twist = 1, unzip = 0, kick = 0;
    const H = 9, R = 1.05;
    const pos = (s, i, t, out) => {
      const u = i / (N - 1), y = (u - 0.5) * H;
      const ang = u * Math.PI * 5.2 * twist + t * 0.35 + s * Math.PI;
      const r = R * (1 + 0.12 * Math.sin(t * 1.3 + u * 9)) + unzip * (0.6 + 1.8 * Math.abs(u - 0.5)) * (s ? 1 : -1) * 0.5;
      out.set(Math.cos(ang) * r, y, Math.sin(ang) * r);
      const k = (s * N + i) * 3; out.x += burst[k]; out.y += burst[k + 1]; out.z += burst[k + 2];
      return out;
    };
    return {
      g,
      burst(strength = 1) {
        kick = 1;
        for (let i = 0; i < bv.length; i++) bv[i] += (Math.random() - 0.5) * 0.9 * strength;
      },
      update(t, dt, focus) {
        twist = lerp(twist, 1 - focus * 0.55, 0.05); unzip = lerp(unzip, focus, 0.05);
        for (let i = 0; i < burst.length; i++) { bv[i] -= burst[i] * 9 * dt; bv[i] *= Math.exp(-2.4 * dt); burst[i] += bv[i] * dt * 6; }
        kick *= Math.exp(-dt);
        let gi = 0;
        for (let s = 0; s < 2; s++) for (let i = 0; i < N; i++) {
          pos(s, i, t, a);
          const pulse = 1 + 0.45 * Math.max(0, Math.sin(t * 2.2 - i * 0.45 + s)) ** 8; // light travelling up the strand
          o.position.copy(a); o.scale.setScalar(pulse); o.quaternion.identity(); o.updateMatrix(); node.setMatrixAt(s * N + i, o.matrix);
          if (i < N - 1) {
            pos(s, i + 1, t, b);
            for (let k = 1; k <= BEADS; k++) {
              o.position.lerpVectors(a, b, k / (BEADS + 1)); o.scale.setScalar(1); o.updateMatrix(); glass.setMatrixAt(gi++, o.matrix);
            }
          }
        }
        glass.count = gi;
        for (let i = 0; i < N; i++) {
          pos(0, i, t, a); pos(1, i, t, b);
          const len = a.distanceTo(b); const gap = clamp(unzip * 1.4, 0, 0.9);
          o.position.lerpVectors(a, b, 0.5);
          q.setFromUnitVectors(up, b.clone().sub(a).normalize());
          o.quaternion.copy(q); o.scale.set(1, len * (1 - gap), 1); o.updateMatrix(); rung.setMatrixAt(i, o.matrix);
        }
        node.instanceMatrix.needsUpdate = glass.instanceMatrix.needsUpdate = rung.instanceMatrix.needsUpdate = true;
      }
    };
  })();
  helix.g.rotation.set(0.18, 0, -0.42);
  const helixMount = new Group(); helixMount.add(helix.g); world.add(helixMount);

  // ---------- 2. Holographic icosahedron with orbit rings ----------
  const holo = (() => {
    const g = new Group();
    const core = new Mesh(new IcosahedronGeometry(0.95, 0), obsidian); core.material = obsidian.clone(); core.material.flatShading = true;
    const cage = new LineSegments(new EdgesGeometry(new IcosahedronGeometry(1.6, 1)), lineGold);
    const rings = [1.0, 1.35, 1.7].map((s, i) => {
      const r = new Mesh(new TorusGeometry(2.1 * s, 0.012 + i * 0.004, 6, 120), goldBright);
      r.rotation.set(Math.random() * 3, Math.random() * 3, 0); g.add(r); return r;
    });
    const sats = new InstancedMesh(new OctahedronGeometry(0.09, 0), goldBright, 3);
    g.add(core, cage, sats);
    const o = new Object3D();
    return { g, update(t, dt, focus) {
      core.rotation.y = t * 0.4; core.rotation.x = t * 0.23;
      cage.rotation.y = -t * 0.15; cage.rotation.z = t * 0.07;
      const breathe = 1 + focus * 0.25 + Math.sin(t * 1.7) * 0.02; cage.scale.setScalar(breathe);
      rings.forEach((r, i) => {
        r.rotation.x += dt * (0.2 + i * 0.13); r.rotation.y += dt * (0.11 - i * 0.05);
        o.position.set(Math.cos(t * (0.8 + i * 0.3) + i * 2) * 2.1 * [1, 1.35, 1.7][i], 0, Math.sin(t * (0.8 + i * 0.3) + i * 2) * 2.1 * [1, 1.35, 1.7][i]);
        o.position.applyEuler(r.rotation); o.updateMatrix(); sats.setMatrixAt(i, o.matrix);
      });
      sats.instanceMatrix.needsUpdate = true;
    } };
  })();
  const holoMount = new Group(); holoMount.add(holo.g); world.add(holoMount);

  // corridor: helix leads, the holo floats by next
  const hero = { mount: helixMount, obj: helix }, second = { mount: holoMount, obj: holo };
  const M = { gold, goldBright, obsidian, lineGold };
  const themed = null;

  // ---------- showroom: the page's themed piece (home: every program) on display in a neon studio ----------
  const SZ = -400;
  const show = opt.show && opt.show.length ? buildShowroom(M, mobile, opt.show) : null;
  const showEl = document.querySelector('.lmg3d-show');
  if (show) { show.g.position.set(0, 0, SZ); scene.add(show.g); }
  const camA = new Vector3(), camB = new Vector3(), lookA = new Vector3(), lookB = new Vector3();
  let sw = 0;

  // ---------- 3. Gold knot ----------
  const knot = new Mesh(new TorusKnotGeometry(1.15, 0.3, mobile ? 120 : 220, mobile ? 14 : 22, 2, 3), gold);
  world.add(knot);

  // ---------- 4. Particle molecule that bursts around the camera ----------
  const cloud = (() => {
    const n = mobile ? 900 : 2200;
    const p = new Float32Array(n * 3), d = new Float32Array(n * 3), r = new Float32Array(n);
    const ga = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < n; i++) {
      const y = 1 - (i / (n - 1)) * 2, rad = Math.sqrt(1 - y * y), th = ga * i, s = 2.2;
      p.set([Math.cos(th) * rad * s, y * s, Math.sin(th) * rad * s], i * 3);
      const v = new Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize().multiplyScalar(5 + Math.random() * 9);
      d.set([v.x, v.y, v.z], i * 3); r[i] = Math.random();
    }
    const geo = new BufferGeometry();
    geo.setAttribute('position', new BufferAttribute(p, 3));
    geo.setAttribute('dir', new BufferAttribute(d, 3));
    geo.setAttribute('rnd', new BufferAttribute(r, 1));
    const mat = new ShaderMaterial({
      transparent: true, depthWrite: false, blending: AdditiveBlending,
      uniforms: { uT: { value: 0 }, uMix: { value: 0 }, uPx: { value: dpr }, uC1: { value: GOLD }, uC2: { value: GOLD_L } },
      vertexShader: `attribute vec3 dir;attribute float rnd;uniform float uT,uMix,uPx;varying float vA;varying float vR;
        void main(){float e=uMix*uMix*(3.-2.*uMix);vec3 p=position*(1.+.04*sin(uT*2.+rnd*30.))+dir*e;
        p+=vec3(sin(uT*.6+rnd*20.),cos(uT*.5+rnd*13.),sin(uT*.4+rnd*7.))*.12*(1.+e*4.);
        vec4 mv=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*mv;
        gl_PointSize=(1.6+rnd*2.6)*uPx*(28./-mv.z);vA=.35+.65*fract(rnd*7.+uT*.25);vR=rnd;}`,
      fragmentShader: `uniform vec3 uC1,uC2;varying float vA;varying float vR;
        void main(){vec2 c=gl_PointCoord-.5;float d=length(c);float a=smoothstep(.5,.0,d);a*=a;
        gl_FragColor=vec4(mix(uC1,uC2,vR),a*vA);}`
    });
    const pts = new Points(geo, mat); pts.frustumCulled = false;
    return { g: pts, mat };
  })();
  world.add(cloud.g);

  // ---------- 5. Second helix far down for the closing sections ----------
  const ring = new Group();
  { const t1 = new Mesh(new TorusGeometry(2.4, 0.05, 12, 160), goldBright); const t2 = new Mesh(new TorusGeometry(2.9, 0.012, 6, 160), goldBright);
    const cage = new LineSegments(new EdgesGeometry(new OctahedronGeometry(1.3, 0)), lineGold);
    const c = new Mesh(new OctahedronGeometry(0.9, 0), obsidian); ring.add(t1, t2, cage, c);
    anims.push((t) => { t1.rotation.set(t * 0.3, t * 0.2, 0); t2.rotation.set(-t * 0.15, t * 0.25, t * 0.1); cage.rotation.y = t * 0.5; c.rotation.y = -t * 0.6; c.rotation.x = t * 0.3; });
  }
  world.add(ring);

  // ---------- Shards drifting through the whole corridor ----------
  const shards = (() => {
    const n = mobile ? 18 : 46;
    const m1 = new InstancedMesh(new OctahedronGeometry(0.16, 0), gold, n);
    const m2 = new InstancedMesh(new IcosahedronGeometry(0.14, 0), obsidian, n);
    const data = [];
    for (let i = 0; i < n * 2; i++) data.push({ x: (Math.random() < 0.25 ? -1 : 1) * (mobile ? 1.6 + Math.random() * 3 : 3.6 + Math.random() * 6), y: (Math.random() - 0.5) * 9, z: 0, f: Math.random(), s: 0.5 + Math.random() * 1.4, r: new Vector3(Math.random(), Math.random(), Math.random()) });
    const o = new Object3D();
    return { g: [m1, m2], place() { data.forEach((d) => { d.z = -2 - d.f * (L + 14); }); }, update(t) {
      data.forEach((d, i) => {
        o.position.set(d.x + Math.sin(t * 0.3 + i) * 0.4, d.y + Math.sin(t * 0.5 + i * 1.7) * 0.5, d.z);
        o.rotation.set(t * d.r.x, t * d.r.y, t * d.r.z); o.scale.setScalar(d.s); o.updateMatrix();
        (i < n ? m1 : m2).setMatrixAt(i % n, o.matrix);
      });
      m1.instanceMatrix.needsUpdate = m2.instanceMatrix.needsUpdate = true;
    } };
  })();
  shards.g.forEach((m) => world.add(m));

  // ---------- Gold dust that streaks with scroll speed ----------
  const dust = (() => {
    const n = mobile ? 900 : 2600;
    const p = new Float32Array(n * 3), r = new Float32Array(n);
    for (let i = 0; i < n; i++) { p.set([(Math.random() - 0.5) * 26, (Math.random() - 0.5) * 16, -Math.random() * 150 + 8], i * 3); r[i] = Math.random(); }
    const geo = new BufferGeometry(); geo.setAttribute('position', new BufferAttribute(p, 3)); geo.setAttribute('rnd', new BufferAttribute(r, 1));
    const mat = new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending,
      uniforms: { uT: { value: 0 }, uV: { value: 0 }, uPx: { value: dpr }, uC: { value: GOLD_L } },
      vertexShader: `attribute float rnd;uniform float uT,uV,uPx;varying float vA;
        void main(){vec3 p=position;p.y+=sin(uT*.2+rnd*40.)*.6;p.x+=cos(uT*.15+rnd*30.)*.6;
        vec4 mv=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*mv;
        gl_PointSize=(1.+rnd*2.2+abs(uV)*3.)*uPx*(14./-mv.z);
        vA=(.25+.75*pow(.5+.5*sin(uT*(1.+rnd*2.)+rnd*60.),3.))*smoothstep(60.,4.,-mv.z);}`,
      fragmentShader: `uniform vec3 uC;varying float vA;void main(){float d=length(gl_PointCoord-.5);float a=smoothstep(.5,0.,d);gl_FragColor=vec4(uC,a*a*vA);}` });
    const pts = new Points(geo, mat); pts.frustumCulled = false; return { g: pts, mat };
  })();
  world.add(dust.g);

  // ---------- layout along the corridor ----------
  const stations = [];
  function layout() {
    L = travel();
    const S = side();
    const at = (f) => -f * L - (home ? 7 : 8);
    // desktop keeps every structure in the right half, clear of the text column
    // desktop keeps every structure in the right half, clear of the text column
    const big = home && hero.obj === helix;
    hero.mount.position.set(mobile ? 1.55 : (big ? S * 0.7 : S * 1.05), mobile ? 1.1 : 0.3, at(0));
    hero.mount.scale.setScalar(mobile ? 0.62 : (big ? 1.3 : 0.85));
    second.mount.position.set(mobile ? -1.3 : S * 0.95, 0.2, at(0.24));
    second.mount.scale.setScalar(mobile ? 0.6 : 0.8);
    knot.position.set(mobile ? 1.3 : S * 1.05, -0.2, at(0.47));
    cloud.g.position.set(mobile ? 0 : S * 0.8, 0, at(0.68));
    ring.position.set(mobile ? -1.2 : S * 0.95, 0.1, at(0.9));
    stations.length = 0;
    stations.push([hero.mount, 0], [second.mount, 0.24], [knot, 0.47], [cloud.g, 0.68], [ring, 0.9]);
    stations.forEach(([o]) => { o.userData.base = o.position.clone(); });
    shards.place();
  }

  // ---------- input ----------
  const mouse = new Vector2(0, 0), mouseT = new Vector2(0, 0);
  let scrollT = 0, scroll = 0, vel = 0, lastY = window.scrollY;
  const ray = new Raycaster(), plane = new Plane(new Vector3(0, 0, 1), 0), hit = new Vector3();
  window.addEventListener('pointermove', (e) => { mouseT.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); }, { passive: true });
  const readScroll = () => { const m = html.scrollHeight - html.clientHeight; scrollT = m > 0 ? window.scrollY / m : 0; };
  window.addEventListener('scroll', readScroll, { passive: true });
  // Unexpected: a click or tap anywhere scatters the helix, the molecule flares
  let flare = 0;
  window.addEventListener('pointerdown', (e) => {
    if (e.target.closest && e.target.closest('a,button,input,select,textarea,label,summary,video')) return;
    helix.burst(1.2); flare = 1; if (show && sw > 0.5) show.burst();
  }, { passive: true });

  function resize() {
    const w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h; camera.updateProjectionMatrix();
    renderer.setSize(w, h, false); layout(); readScroll();
  }
  window.addEventListener('resize', resize);
  new ResizeObserver(() => { const nl = travel(); if (Math.abs(nl - L) > 2) layout(); }).observe(document.body);
  resize();

  // ---------- loop with adaptive quality ----------
  let t = 0, last = performance.now(), running = true, frames = 0, slow = 0, firstShown = false, intro = 0;
  const tmp = new Vector3();
  function frame(now) {
    if (!running) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now; t += dt; frames++;
    // quality governor: watch the first seconds, then drop resolution or bow out
    if (frames > 20 && frames < 200) { if (dt > 1 / 38) slow++; if (frames === 199 && slow > 90) degrade(); }

    intro = Math.min(1, intro + dt * 0.45);
    const y = window.scrollY; vel = lerp(vel, clamp((y - lastY) / Math.max(1, dt) / 2400, -1.5, 1.5), 0.12); lastY = y;
    scroll = damp(scroll, scrollT, 3.2, dt);
    mouse.x = damp(mouse.x, mouseT.x, 4, dt); mouse.y = damp(mouse.y, mouseT.y, 4, dt);

    // fluid camera: dolly down the corridor, bank into the scroll, drift toward the pointer
    const ease = 1 - Math.pow(1 - intro, 3);
    const cz = 6 + (1 - ease) * 7 - scroll * L;
    camA.set(mouse.x * 0.7 + Math.sin(t * 0.21) * 0.25, mouse.y * 0.45 + Math.cos(t * 0.17) * 0.18, cz);
    lookA.set(mouse.x * 1.4, mouse.y * 0.8, cz - 10);
    // showroom: when its section is pinned the camera swoops out of the corridor into the studio
    let swT = 0, idx = 0, local = 0;
    if (show && showEl) {
      const r = showEl.getBoundingClientRect(), vh = window.innerHeight, total = Math.max(1, r.height - vh);
      if (r.top > 0) swT = clamp(1 - r.top / (vh * 0.85), 0, 1); else if (r.bottom < vh) swT = clamp((r.bottom - vh * 0.15) / (vh * 0.85), 0, 1); else swT = 1;
      const p = clamp(-r.top / total, 0, 1), n = show.count;
      idx = Math.min(n - 1, Math.floor(p * n * 0.9999)); local = p * n - idx;
    }
    sw = damp(sw, swT, 4, dt);
    const sE = sw * sw * (3 - 2 * sw);
    if (sE > 0.001) {
      const off = mobile ? 0 : -2.3, orbit = Math.sin(t * 0.18) * 0.6 + mouse.x * 0.9;
      camB.set(off + orbit, (mobile ? 0.4 : 0.75) + mouse.y * 0.35, SZ + (mobile ? 11 : 7.4) - local * 0.6);
      lookB.set(off * 0.92 + mouse.x * 0.3, mobile ? -2.35 : 0.05, SZ);
      camA.lerp(camB, sE); lookA.lerp(lookB, sE);
      camA.y += Math.sin(sE * Math.PI) * 2.2; // swoop
    }
    scene.fog.density = lerp(0.068, 0.035, sE);
    camera.position.copy(camA);
    camera.lookAt(lookA);
    camera.rotateZ((-vel * 0.07 + Math.sin(t * 0.13) * 0.012 + mouse.x * -0.03) * (1 - sE) + Math.sin(sE * Math.PI) * 0.12);
    if (show) show.update(t, dt, sE, idx, local, vel);

    // pointer light sits where the cursor meets the nearest station's plane
    ray.setFromCamera(mouse, camera); plane.constant = -(cz - 7); ray.ray.intersectPlane(plane, hit) && cursorLight.position.copy(hit);

    // each station reacts as the camera passes it
    const near = (obj) => { const dz = camera.position.z - obj.position.z; return clamp(1 - Math.abs(dz - 7) / 9, 0, 1); };
    const heroFocus = clamp((scroll * L) / 9, 0, 1);
    helix.update(t, dt, hero.obj === helix ? heroFocus * (home ? 1 : 0.6) : near(helixMount) * 0.5);
    helix.g.rotation.y = t * 0.12;
    holo.update(t, dt, near(holoMount));
    // structures lean toward the pointer
    hero.mount.rotation.set(-mouse.y * 0.2, mouse.x * 0.4, 0); second.mount.rotation.y = mouse.x * 0.3;
    knot.rotation.set(t * 0.21 + scroll * 4, t * 0.33, 0);
    knot.scale.setScalar(1 + near(knot) * 0.18 + 0.05 * Math.sin(t * 2));
    const cz2 = camera.position.z - cloud.g.position.z;
    flare *= Math.exp(-dt * 1.6);
    cloud.mat.uniforms.uMix.value = clamp(1 - (cz2 - 2) / 8, 0, 1) * 0.9 + flare * 0.4;
    cloud.mat.uniforms.uT.value = t; cloud.g.rotation.y = t * 0.08;
    anims.forEach((f) => f(t, dt));
    shards.update(t);
    dust.mat.uniforms.uT.value = t; dust.mat.uniforms.uV.value = vel;
    // gentle bob so nothing is ever perfectly still
    // fly-by: as the camera closes in, each structure peels away to the side so it never sits on the text
    stations.forEach(([o], i) => {
      const b = o.userData.base, dz = camera.position.z - b.z;
      const pass = clamp((7.5 - dz) / 6.5, 0, 1), e = pass * pass;
      const dir = b.x === 0 ? (i % 2 ? 1 : -1) : Math.sign(b.x);
      o.position.set(b.x + dir * e * (mobile ? 5 : 7), b.y + Math.sin(t * 0.6 + i * 1.3) * 0.12 + e * 1.2, b.z);
      o.visible = dz > -2;
    });

    renderer.render(scene, camera);
    if (!firstShown) { firstShown = true; stage.classList.add('live'); }
    requestAnimationFrame(frame);
  }
  function degrade() {
    if (dpr > 0.9) {
      dpr = Math.max(0.75, dpr * 0.66); renderer.setPixelRatio(dpr); resize();
      cloud.mat.uniforms.uPx.value = dust.mat.uniforms.uPx.value = dpr;
      frames = 0; slow = 0; // give it another look at the lower resolution
    } else {
      running = false; stage.classList.remove('live');
      html.classList.remove('lmg3d'); html.classList.add('lmg3d-static');
      setTimeout(() => renderer.dispose(), 1800);
    }
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) running = false;
    else if (!running && html.classList.contains('lmg3d')) { running = true; last = performance.now(); requestAnimationFrame(frame); }
  });
  requestAnimationFrame(frame);

  // test hook: render a single frame at a given time/scroll (used for screenshots)
  window.__lmg3d = { show, scene, renderAt(sec, s = 0) { running = true; t = sec; scroll = scrollT = s; intro = 1; last = performance.now(); frame(last); running = false; }, resume() { running = true; last = performance.now(); requestAnimationFrame(frame); } };
}
