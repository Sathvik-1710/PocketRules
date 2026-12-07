// Unified 3D renderer: decoupled from grocery store; supports locked presets + @story lights/lamps/shafts + acronym-safe captions.
import '@fontsource/archivo-black/400.css';
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, Audio, staticFile, delayRender, continueRender, getInputProps} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {EffectComposer} from '@react-three/postprocessing';
import {BlendFunction, BloomEffect, NoiseEffect, ToneMappingEffect, ToneMappingMode} from 'postprocessing';
import * as THREE from 'three';
import {InkPass, GradeEffect, GradeParams, LensBlur} from '../look/ink';
import {LOOK_LIGHT, LOOK_FOG, LOOK_CHAR_TINT, LOOK_HALO, LOOK_GRADE, LOOK_BLACK, LOOK_BLOOM, LOOK_NOISE, LOOK_DOF, LOOK_BG, LOOK_PREM, LOOK_COLOUR, todAt, X, XV} from '../look/look';
import {presetAt, type LightingPreset, type StoryLightSpec} from '../look/presets';
import {AOPass, PREM, ColourEffect} from '../look/premium';
import {TOTAL, shotAt, type V3, warp} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, applyCam, flashAt, Cam} from '../camera/camera';
import {Character, setCharTint} from '../chars/rig';
import {setFaceLight, sunOffset} from '../chars/faceLight';
import * as TimelineMod from '@story/timeline';
import * as StoryLook from '@story/look';
import {ProgressBadge, type ProgressBadgeItem} from './ProgressBadge';
import {AUDIO, SetBefore, SetAfter, useSetData} from '@story/set';

export {TOTAL};
const plane = new THREE.PlaneGeometry(1, 1);

const WORDS = TimelineMod.WORDS;
const CAPS = TimelineMod.CAPS;
const STORY_BADGES: ProgressBadgeItem[] = ((TimelineMod as any).BADGES as ProgressBadgeItem[] | undefined) ?? [];
const HIGHLIGHT_WORDS: Set<string> = new Set(
  (((TimelineMod as any).HIGHLIGHT_WORDS as string[] | undefined) ?? []).map((w) => w.toLowerCase())
);
const KNOWN_ACRONYMS = new Set(['IRS', 'APR', 'USD', 'GDP', 'CEO', '401K', 'IRA', 'SSN', 'LLC', 'SEC', 'FED']);

const STORY_MOOD: (f: number) => number = (StoryLook as any).MOOD ?? (() => 0);
const STORY_INTERIOR = (StoryLook as any).INTERIOR as
  | {shots: string[]; centre: [number, number]; pool: V3; lamp: V3; lampPt: V3; cool: V3; warm: V3}
  | undefined;
const STORY_LAMPS: V3[] = (StoryLook as any).LAMPS ?? [];
const STORY_SHAFTS: ([number, number] | V3)[] = (StoryLook as any).SHAFTS ?? [];
const STORY_LIGHTS: StoryLightSpec[] = (StoryLook as any).LIGHTS ?? [];
const STORY_PRESET = (StoryLook as any).PRESET_AT ?? (StoryLook as any).PRESET;

// <CAM>
const Rig: React.FC<{c: Cam}> = ({c}) => {
  const {camera} = useThree();
  applyCam(camera as THREE.PerspectiveCamera, c);
  return null;
};
// </CAM>

const col = (h: string) => new THREE.Color(h);
const mix = (a: string, b: string, k: number) => col(a).lerp(col(b), k);

const glowTex = (() => {
  if (typeof document === 'undefined') return null as any;
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 128, 128);
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 50); // <= 0.80 * halfSize so alpha=0 well inside quad edges
  r.addColorStop(0, 'rgba(255,255,255,1)');
  r.addColorStop(0.35, 'rgba(255,255,255,0.42)');
  r.addColorStop(0.75, 'rgba(255,255,255,0.06)');
  r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
})();

