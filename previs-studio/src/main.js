import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

// Convert Blender (X, Y, Z-up) coordinates to Three.js (X, Y-up, Z)
function b2t([x, y, z]) {
  return new THREE.Vector3(x, z, -y);
}

// Convert 35mm full-frame focal length to vertical FOV for 16:9
function lensToVFoV(lensMm) {
  const sensorHeightMm = 20.25; // 36mm width at 16:9
  return THREE.MathUtils.radToDeg(2 * Math.atan(sensorHeightMm / (2 * lensMm)));
}

async function boot() {
  const res = await fetch('/beats.json');
  const data = await res.json();

  const host = document.getElementById('canvas-host');
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  host.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x04060a);
  scene.fog = new THREE.FogExp2(0x05080f, 0.065);

  const camera = new THREE.PerspectiveCamera(35, 16 / 9, 0.05, 80);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.enabled = false;

  // --- Environment (BG_1 Ops Deck + BG_2 Airlock Window) ---
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(14, 14),
    new THREE.MeshStandardMaterial({ color: 0x12161d, roughness: 0.72, metalness: 0.55 })
  );
  floor.rotation.x = -Math.PI / 2;
  scene.add(floor);

  const grid = new THREE.GridHelper(14, 28, 0x1e3a5f, 0x121b28);
  grid.position.y = 0.005;
  scene.add(grid);

  const wallMat = new THREE.MeshStandardMaterial({ color: 0x0b0f16, roughness: 0.8, metalness: 0.4 });
  [-3.4, 3.4].forEach((x) => {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(0.25, 3.4, 10), wallMat);
    wall.position.copy(b2t([x, 0, 1.7]));
    scene.add(wall);
  });

  const ceil = new THREE.Mesh(new THREE.BoxGeometry(7.0, 0.2, 10), wallMat);
  ceil.position.copy(b2t([0, 0, 3.3]));
  scene.add(ceil);

  // Airlock Window Frames
  const frameTop = new THREE.Mesh(new THREE.BoxGeometry(6.8, 0.5, 0.35), wallMat);
  frameTop.position.copy(b2t([0, 4.2, 2.95]));
  scene.add(frameTop);

  const frameBot = new THREE.Mesh(new THREE.BoxGeometry(6.8, 0.9, 0.35), wallMat);
  frameBot.position.copy(b2t([0, 4.2, 0.45]));
  scene.add(frameBot);

  // Giant Earth horizon outside Airlock
  const earth = new THREE.Mesh(
    new THREE.SphereGeometry(7.5, 40, 24),
    new THREE.MeshStandardMaterial({
      color: 0x1c5ea8,
      emissive: 0x0e3a78,
      emissiveIntensity: 1.4,
      roughness: 0.65,
    })
  );
  earth.position.copy(b2t([0, 14.5, -5.2]));
  scene.add(earth);

  // Starfield outside Airlock
  const starPos = [];
  for (let i = 0; i < 400; i++) {
    starPos.push((Math.random() - 0.5) * 40, Math.random() * 14 - 2, -10 - Math.random() * 25);
  }
  const starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
  scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xdbeafe, size: 0.08 })));

  // --- Props (OBJ_1..OBJ_4) ---
  const consoleMesh = new THREE.Mesh(
    new THREE.BoxGeometry(1.6, 1.0, 0.75),
    new THREE.MeshStandardMaterial({ color: 0x1e2530, roughness: 0.5, metalness: 0.7 })
  );
  consoleMesh.position.copy(b2t([0, 1.35, 0.5]));
  scene.add(consoleMesh);

  const screenMat = new THREE.MeshStandardMaterial({
    color: 0xe62e3d,
    emissive: 0xff1f34,
    emissiveIntensity: 2.2,
  });
  const screenMesh = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.24, 0.08), screenMat);
  screenMesh.position.copy(b2t([0, 1.32, 1.05]));
  scene.add(screenMesh);

  const coreMat = new THREE.MeshStandardMaterial({
    color: 0x22d3ee,
    emissive: 0x00e5ff,
    emissiveIntensity: 2.8,
    roughness: 0.2,
  });
  const dataCore = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.28, 6), coreMat);
  dataCore.position.copy(b2t([0, 1.1, 1.14]));
  scene.add(dataCore);

  const visor = new THREE.Mesh(
    new THREE.SphereGeometry(0.16, 18, 12),
    new THREE.MeshStandardMaterial({ color: 0xb58932, roughness: 0.25, metalness: 0.85 })
  );
  visor.position.copy(b2t([-1.25, 1.55, 1.15]));
  scene.add(visor);

  const keycard = new THREE.Mesh(
    new THREE.BoxGeometry(0.08, 0.02, 0.14),
    new THREE.MeshStandardMaterial({ color: 0xff2233, emissive: 0xff1122, emissiveIntensity: 1.8 })
  );
  keycard.position.copy(b2t([0.25, 1.25, 1.02]));
  scene.add(keycard);

  // --- Jointless Capsule Proxies (Elena & Marcus) ---
  function makeCapsule(height, radius, color) {
    const grp = new THREE.Group();
    const len = Math.max(0.2, height - 2 * radius);
    const mesh = new THREE.Mesh(
      new THREE.CapsuleGeometry(radius, len, 8, 16),
      new THREE.MeshStandardMaterial({ color, roughness: 0.45, metalness: 0.25 })
    );
    mesh.position.y = height / 2;
    grp.add(mesh);
    return grp;
  }

  const elena = makeCapsule(1.7, 0.22, 0xcbd5e1);
  const marcus = makeCapsule(1.84, 0.24, 0x3b485e);
  scene.add(elena, marcus);

  // Marcus internal chest 0-Hz crimson glow (visible during B16-B17 Silence Drop)
  const marcusChestLight = new THREE.PointLight(0xff1122, 0.0, 4.5);
  marcusChestLight.position.set(0, 1.38, -0.22);
  marcus.add(marcusChestLight);

  // --- High-Contrast SF Lighting ---
  const ambient = new THREE.AmbientLight(0x1b263b, 0.35);
  scene.add(ambient);

  const cyanLight = new THREE.PointLight(0x22d3ee, 4.5, 9.0);
  cyanLight.position.copy(b2t([0, 1.15, 1.35]));
  scene.add(cyanLight);

  const crimsonLight = new THREE.PointLight(0xff1e2d, 5.5, 11.0);
  crimsonLight.position.copy(b2t([-1.6, 0.4, 2.7]));
  scene.add(crimsonLight);

  const earthRim = new THREE.DirectionalLight(0x60a5fa, 2.2);
  earthRim.position.copy(b2t([0, 8.0, 2.5]));
  scene.add(earthRim);

  // --- UI & Timeline ---
  const elPlay = document.getElementById('btn-play');
  const elReset = document.getElementById('btn-reset');
  const elOrbit = document.getElementById('btn-orbit');
  const elTimecode = document.getElementById('timecode');
  const elScrubber = document.getElementById('scrubber');
  const elStrip = document.getElementById('beat-strip');
  const hudBeat = document.getElementById('hud-beat');
  const hudLens = document.getElementById('hud-lens');
  const hudTrans = document.getElementById('hud-trans');
  const hudMood = document.getElementById('hud-mood');
  const hudDialogue = document.getElementById('hud-dialogue');
  const infoCam = document.getElementById('info-camera');
  const infoEmo = document.getElementById('info-emotion');
  const infoLoc = document.getElementById('info-loc');

  const beatButtons = data.beats.map((b) => {
    const btn = document.createElement('button');
    btn.className = 'beat-btn';
    btn.dataset.phase = b.phase;
    btn.dataset.id = b.id;
    btn.style.flexGrow = String((b.end_s - b.start_s).toFixed(2));
    btn.innerHTML = `<span>${b.id}</span><small>${(b.end_s - b.start_s).toFixed(1)}s</small>`;
    btn.addEventListener('click', () => {
      currentTime = b.start_s + 0.01;
      playing = false;
      elPlay.textContent = 'Play';
      syncScene(currentTime);
    });
    elStrip.appendChild(btn);
    return btn;
  });

  let playing = false;
  let freeOrbit = false;
  let currentTime = 0.0;
  let lastPerf = performance.now();

  elPlay.addEventListener('click', () => {
    playing = !playing;
    elPlay.textContent = playing ? 'Pause' : 'Play';
    lastPerf = performance.now();
  });

  elReset.addEventListener('click', () => {
    currentTime = 0.0;
    playing = false;
    elPlay.textContent = 'Play';
    syncScene(currentTime);
  });

  elOrbit.addEventListener('click', () => {
    freeOrbit = !freeOrbit;
    controls.enabled = freeOrbit;
    elOrbit.textContent = freeOrbit ? 'Cam: Free Orbit' : 'Cam: Director';
  });

  elScrubber.addEventListener('input', (e) => {
    currentTime = parseFloat(e.target.value);
    playing = false;
    elPlay.textContent = 'Play';
    syncScene(currentTime);
  });

  function findBeat(t) {
    for (const b of data.beats) {
      if (t >= b.start_s && t < b.end_s) return b;
    }
    return data.beats[data.beats.length - 1];
  }

  function syncScene(t) {
    const beat = findBeat(t);
    const localT = THREE.MathUtils.clamp((t - beat.start_s) / Math.max(0.01, beat.end_s - beat.start_s), 0, 1);
    const frame = Math.min(data.total_frames - 1, Math.floor(t * data.fps));

    // Character capsule positions (stepped per beat)
    elena.position.copy(b2t(beat.elena_pos));
    marcus.position.copy(b2t(beat.marcus_pos));

    // Lighting & Strobe mood simulation
    const strobeHz = beat.strobe_hz || 0;
    if (strobeHz > 0) {
      const pulse = Math.sin(t * strobeHz * Math.PI * 2) > 0 ? 1.0 : 0.08;
      crimsonLight.intensity = 10.5 * pulse;
      screenMat.emissiveIntensity = 3.2 * pulse;
    } else if (beat.light_mood === 'silence_chest_glow' || beat.light_mood === 'cosmic_hold') {
      crimsonLight.intensity = 0.2;
      cyanLight.intensity = 0.8;
      const chestPulse = 0.65 + 0.35 * Math.sin(t * 2.4);
      marcusChestLight.intensity = 9.0 * chestPulse;
    } else {
      crimsonLight.intensity = beat.light_mood.includes('crimson') ? 5.5 : 1.5;
      cyanLight.intensity = beat.light_mood.includes('cyan') ? 7.5 : 3.5;
      marcusChestLight.intensity = 0.0;
      screenMat.emissiveIntensity = 2.0;
    }

    // Rotate Data Core faster during Climax Rush
    dataCore.rotation.y = t * (beat.phase === 'Climax Rush' ? 9.0 : 1.8);

    // Director Camera Choreography
    if (!freeOrbit) {
      const noteLower = beat.camera_note.toLowerCase();
      const isHandheld = ['handheld', 'whip', 'shake', 'glitch', 'crash'].some((k) => noteLower.includes(k));
      const isDeadStill = noteLower.includes('dead-still');

      let eased = localT * localT * (3 - 2 * localT);
      if (noteLower.includes('crash') || noteLower.includes('whip')) eased = 1 - Math.pow(1 - localT, 3);
      if (isDeadStill) eased = localT;

      const pos = b2t(beat.cam_start).lerp(b2t(beat.cam_end), eased);
      const look = b2t(beat.look_start).lerp(b2t(beat.look_end), eased);

      if (isHandheld && !isDeadStill) {
        const amp = noteLower.includes('shake') || noteLower.includes('whip') ? 0.045 : 0.018;
        pos.x += Math.sin(frame * 0.65) * amp;
        pos.y += Math.sin(frame * 0.91) * amp;
        pos.z += Math.cos(frame * 0.42) * amp * 0.5;
      }

      camera.fov = lensToVFoV(beat.lens_mm);
      camera.updateProjectionMatrix();
      camera.position.copy(pos);
      camera.lookAt(look);
      controls.target.copy(look);
    }

    // Update HUD & Inspector
    elScrubber.value = t.toFixed(2);
    elTimecode.textContent = `${t.toFixed(2).padStart(5, '0')}s / 45.00s · f${String(frame).padStart(4, '0')}`;
    hudBeat.textContent = `${beat.id} · ${beat.phase}`;
    hudLens.textContent = `${beat.lens_mm}mm`;
    hudTrans.textContent = beat.transition;
    hudMood.textContent = beat.light_mood;
    infoCam.textContent = beat.camera_note;
    infoEmo.textContent = beat.emotion_cue;
    infoLoc.textContent = `${beat.location} · strobe=${strobeHz}Hz`;

    if (beat.dialogue) {
      hudDialogue.textContent = beat.dialogue;
      hudDialogue.classList.remove('hidden');
    } else {
      hudDialogue.classList.add('hidden');
    }

    beatButtons.forEach((btn) => btn.classList.toggle('active', btn.dataset.id === beat.id));
  }

  function resize() {
    const w = host.clientWidth || 1280;
    const h = host.clientHeight || 720;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);
  resize();
  syncScene(0.0);

  // Expose QA hook for Playwright automated visual inspection
  window.__PREVIS__ = {
    seek(sec) {
      playing = false;
      elPlay.textContent = 'Play';
      currentTime = THREE.MathUtils.clamp(sec, 0, data.duration_s - 0.01);
      syncScene(currentTime);
      renderer.render(scene, camera);
      return findBeat(currentTime).id;
    },
    getBeatCount: () => data.beats.length,
  };

  function animate(now) {
    requestAnimationFrame(animate);
    const dt = Math.min(0.1, (now - lastPerf) / 1000);
    lastPerf = now;
    if (playing) {
      currentTime += dt;
      if (currentTime >= data.duration_s) currentTime = 0.0;
      syncScene(currentTime);
    }
    if (freeOrbit) controls.update();
    renderer.render(scene, camera);
  }
  requestAnimationFrame(animate);
}

boot().catch((err) => {
  console.error('Previs Studio boot error:', err);
});

