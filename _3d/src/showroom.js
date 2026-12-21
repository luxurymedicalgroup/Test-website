// The showroom: a dark studio with gold neon light strips, a spotlight cone in haze, a glossy floor
// and a turntable. One themed piece is on display at a time; scrolling swaps them like a gallery.
import {
  Group, Mesh, PlaneGeometry, BoxGeometry, CylinderGeometry, ConeGeometry, TorusGeometry, MeshBasicMaterial,
  MeshPhysicalMaterial, ShaderMaterial, SpotLight, PointLight, Color, AdditiveBlending, DoubleSide, MathUtils
} from 'three';
import { buildTheme } from './themes.js';

const { clamp, lerp } = MathUtils;

function neonBar(len, mat, glowMat) {
  const g = new Group();
  const core = new Mesh(new BoxGeometry(len, 0.025, 0.025), mat);
  const glow = new Mesh(new PlaneGeometry(len + 0.3, 0.42), glowMat);
  glow.rotation.x = Math.PI / 2;
  g.add(core, glow); return g;
}

export function buildShowroom(M, mobile, items) {
  const g = new Group();
  const neon = new MeshBasicMaterial({ color: '#FFE7B0', toneMapped: false });
  const glowMat = new ShaderMaterial({
    transparent: true, depthWrite: false, blending: AdditiveBlending, side: DoubleSide,
    uniforms: { uI: { value: 1 }, uC: { value: new Color('#E8C77E') } },
    vertexShader: 'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform float uI;uniform vec3 uC;varying vec2 vU;void main(){float d=abs(vU.y-.5)*2.;float a=exp(-d*d*9.)*.55*uI;gl_FragColor=vec4(uC,a);}'
  });

  // floor: glossy black with a pool of light under the turntable
  const floor = new Mesh(new PlaneGeometry(60, 40), new MeshPhysicalMaterial({ color: '#070708', metalness: 0, roughness: 0.55, envMapIntensity: 0, specularIntensity: 0.35 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.6;
  const pool = new Mesh(new PlaneGeometry(9, 9), new ShaderMaterial({
    transparent: true, depthWrite: false, blending: AdditiveBlending,
    uniforms: { uI: { value: 1 } },
    vertexShader: 'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform float uI;varying vec2 vU;void main(){float d=length(vU-.5)*2.;gl_FragColor=vec4(vec3(1.,.86,.58),smoothstep(1.,0.,d)*.22*uI);}'
  }));
  pool.rotation.x = -Math.PI / 2; pool.position.y = -1.58;

  // back wall and ceiling neon: two chevrons and a frame, like a car studio
  const wall = new Mesh(new PlaneGeometry(60, 20), new MeshPhysicalMaterial({ color: '#060607', roughness: 0.9, metalness: 0, envMapIntensity: 0, specularIntensity: 0.2 }));
  wall.position.set(0, 4, -7);
  const ceil = new Group(); ceil.position.y = 2.75;
  const chevron = (z, w, depth) => {
    const L = Math.hypot(w, depth);
    [-1, 1].forEach((s) => { const b = neonBar(L, neon, glowMat); b.position.set(s * w / 2, 0, z + depth / 2); b.rotation.y = s * Math.atan2(depth, w); ceil.add(b); });
  };
  chevron(-4.6, 8, 2.6); chevron(-1.4, 11, 3.4); chevron(2.2, 15, 3.6);
  const side = (x) => { const b = neonBar(10, neon, glowMat); b.rotation.y = Math.PI / 2; b.position.set(x, 0, -2); ceil.add(b); };
  side(-7); side(7);
  const floorStrip = neonBar(20, neon, glowMat); floorStrip.position.set(0, -1.59, -6.6);

  // volumetric spotlight cone and the real light it implies
  const cone = new Mesh(new ConeGeometry(2.6, 6, 48, 1, true), new ShaderMaterial({
    transparent: true, depthWrite: false, blending: AdditiveBlending, side: DoubleSide,
    uniforms: { uT: { value: 0 }, uI: { value: 1 } },
    vertexShader: 'varying vec3 vP;varying vec3 vN;varying vec3 vV;void main(){vP=position;vec4 w=modelViewMatrix*vec4(position,1.);vN=normalize(normalMatrix*normal);vV=normalize(-w.xyz);gl_Position=projectionMatrix*w;}',
    fragmentShader: 'uniform float uT,uI;varying vec3 vP;varying vec3 vN;varying vec3 vV;void main(){float h=clamp((3.-vP.y)/6.,0.,1.);float rim=pow(1.-abs(dot(vN,vV)),1.6);float n=.75+.25*sin(vP.y*3.+uT*.7+vP.x*4.);float a=(1.-rim)*h*(1.-h*.35)*.13*n*uI;gl_FragColor=vec4(1.,.9,.68,a);}'
  }));
  cone.position.y = 0.1; cone.scale.set(0.8, 0.53, 0.8);
  const spot = new SpotLight('#ffe6b8', 30, 14, 0.3, 0.7, 1.6); spot.position.set(0, 2.75, 0.3);
  const rimL = new PointLight('#E8C77E', 10, 9, 1.8); rimL.position.set(-3, 1.2, -2.5);

  // turntable
  const table = new Group(); table.position.y = -1.55;
  table.add(new Mesh(new CylinderGeometry(1.9, 2.0, 0.08, 72), new MeshPhysicalMaterial({ color: '#0b0b0c', metalness: 0.9, roughness: 0.3, envMapIntensity: 0.07 })));
  const rim = new Mesh(new TorusGeometry(1.95, 0.02, 8, 120), neon); rim.rotation.x = Math.PI / 2; rim.position.y = 0.04; table.add(rim);

  const stage = new Group(); stage.add(spot.target);
  g.add(floor, pool, wall, ceil, floorStrip, cone, spot, rimL, table, stage);

  // the pieces on display
  const pieces = items.map((name) => {
    const t = buildTheme(name, M, mobile);
    const holder = new Group(); holder.add(t.g); holder.visible = false; stage.add(holder);
    return { t, holder };
  });
  let cur = -1, shown = 0, flash = 0;

  return {
    g, stage, count: pieces.length,
    burst() { const p = pieces[cur]; if (p && p.t.burst) p.t.burst(); flash = 1; },
    update(t, dt, w, idx, local, vel) {
      g.visible = w > 0.001;
      if (!g.visible) return;
      if (idx !== cur) { cur = idx; shown = 0; flash = 1; }
      shown = Math.min(1, shown + dt * 1.6);
      flash *= Math.exp(-dt * 3);
      const ease = 1 - Math.pow(1 - shown, 3);
      pieces.forEach((p, i) => {
        const on = i === cur;
        if (!on) { p.holder.visible = false; return; }
        p.holder.visible = true;
        p.holder.position.y = -2.2 * (1 - ease) + 0.35 + Math.sin(t * 0.9) * 0.08;
        p.holder.rotation.y = (1 - ease) * Math.PI * 1.5 + t * 0.25 + local * 1.2;
        p.holder.scale.setScalar(0.72 * (0.4 + 0.6 * ease));
        p.t.update(t, dt, clamp(local, 0, 1), vel);
      });
      table.rotation.y = t * 0.25;
      const pulse = 1 + flash * 1.8 + Math.sin(t * 1.7) * 0.06;
      glowMat.uniforms.uI.value = pulse * w;
      cone.material.uniforms.uT.value = t; cone.material.uniforms.uI.value = w * (1 + flash);
      pool.material.uniforms.uI.value = w * (1 + flash * 0.8);
      spot.intensity = 30 * w * (1 + flash * 0.6);
    }
  };
}