const shaftTex = (() => {
  if (typeof document === 'undefined') return null as any;
  const c = document.createElement('canvas'); c.width = 64; c.height = 256;
  const g = c.getContext('2d')!;
  const v = g.createLinearGradient(0, 0, 0, 256);
  v.addColorStop(0, 'rgba(255,255,255,0.9)'); v.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = v; g.fillRect(0, 0, 64, 256);
  g.globalCompositeOperation = 'destination-in';
  const h = g.createLinearGradient(0, 0, 64, 0);
  h.addColorStop(0, 'rgba(0,0,0,0)'); h.addColorStop(0.5, 'rgba(0,0,0,1)'); h.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = h; g.fillRect(0, 0, 64, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
})();

const Lights: React.FC<{f: number; extra: string[]; at: THREE.Vector3; preset: LightingPreset | null}> = ({f, extra, at, preset}) => {
  const k = STORY_MOOD(f);
  const spotT = useMemo(() => new THREE.Object3D(), []);
  const keyT = useMemo(() => new THREE.Object3D(), []);
  const poolT = useMemo(() => new THREE.Object3D(), []);

  const sh = shotAt(f);
  const wk = !!STORY_INTERIOR && STORY_INTERIOR.shots.includes(sh.name);
  const ox = wk ? STORY_INTERIOR!.centre[0] : Math.max(-45, Math.min(45, at.x));
  // Unclamped exterior Z shadow anchor so shadows follow subject across any bespoke set coordinates
  const oz = wk ? STORY_INTERIOR!.centre[1] : Math.max(-45, Math.min(45, at.z));
  const sw = extra.includes('sunsweep') ? (sh.t - 0.5) * 2 : 0;

  const P = LOOK_PREM;
  const IN = wk && !preset ? P.interior : null;
  keyT.position.set(ox, 0, oz);
  poolT.position.set(...(IN && STORY_INTERIOR ? STORY_INTERIOR.pool : [ox, 0, oz]) as V3);

  const L0 = preset
    ? {
        sun: preset.sun.color, sunI: preset.sun.intensity, sunOff: preset.sun.off,
        skyFill: preset.hemi.sky, groundFill: preset.hemi.ground, hemiI: preset.hemi.intensity,
        amb: preset.amb.color, ambI: preset.amb.intensity,
        rim: preset.rim.color, rimI: preset.rim.intensity,
        bounce: preset.bounce.color, bounceI: preset.bounce.intensity,
        shadowRadius: preset.sun.shadowRadius,
      }
    : LOOK_LIGHT[todAt(f)];

  const L = {...L0, hemiI: L0.hemiI * XV('fill', 1), ambI: L0.ambI * XV('fill', 1), sunI: L0.sunI * XV('sun', 1)};
  {
    const ev = XV('ev', 1);
    L.sunI *= ev; L.hemiI *= ev; L.ambI *= ev; L.rimI *= ev; L.bounceI *= ev;
  }
  if (IN) { L.sunI *= IN.sun; L.hemiI *= IN.sky; L.ambI *= IN.amb; L.rimI *= IN.rim; }

  const SH = P.shadow.extent, SM = P.shadow.mapSize;
  const sunD = sunOffset(L.sunOff, sw);
  PREM.premSunDir.value.copy(sunD).normalize();
  const sd = PREM.premSunDir.value;
  const sunP: V3 = P.shadow.dist > 0
    ? [ox + sd.x * P.shadow.dist, sd.y * P.shadow.dist, oz + sd.z * P.shadow.dist]
    : [ox + sunD.x, sunD.y, oz + sunD.z];
  const effK = preset ? 0 : k;
  const sun = mix(L.sun, '#6d86e8', effK), amb = mix(L.amb, '#4a62c8', effK);
  const spot = extra.includes('spot') || extra.includes('spot2');
  spotT.position.set(...(extra.includes('spot2') ? [ox + 1.2, 0, oz] as V3 : [ox, 0, oz] as V3));

  return (<>
    <primitive object={spotT} /><primitive object={keyT} /><primitive object={poolT} />
    <ambientLight intensity={L.ambI + 0.3 * effK} color={amb} />
    <hemisphereLight args={[mix(L.skyFill, '#4a62c0', effK), mix(L.groundFill, '#141c40', effK), L.hemiI + 0.1 * effK]} />
    <directionalLight position={sunP} target={keyT} intensity={Math.max(0.4, L.sunI - 1.8 * effK)} color={sun} castShadow shadow-mapSize={[SM, SM]}
      shadow-camera-left={-SH} shadow-camera-right={SH} shadow-camera-top={SH} shadow-camera-bottom={-SH}
      shadow-camera-near={1} shadow-camera-far={P.shadow.far} shadow-bias={-0.0004} shadow-normalBias={0.03} shadow-radius={L.shadowRadius} />
    <directionalLight position={[ox - 4, 4, oz - 9]} intensity={L.rimI + 0.35 * effK} color={mix(L.rim, '#7fa0ff', effK)} />
    <directionalLight position={[0, -2, 6]} intensity={L.bounceI * (1 - effK)} color={L.bounce} />
    {spot && <spotLight position={[ox + 0.3, 3.4, oz + 0.4]} target={spotT} angle={0.38} penumbra={0.9} intensity={60} color={'#d8cab0'} castShadow shadow-bias={-0.0004} />}

    {/* Optional @story/look practical lights (zero phantom lights on bespoke episodes that don't declare them) */}
    {STORY_LIGHTS.map((sl, idx) => {
      if (sl.minMood !== undefined && k < sl.minMood) return null;
      if (sl.maxMood !== undefined && k > sl.maxMood) return null;
      if (sl.kind === 'spot') {
        return <spotLight key={'sl' + idx} position={sl.pos} target={poolT} angle={sl.angle ?? 0.62} penumbra={sl.penumbra ?? 1} decay={sl.decay ?? 1.6} distance={sl.distance ?? 9} intensity={sl.intensity ?? 18} color={sl.color ?? '#d8b482'} />;
      }
      return <pointLight key={'sl' + idx} position={sl.pos} intensity={sl.intensity ?? 4} distance={sl.distance ?? 8} decay={sl.decay ?? 1.6} color={sl.color ?? '#d4bc94'} />;
    })}

    {wk && STORY_INTERIOR && !IN && <pointLight position={STORY_INTERIOR.warm} intensity={12} distance={9} decay={1.4} color={'#d8bc8e'} />}
    {IN && STORY_INTERIOR && <spotLight position={STORY_INTERIOR.lamp} target={poolT} angle={0.95} penumbra={0.85} intensity={IN.lamp} distance={8} decay={1.5} color={'#d4b482'} castShadow shadow-bias={-0.0004} shadow-radius={4} />}
    {IN && STORY_INTERIOR && <pointLight position={STORY_INTERIOR.lampPt} intensity={4} distance={5} decay={1.6} color={'#d4b482'} />}
    {IN && STORY_INTERIOR && IN.cool > 0 && <pointLight position={STORY_INTERIOR.cool} intensity={IN.cool} distance={8} decay={1.4} color={'#7e96d4'} />}
  </>);
};

// ---------- fx: contact shadows, character halos, optional @story lamps & shafts ----------
const addMat = (c: string, o: number, map: THREE.Texture) =>
  new THREE.MeshBasicMaterial({color: c, map, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false});

const FX: React.FC<{f: number; people: {p: V3}[]; carts: {p: V3}[]; cam: THREE.Vector3; preset: LightingPreset | null}> = ({f, people, carts, cam, preset}) => {
  const k = STORY_MOOD(f);
  const mats = useMemo(() => ({
    contact: new THREE.MeshBasicMaterial({color: '#0a0818', map: glowTex, transparent: true, opacity: 0.6, depthWrite: false, fog: false}),
    halo: addMat('#d8d8d8', 0.2, glowTex),
    lamp: addMat('#d8d8d8', 0.65, glowTex),
    shaft: addMat('#d8d8d8', 0.1, shaftTex),
  }), []);
  const H = preset ? preset.halo : LOOK_HALO[todAt(f)];
  mats.halo.color.set(preset ? H.color : mix(H.color, '#7f9cff', k));
  mats.halo.opacity = H.opacity + (preset ? 0 : 0.1 * k);
  mats.lamp.color.set(mix('#d8b882', '#d49a5c', k));
  mats.lamp.opacity = 0.45 + 0.15 * k;
  mats.shaft.color.set(mix('#d4bc92', '#6f8cff', k));
  mats.shaft.opacity = 0.10 * (1 - (preset ? 0 : k));
  mats.contact.opacity = 0.55 + (preset ? 0 : 0.1 * k);
  const ry = (p: V3) => Math.atan2(cam.x - p[0], cam.z - p[2]);

  return (<>
    {carts.map((c, i) => <mesh key={'c' + i} geometry={plane} material={mats.contact} rotation={[-Math.PI / 2, 0, 0]} position={[c.p[0], 0.008, c.p[2]]} scale={[1.0, 0.7, 1]} renderOrder={1} />)}
    {people.map((p, i) => <group key={'p' + i}>
      <mesh geometry={plane} material={mats.contact} rotation={[-Math.PI / 2, 0, 0]} position={[p.p[0], 0.009, p.p[2]]} scale={[0.95, 0.55, 1]} renderOrder={1} />
      <mesh geometry={plane} material={mats.halo} rotation={[0, ry(p.p), 0]} position={[p.p[0] - Math.sin(ry(p.p)) * 0.12, 0.95, p.p[2] - Math.cos(ry(p.p)) * 0.12]} scale={[1.7, 2.3, 1]} renderOrder={-1} />
    </group>)}
    {STORY_LAMPS.map((l, i) => <mesh key={'l' + i} geometry={plane} material={mats.lamp} position={[l[0], l[1] - 0.12, l[2] + 0.2]} rotation={[0, ry(l), 0]} scale={1.3} />)}
    {STORY_SHAFTS.map((s, i) => {
      const sx = s[0], sy = s.length === 3 ? s[1] : 1.8, sz = s.length === 3 ? s[2] : s[1];
      return <mesh key={'s' + i} geometry={plane} material={mats.shaft} position={[sx, sy, sz]} rotation={[0, 0.5, 0.28]} scale={[0.9, 4, 1]} />;
    })}
  </>);
};

// ---------- post ----------
const GRADE_NIGHT: GradeParams = {ky: [0.02, 0.1, 0.25, 0.5, 0.78, 0.93, 1], sat: [1.1, 1.0, 0.85], tintS: [0.05, -0.02], tintM: [0.045, -0.02], tintH: [0.015, 0.0], vig: [0.42, 0.36]};
const _sv = new THREE.Vector3();

const Post: React.FC<{k: number; focus: number; cInf: number; tod: ReturnType<typeof todAt>; anchor: THREE.Vector3; preset: LightingPreset | null}> = ({k, focus, cInf, tod, anchor, preset}) => {
  const {camera, scene} = useThree();
  const fx = useMemo(() => {
    const b = new BloomEffect({blendFunction: BlendFunction.ADD, intensity: LOOK_BLOOM.intensity, luminanceThreshold: LOOK_BLOOM.threshold, luminanceSmoothing: LOOK_BLOOM.smoothing, mipmapBlur: true, levels: 6, radius: LOOK_BLOOM.radius});
    const g = new GradeEffect(LOOK_GRADE.day, 1); g.black = LOOK_BLACK;
    const n = new NoiseEffect({blendFunction: BlendFunction.OVERLAY, premultiply: true}); n.blendMode.opacity.value = LOOK_NOISE;
    const tm = X('agx') ? ToneMappingMode.AGX : X('aces') ? ToneMappingMode.ACES_FILMIC : X('reinhard') ? ToneMappingMode.REINHARD2 : ToneMappingMode.NEUTRAL;
    const A = LOOK_PREM.ao, ao = new AOPass(camera as THREE.PerspectiveCamera, {radius: XV('aor', A.radius), strength: XV('ao', A.strength), bias: 0.004, color: A.color, scale: A.scale, gain: XV('aog', A.gain)});
    const cv = LOOK_COLOUR ? new ColourEffect(LOOK_COLOUR.day) : null;
    return {ao, ink: new InkPass(scene, camera as THREE.PerspectiveCamera), bloom: b, tone: new ToneMappingEffect({mode: tm}), grade: g, noise: n, lens: new LensBlur({maxCoC: 18, nearScale: 1.1}), cv};
  }, [camera, scene]);

  fx.lens.focus = Math.max(0.3, focus); fx.lens.cInf = cInf * LOOK_DOF.cInfScale; fx.lens.farDim = 0.08;
  {
    const G = preset ? preset.grade : LOOK_GRADE[tod];
    fx.grade.set({...G, sat: [G.sat[0], G.sat[1], XV('hsat', G.sat[2])]}, GRADE_NIGHT, preset ? 0 : k);
  }
  fx.bloom.intensity = (preset ? preset.bloomIntensity : LOOK_BLOOM.intensity) + (preset ? 0 : 0.25 * k);

  const P = LOOK_PREM;
  PREM.premCookie.value.x = XV('cookie', P.cookie.strength); PREM.premCookie.value.y = XV('ck', P.cookie.tile); PREM.premMacro.value.x = XV('macro', P.macro); PREM.premMacro.value.w = XV('macroh', P.macroGround); PREM.premGround.value.x = XV('ground', P.ground);
  fx.ao.enabledAO = XV('ao', P.ao.strength) > 0; fx.ao.debug = XV('aodbg', 0);
  { camera.updateMatrixWorld(); _sv.copy(anchor).project(camera); }
  fx.ao.set({subj: new THREE.Vector2(_sv.x * 0.5 + 0.5, _sv.y * 0.5 + 0.5), pool: [XV('pool', P.pool.gain), XV('edge', P.pool.edge), XV('poolr', P.pool.radius)], fg: [XV('fg', 0), 0.35, 0.85], focus});
  fx.bloom.luminanceMaterial.threshold = XV('bt', preset ? preset.bloomThreshold : LOOK_BLOOM.threshold);
  fx.bloom.intensity *= XV('bi', 1);
  fx.ink.set(P.ink);
  if (fx.cv && LOOK_COLOUR) fx.cv.set(LOOK_COLOUR[tod]);
  if (X('nograde')) fx.grade.amount = 0; if (X('nolens')) fx.lens.cInf = 0; if (X('nonoise')) fx.noise.blendMode.opacity.value = 0; if (X('nobloom')) fx.bloom.intensity = 0;
  useEffect(() => () => { fx.ink.dispose(); fx.lens.dispose(); fx.ao.dispose(); }, [fx]);

  return useMemo(() => (
    <EffectComposer multisampling={4}>
      <primitive object={fx.ao} dispose={null} /><primitive object={fx.bloom} dispose={null} />{!X('noink') && <primitive object={fx.ink} dispose={null} />}
      <primitive object={fx.lens.pre} dispose={null} /><primitive object={fx.lens.main} dispose={null} />
      {!X('notone') && <primitive object={fx.tone} dispose={null} />}{fx.cv && !X('nocolour') && <primitive object={fx.cv} dispose={null} />}<primitive object={fx.grade} dispose={null} /><primitive object={fx.noise} dispose={null} />
    </EffectComposer>), [fx]);
};

// ---------- captions: preserves known acronyms & uppercase script tokens; highlights numbers/$,%,§ + HIGHLIGHT_WORDS ----------
function formatCaptionWord(rawWord: string): string {
  const clean = rawWord.replace(/["\u201d\u201c]/g, '');
  const stripped = clean.replace(/[^A-Za-z0-9]/g, '');
  if (!stripped) return clean;
  if (KNOWN_ACRONYMS.has(stripped.toUpperCase())) return clean.toUpperCase();
  if (stripped === stripped.toUpperCase() && /[A-Z]{2,}/.test(stripped)) return clean;
  return clean.toLowerCase();
}

const Caption: React.FC<{f: number; width: number; height: number}> = ({f, width, height}) => {
  const t = f / 30; let ci = -1;
  for (let i = 0; i < CAPS.length; i++) if (WORDS[CAPS[i][0]][1] <= t) ci = i;
  if (ci < 0) return null;
  const [a, b] = CAPS[ci], end = WORDS[b][2] + 0.22, next = CAPS[ci + 1] ? WORDS[CAPS[ci + 1][0]][1] : 1e9;
  if (t > Math.min(end, next)) return null;
  const items = WORDS.slice(a, b + 1).map((w) => ({
    text: formatCaptionWord(w[0]),
    s: w[1],
    e: w[2],
  }));
  const numOrSym = /[\d%$§]/;
  const k = width / 1080;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: height * 0.703, transform: 'translateY(-50%)', textAlign: 'center',
      fontFamily: '"Archivo Black", Impact, sans-serif', fontSize: 74 * k, lineHeight: 1.1, color: '#fff', letterSpacing: 0.5 * k,
      WebkitTextStroke: `${13 * k}px #000`, paintOrder: 'stroke fill', textShadow: `0 ${6 * k}px ${14 * k}px rgba(0,0,0,.85)`, padding: `0 ${50 * k}px`}}>
      {items.map((w, i) => {
        const active = t >= w.s - 0.02 && t <= w.e + 0.05;
        const bare = w.text.replace(/[^A-Za-z0-9$%§-]/g, '').toLowerCase();
        const glow = active || numOrSym.test(w.text) || HIGHLIGHT_WORDS.has(bare);
        return (
          <span key={i} style={{color: glow ? '#FFD84D' : '#fff', display: 'inline-block', transform: active ? 'scale(1.06)' : 'none', marginLeft: i > 0 ? 28 * k : 0}}>
            {w.text}
          </span>
        );
      })}
    </div>
  );
};

