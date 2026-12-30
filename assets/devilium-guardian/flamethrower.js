(() => {
  if (window.__deviliumGuardianInjected) return;
  window.__deviliumGuardianInjected = true;

  let activeHost = null;

  const QUOTES = [
    "Hodný démon ti právě zachránil čas (a kousek duše).",
    "Dirty flash. Dirty life — ale tahle karta už musela lehnout popelem.",
    "Trackery shořely první. Teď i tvoje prokrastinace.",
    "Senpai říkal, že máš jít dělat něco pořádného.",
    "Plamenomet má vždycky pravdu."
  ];

  function playFlameSound(durationSec) {
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const len = Math.floor(ctx.sampleRate * durationSec);
      const buf = ctx.createBuffer(1, len, ctx.sampleRate);
      const data = buf.getChannelData(0);
      let last = 0;
      for (let i = 0; i < len; i++) {
        const white = Math.random() * 2 - 1;
        last = (last + 0.08 * white) / 1.08;
        data[i] = (last * 2.4 + white * 0.25);
      }
      const src = ctx.createBufferSource();
      src.buffer = buf;

      const filter = ctx.createBiquadFilter();
      filter.type = "bandpass";
      filter.frequency.setValueAtTime(280, ctx.currentTime);
      filter.frequency.exponentialRampToValueAtTime(920, ctx.currentTime + 0.45);
      filter.frequency.exponentialRampToValueAtTime(420, ctx.currentTime + durationSec);
      filter.Q.value = 0.85;

      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.001, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.32, ctx.currentTime + 0.22);
      gain.gain.setValueAtTime(0.28, ctx.currentTime + durationSec - 0.55);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + durationSec);

      src.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);
      src.start();
    } catch {}
  }

  function demonSvg() {
    return `
    <svg viewBox="0 0 260 220" width="260" height="220" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="dglow" cx="50%" cy="50%" r="55%">
          <stop offset="0%" stop-color="#ff4d1a" stop-opacity="0.55"/>
          <stop offset="100%" stop-color="#af0000" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="armor" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#220000"/>
          <stop offset="100%" stop-color="#050000"/>
        </linearGradient>
        <linearGradient id="gun" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stop-color="#2b0a0a"/>
          <stop offset="70%" stop-color="#6e0d0d"/>
          <stop offset="100%" stop-color="#ff5500"/>
        </linearGradient>
      </defs>
      <circle cx="115" cy="110" r="95" fill="url(#dglow)"/>
      <!-- Good Demon golden halo -->
      <ellipse cx="98" cy="24" rx="28" ry="7" fill="none" stroke="#ffd84d" stroke-width="4" filter="drop-shadow(0 0 8px #ffb700)"/>
      <!-- Tattered cape -->
      <path d="M72 86 C36 105, 16 146, 12 184 L54 170 L64 196 L96 172 Z" fill="#8f0000" stroke="#ff3333" stroke-width="2"/>
      <!-- Legs -->
      <path d="M74 166 L58 206 L78 208 L92 172 Z" fill="#120000" stroke="#af0000" stroke-width="2"/>
      <path d="M104 168 L118 206 L138 204 L120 166 Z" fill="#120000" stroke="#af0000" stroke-width="2"/>
      <!-- Body -->
      <path d="M68 88 Q98 72 128 92 L124 170 Q96 180 68 168 Z" fill="url(#armor)" stroke="#df1a1a" stroke-width="2.5"/>
      <!-- Chest sigil -->
      <path d="M98 106 L110 124 L98 142 L86 124 Z" fill="none" stroke="#ff3333" stroke-width="2"/>
      <!-- Tail -->
      <path d="M66 154 Q26 150 22 122 Q20 108 32 108" fill="none" stroke="#df1a1a" stroke-width="5" stroke-linecap="round"/>
      <polygon points="36,108 26,99 24,116" fill="#ff3333"/>
      <!-- Head -->
      <path d="M70 68 Q68 38 98 36 Q128 38 128 68 Q126 90 98 92 Q72 90 70 68 Z" fill="#180000" stroke="#ff2a2a" stroke-width="2.5"/>
      <!-- Horns -->
      <path d="M74 44 Q58 20 76 16 Q80 30 86 38 Z" fill="#af0000" stroke="#ff5555" stroke-width="1.5"/>
      <path d="M122 44 Q138 20 120 16 Q116 30 110 38 Z" fill="#af0000" stroke="#ff5555" stroke-width="1.5"/>
      <!-- Glowing eyes -->
      <ellipse cx="90" cy="64" rx="7" ry="4" fill="#ffdd33" transform="rotate(-10 90 64)"/>
      <ellipse cx="114" cy="64" rx="7" ry="4" fill="#ffdd33" transform="rotate(10 114 64)"/>
      <!-- Cheeky grin -->
      <path d="M88 78 Q102 88 118 76" fill="none" stroke="#ff6644" stroke-width="2.5" stroke-linecap="round"/>
      <!-- Fuel tank on back -->
      <rect x="46" y="92" width="24" height="52" rx="10" fill="#4a0000" stroke="#ff4422" stroke-width="2"/>
      <rect x="52" y="102" width="12" height="28" rx="4" fill="#ff5500" opacity="0.8"/>
      <!-- Hose + Flamethrower -->
      <path d="M58 144 Q62 162 108 142" fill="none" stroke="#ff4422" stroke-width="4"/>
      <rect x="98" y="114" width="118" height="22" rx="6" fill="url(#gun)" stroke="#ff6633" stroke-width="2"/>
      <rect x="118" y="132" width="28" height="16" rx="4" fill="#200000" stroke="#af0000" stroke-width="1.5"/>
      <rect x="208" y="109" width="22" height="32" rx="4" fill="#2a0808" stroke="#ffaa00" stroke-width="2"/>
      <!-- Pilot flame -->
      <ellipse cx="236" cy="125" rx="10" ry="7" fill="#ffe04d"/>
      <ellipse cx="242" cy="125" rx="6" ry="4" fill="#ffffff"/>
    </svg>`;
  }

  function formatMin(sec) {
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function triggerBurn(opts) {
    if (activeHost) {
      activeHost.remove();
      activeHost = null;
    }
    const {
      domain = location.hostname || "demo.web",
      usedSec = 60,
      limitSec = 60,
      sound = true,
      autoClose = false,
      demo = false
    } = opts || {};

    const host = document.createElement("div");
    host.id = "devilium-guardian-host";
    host.style.cssText = "position:fixed;inset:0;z-index:2147483647;pointer-events:auto;";
    const shadow = host.attachShadow({ mode: "closed" });

    shadow.innerHTML = `
      <style>
        * { box-sizing: border-box; }
        .stage {
          position: fixed; inset: 0; overflow: hidden;
          font-family: Inter, "Segoe UI", system-ui, sans-serif;
          background: transparent;
        }
        .ash {
          position: absolute; inset: 0;
          background:
            radial-gradient(circle at 22% 52%, rgba(175,0,0,0.28), transparent 46%),
            linear-gradient(180deg, rgba(8,0,0,0.96), #000000);
          clip-path: inset(0 100% 0 0);
          box-shadow: inset 0 0 120px rgba(175,0,0,0.35);
        }
        .ember-edge {
          position: absolute; top: 0; bottom: 0; left: 0; width: 14px;
          background: linear-gradient(90deg, rgba(0,0,0,0.9), #ff4500, #ffe066, transparent);
          filter: blur(4px); opacity: 0; pointer-events: none;
        }
        canvas {
          position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none;
        }
        .demon {
          position: absolute; left: -290px; top: 50%;
          width: 260px; height: 220px; margin-top: -110px;
          pointer-events: none;
          filter: drop-shadow(0 0 28px rgba(255, 70, 0, 0.7));
          transform-origin: center;
        }
        .card-wrap {
          position: absolute; inset: 0;
          display: flex; align-items: center; justify-content: center;
          opacity: 0; pointer-events: none;
          transition: opacity 0.55s ease;
          padding: 20px;
        }
        .card-wrap.show { opacity: 1; pointer-events: auto; }
        .card {
          width: min(500px, 94vw);
          background: rgba(10, 0, 0, 0.88);
          backdrop-filter: blur(22px);
          border: 1.5px solid #af0000;
          border-radius: 20px;
          padding: 30px;
          text-align: center;
          color: #f8eeee;
          box-shadow: 0 0 60px rgba(175,0,0,0.52), 0 24px 64px rgba(0,0,0,0.95);
        }
        .badge {
          display: inline-block; padding: 5px 12px; border-radius: 999px;
          font-family: ui-monospace, monospace; font-size: 10.5px; letter-spacing: 0.14em;
          background: rgba(175,0,0,0.22); border: 1px solid #ff3333; color: #ff8c8c;
          margin-bottom: 14px;
        }
        h1 {
          margin: 0 0 10px; font-size: 28px; font-weight: 900; letter-spacing: 0.05em;
          color: #fff; text-shadow: 0 0 22px #af0000;
        }
        h1 span { color: #ff3b3b; }
        p { margin: 0 0 12px; color: #d8b5b5; font-size: 14px; line-height: 1.55; }
        .quote {
          margin: 14px 0 22px; font-family: ui-monospace, monospace;
          font-size: 11.5px; color: #ff7e7e; opacity: 0.9;
        }
        .btns { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
        button {
          height: 40px; padding: 0 18px; border-radius: 11px;
          font-weight: 700; font-size: 13px; cursor: pointer;
          border: 1px solid #af0000; background: #140000; color: #f8eeee;
          transition: all 0.15s ease;
        }
        button:hover { background: #2c0000; border-color: #ff3333; color: #fff; }
        button.primary {
          background: #af0000; border-color: #ff3333; color: #fff;
          box-shadow: 0 0 22px rgba(175,0,0,0.55);
        }
        button.primary:hover {
          background: #df1a1a; box-shadow: 0 0 28px rgba(255,40,40,0.75);
        }
        @keyframes shake {
          0%, 100% { transform: translate(0, 0); }
          20% { transform: translate(-4px, 3px); }
          40% { transform: translate(5px, -2px); }
          60% { transform: translate(-3px, -4px); }
          80% { transform: translate(4px, 2px); }
        }
        .shake { animation: shake 0.18s infinite; }
      </style>
      <div class="stage" id="stage">
        <div class="ash" id="ash"></div>
        <div class="ember-edge" id="edge"></div>
        <canvas id="fx"></canvas>
        <div class="demon" id="demon">${demonSvg()}</div>
        <div class="card-wrap" id="cardWrap">
          <div class="card">
            <div class="badge">DEMON://DEMON • TIME LIMIT HIT</div>
            <h1>KARTA <span>SPÁLENA</span> 🔥</h1>
            <p>Denní limit pro <strong>${domain}</strong> vypršel (${formatMin(usedSec)} / ${formatMin(limitSec)} min).</p>
            <div class="quote">${QUOTES[Math.floor(Math.random() * QUOTES.length)]}</div>
            <div class="btns">
              ${demo
                ? `<button class="primary" id="btnDismiss">Zavřít demo</button>`
                : `<button class="primary" id="btnClose">Zavřít kartu</button>
                   <button id="btnSnooze">+5 min milost</button>
                   <button id="btnDemon">Nastavit limity</button>`
              }
            </div>
          </div>
        </div>
      </div>
    `;

    (document.documentElement || document.body).appendChild(host);
    activeHost = host;

    if (sound) playFlameSound(2.9);

    const stage = shadow.getElementById("stage");
    const ash = shadow.getElementById("ash");
    const edge = shadow.getElementById("edge");
    const demon = shadow.getElementById("demon");
    const canvas = shadow.getElementById("fx");
    const cardWrap = shadow.getElementById("cardWrap");
    const ctx = canvas.getContext("2d");

    function resize() {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    }
    resize();

    const particles = [];
    const embers = [];
    const t0 = performance.now();
    const RUN_IN = 520;
    const BURN_END = 2450;
    const TOTAL = 3000;
    let rafId = 0;

    function spawnFlame(x, y, sweepAngle, power) {
      for (let i = 0; i < Math.round(14 * power); i++) {
        const ang = sweepAngle + (Math.random() - 0.5) * 0.42;
        const spd = (10 + Math.random() * 14) * power;
        particles.push({
          x, y: y + (Math.random() - 0.5) * 14,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - (Math.random() * 1.4),
          r: 14 + Math.random() * 26,
          life: 1,
          decay: 0.02 + Math.random() * 0.024,
          kind: "fire"
        });
      }
      for (let i = 0; i < 4; i++) {
        particles.push({
          x: x + Math.random() * 200,
          y: y + (Math.random() - 0.5) * 90,
          vx: 2 + Math.random() * 6,
          vy: -1 - Math.random() * 3.5,
          r: 18 + Math.random() * 36,
          life: 0.85,
          decay: 0.012 + Math.random() * 0.01,
          kind: "smoke"
        });
      }
    }

    function spawnEmber() {
      embers.push({
        x: Math.random() * canvas.width,
        y: canvas.height + 10,
        vx: (Math.random() - 0.5) * 1.4,
        vy: -1.2 - Math.random() * 2.8,
        r: 1.5 + Math.random() * 3,
        life: 0.6 + Math.random() * 0.5
      });
    }

    let cardShown = false;
    function frame(now) {
      const elapsed = now - t0;
      const W = canvas.width, H = canvas.height;
      ctx.clearRect(0, 0, W, H);

      // Demon entrance & sweep
      let dx = -290, dy = H * 0.5, rot = 0, firing = false;
      if (elapsed < RUN_IN) {
        const p = elapsed / RUN_IN;
        const ease = 1 - Math.pow(1 - p, 3);
        dx = -290 + ease * 310;
        dy = H * 0.5 + Math.sin(p * Math.PI * 6) * 12;
      } else if (elapsed < BURN_END) {
        firing = true;
        stage.classList.add("shake");
        const p = (elapsed - RUN_IN) / (BURN_END - RUN_IN);
        dx = 20 + Math.sin(p * Math.PI * 2) * 14;
        // Sweep vertically while scorching across X
        const sweep = Math.sin(p * Math.PI * 3.5);
        dy = H * 0.5 + sweep * (H * 0.16);
        rot = sweep * 12;

        const nozzleX = dx + 225;
        const nozzleY = dy + 15 + Math.sin(rot * Math.PI / 180) * 90;
        const burnPct = Math.min(100, p * 112);
        ash.style.clipPath = `inset(0 ${100 - burnPct}% 0 0)`;
        edge.style.left = `${burnPct}%`;
        edge.style.opacity = burnPct < 99 ? "1" : "0";

        spawnFlame(nozzleX, nozzleY, rot * Math.PI / 180, 1.35);
        if (Math.random() < 0.7) spawnEmber();
      } else {
        stage.classList.remove("shake");
        ash.style.clipPath = "inset(0 0 0 0)";
        edge.style.opacity = "0";
        const p = Math.min(1, (elapsed - BURN_END) / 550);
        dx = 20 - p * 310;
        dy = H * 0.5 + p * 40;
        if (!cardShown && elapsed > BURN_END + 180) {
          cardShown = true;
          cardWrap.classList.add("show");
          if (autoClose && !demo) {
            setTimeout(() => chrome.runtime.sendMessage({ type: "CLOSE_TAB" }).catch(() => {}), 1400);
          }
        }
        if (Math.random() < 0.45) spawnEmber();
      }

      demon.style.left = `${dx}px`;
      demon.style.top = `${dy}px`;
      demon.style.transform = `rotate(${rot}deg)`;

      // Render smoke first
      for (let i = particles.length - 1; i >= 0; i--) {
        const pt = particles[i];
        pt.x += pt.vx;
        pt.y += pt.vy;
        pt.life -= pt.decay;
        if (pt.life <= 0) { particles.splice(i, 1); continue; }
        if (pt.kind === "smoke") {
          ctx.fillStyle = `rgba(22, 6, 6, ${pt.life * 0.35})`;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, pt.r * (1.8 - pt.life * 0.6), 0, Math.PI * 2);
          ctx.fill();
        }
      }
      // Render additive fire
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      for (let i = particles.length - 1; i >= 0; i--) {
        const pt = particles[i];
        if (pt.kind !== "fire") continue;
        const g = ctx.createRadialGradient(pt.x, pt.y, 2, pt.x, pt.y, pt.r);
        if (pt.life > 0.72) {
          g.addColorStop(0, `rgba(255, 250, 200, ${pt.life})`);
          g.addColorStop(0.4, `rgba(255, 165, 20, ${pt.life * 0.9})`);
          g.addColorStop(1, "rgba(175, 0, 0, 0)");
        } else if (pt.life > 0.38) {
          g.addColorStop(0, `rgba(255, 110, 10, ${pt.life * 0.9})`);
          g.addColorStop(0.6, `rgba(175, 0, 0, ${pt.life * 0.7})`);
          g.addColorStop(1, "rgba(80, 0, 0, 0)");
        } else {
          g.addColorStop(0, `rgba(195, 18, 18, ${pt.life})`);
          g.addColorStop(1, "rgba(0, 0, 0, 0)");
        }
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.r * (1.3 - pt.life * 0.3), 0, Math.PI * 2);
        ctx.fill();
      }
      // Floating embers
      for (let i = embers.length - 1; i >= 0; i--) {
        const e = embers[i];
        e.x += e.vx;
        e.y += e.vy;
        e.life -= 0.006;
        if (e.life <= 0 || e.y < -10) { embers.splice(i, 1); continue; }
        ctx.fillStyle = `rgba(255, ${100 + Math.floor(e.life * 130)}, 20, ${e.life})`;
        ctx.beginPath();
        ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();

      if (elapsed < TOTAL || activeHost === host) {
        rafId = requestAnimationFrame(frame);
      }
    }
    rafId = requestAnimationFrame(frame);

    const btnDismiss = shadow.getElementById("btnDismiss");
    const btnClose = shadow.getElementById("btnClose");
    const btnSnooze = shadow.getElementById("btnSnooze");
    const btnDemon = shadow.getElementById("btnDemon");

    if (btnDismiss) btnDismiss.onclick = () => { cancelAnimationFrame(rafId); host.remove(); activeHost = null; };
    if (btnClose) btnClose.onclick = () => chrome.runtime.sendMessage({ type: "CLOSE_TAB" });
    if (btnSnooze) btnSnooze.onclick = () => {
      chrome.runtime.sendMessage({ type: "SNOOZE_DOMAIN", domain, minutes: 5 }, () => {
        cancelAnimationFrame(rafId); host.remove(); activeHost = null;
      });
    };
    if (btnDemon) btnDemon.onclick = () => chrome.runtime.sendMessage({ type: "OPEN_DEMON" });
  }

  window.DeviliumBurnDemo = triggerBurn;

  if (typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.onMessage) {
    chrome.runtime.onMessage.addListener(msg => {
      if (msg && msg.type === "DEVILIUM_BURN") {
        triggerBurn(msg);
      }
    });
  }
})();