// ---------- main ----------
const fontsReady = typeof document !== 'undefined' ? document.fonts.load('400 80px "Archivo Black"').then(() => document.fonts.ready) : Promise.resolve();

export const Video: React.FC = () => {
  const f = useCurrentFrame(), {width, height} = useVideoConfig();
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => { fontsReady.then(() => { setReady(true); continueRender(h); }); }, [h]);
  if (!ready) return null;
  return <Inner f={warp(f / 30) * 30} rt={f / 30} width={width} height={height} />;
};

const Inner: React.FC<{f: number; rt: number; width: number; height: number}> = ({f, rt, width, height}) => {
  const d = useSetData(), st = stage(f), cc = camAt(rt), cam = cc.p, k = STORY_MOOD(f), fl = flashAt(rt), vel = velocities(f, st);
  const sh = shotAt(f);
  const preset = presetAt(STORY_PRESET, sh.name);
  const tod = todAt(f);
  const FG = preset ? preset.fog : LOOK_FOG[tod];

  setCharTint(
    preset
      ? new THREE.Color(preset.charTint)
      : new THREE.Color(LOOK_CHAR_TINT[tod]).lerp(new THREE.Color('#a3aedb'), k)
  );
  {
    const sw = st.extra.includes('sunsweep') ? (sh.t - 0.5) * 2 : 0;
    const sunVec = preset ? preset.sun.off : LOOK_LIGHT[tod].sunOff;
    setFaceLight(tod, preset ? 0 : k, sunOffset(sunVec, sw));
  }

  const bg = preset ? new THREE.Color(preset.bg) : new THREE.Color(LOOK_BG[tod]).lerp(new THREE.Color('#1a2350'), k);
  const fogC = preset ? new THREE.Color(preset.fog.color) : new THREE.Color(FG.color).lerp(new THREE.Color('#1a2350'), k);
  const voice = (getInputProps() as any).voice !== false;

  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {voice && AUDIO.voice && <Audio src={staticFile(AUDIO.voice)} />}
      {AUDIO.bed && <Audio src={staticFile(AUDIO.bed)} />}
      <div style={{position: 'absolute', inset: 0, filter: cc.blur > 0.5 ? `blur(${cc.blur}px)` : undefined, transform: cc.blur > 0.5 ? `scale(${1 + cc.blur * 0.004})` : undefined}}>
      <ThreeCanvas width={width} height={height} shadows="percentage" gl={{antialias: false}} camera={{fov: 38, near: 0.05, far: 450}}>
        <color attach="background" args={[bg]} />
        {!X('nofog') && <fog attach="fog" args={[fogC, FG.near, FG.far]} />}
        <Rig c={cc} />
        <Lights f={f} extra={st.extra} at={cc.anchor} preset={preset} />
        <SetBefore d={d} f={f} st={st} cam={cam} vel={vel} tod={tod} />
        {st.people.map((p, i) => (!p.bg || Math.abs(p.p[0] - cam.x) < 32) && <Character key={i} c={p} f={f} cam={cam} vel={vel[i]} />)}
        <SetAfter d={d} f={f} st={st} cam={cam} vel={vel} tod={tod} />
        <FX f={f} people={st.people} carts={st.carts} cam={cam} preset={preset} />
        <Post k={k} focus={cc.focus} cInf={cc.cInf} tod={tod} anchor={cc.anchor} preset={preset} />
      </ThreeCanvas>
      </div>
      {fl > 0 && <AbsoluteFill style={{backgroundColor: '#fff', opacity: fl}} />}
      <Caption f={f} width={width} height={height} />
      <ProgressBadge f={f} width={width} height={height} badges={STORY_BADGES} />
    </AbsoluteFill>
  );
};
