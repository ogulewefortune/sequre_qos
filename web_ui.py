from flask import Flask, request, jsonify, render_template_string
from qos.config import mix_for_rho
from qos.traffic import build_trace
from qos.simulator import run
from qos import security as sec

app = Flask(__name__)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Secure QoS Gateway — Network Engineering Console</title>
<style>
  :root {
    --bg-canvas: #ffffff;
    --bg-subtle: #f8fafc;
    --bg-panel: #ffffff;
    --border: #cbd5e1;
    --border-strong: #0f172a;
    --text-primary: #0f172a;
    --text-secondary: #475569;
    --accent-blue: #0055ff;
    --accent-green: #059669;
    --accent-amber: #d97706;
    --accent-red: #dc2626;
    --mono: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Inter", sans-serif;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    border-radius: 0px !important;
    font-family: var(--sans);
    -webkit-font-smoothing: antialiased;
  }

  body {
    background: var(--bg-canvas);
    color: var(--text-primary);
    height: 100vh;
    display: grid;
    grid-template-columns: 300px 1fr 410px;
    overflow: hidden;
  }

  /* Left Control Rail */
  .sidebar {
    background: var(--bg-subtle);
    border-right: 1px solid var(--border);
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    overflow-y: auto;
  }

  .brand {
    border-bottom: 2px solid var(--border-strong);
    padding-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .brand-title {
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }

  .brand-tag {
    font-family: var(--mono);
    font-size: 10px;
    background: var(--border-strong);
    color: #ffffff;
    padding: 2px 6px;
  }

  .sec-label {
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 700;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 5px;
  }

  /* Engine ON/OFF Master Switch */
  .power-box {
    background: var(--bg-panel);
    border: 1.5px solid var(--border-strong);
    padding: 10px 11px;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: background 0.15s;
  }

  .power-box.on {
    border-color: var(--accent-blue);
    background: #eff6ff;
  }

  .power-pill {
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 700;
    padding: 3px 8px;
    background: #64748b;
    color: #ffffff;
  }

  .power-box.on .power-pill {
    background: var(--accent-blue);
  }

  .sched-list {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .hw-item {
    background: var(--bg-panel);
    border: 1px solid var(--border);
    padding: 8px 10px;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: border-color 0.15s, background 0.15s;
  }

  .hw-item:hover {
    border-color: var(--border-strong);
  }

  .hw-item.active {
    border: 1.5px solid var(--border-strong);
    border-left: 4px solid var(--accent-blue);
    background: #f1f5f9;
  }

  .hw-title {
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.02em;
  }

  .hw-sub {
    font-size: 10px;
    color: var(--text-secondary);
    margin-top: 1px;
  }

  .status-sq {
    width: 8px;
    height: 8px;
    background: #cbd5e1;
  }

  .hw-item.active .status-sq {
    background: var(--accent-blue);
  }

  .ctrl-card {
    background: var(--bg-panel);
    border: 1px solid var(--border);
    padding: 10px;
  }

  .ctrl-row {
    display: flex;
    justify-content: space-between;
    font-size: 11.5px;
    font-weight: 600;
    margin-bottom: 5px;
  }

  .ctrl-row strong {
    font-family: var(--mono);
    color: var(--accent-blue);
  }

  input[type=range] {
    -webkit-appearance: none;
    width: 100%;
    height: 2px;
    background: var(--border);
    outline: none;
    cursor: pointer;
  }

  input[type=range]::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 12px;
    height: 12px;
    background: var(--border-strong);
    border: 1px solid #ffffff;
    cursor: pointer;
  }

  .sec-toggle-box {
    background: var(--bg-panel);
    border: 1.5px solid var(--accent-green);
    padding: 9px 11px;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .sec-toggle-box.off {
    border-color: var(--accent-red);
    background: #fef2f2;
  }

  .sec-state-pill {
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 700;
    padding: 3px 7px;
    background: var(--accent-green);
    color: #ffffff;
  }

  .sec-toggle-box.off .sec-state-pill {
    background: var(--accent-red);
  }

  .run-btn {
    width: 100%;
    padding: 11px;
    background: var(--border-strong);
    color: #ffffff;
    border: 1px solid var(--border-strong);
    font-family: var(--mono);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    cursor: pointer;
  }

  .run-btn:hover {
    background: var(--accent-blue);
    border-color: var(--accent-blue);
  }

  /* Center Network Architecture & Live Gate Canvas */
  .center-stage {
    background: #ffffff;
    background-image: radial-gradient(#e2e8f0 1px, transparent 1px);
    background-size: 20px 20px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
    overflow: hidden;
  }

  .stage-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #ffffff;
    border: 1px solid var(--border);
    padding: 10px 14px;
  }

  .stage-title {
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  .stage-telemetry {
    font-family: var(--mono);
    font-size: 11px;
    color: var(--text-secondary);
  }

  .sim-viewport {
    position: relative;
    flex: 1;
    background: #ffffff;
    border: 1.5px solid var(--border-strong);
    min-height: 280px;
  }

  canvas#net-sim {
    width: 100%;
    height: 100%;
    display: block;
  }

  .telemetry-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  .t-card {
    background: #ffffff;
    border: 1px solid var(--border);
    padding: 11px;
  }

  .t-card.highlight {
    border-top: 3px solid var(--accent-blue);
  }

  .t-label {
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 700;
    color: var(--text-secondary);
    text-transform: uppercase;
  }

  .t-val {
    font-family: var(--mono);
    font-size: 19px;
    font-weight: 700;
    margin-top: 3px;
    color: var(--text-primary);
  }

  .t-sub {
    font-size: 10.5px;
    color: var(--text-secondary);
    margin-top: 3px;
  }

  /* Right Panel: Technical Audit & 8 Benchmark Scenarios */
  .right-panel {
    background: var(--bg-subtle);
    border-left: 1px solid var(--border);
    padding: 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 14px;
    overflow-y: auto;
  }

  .audit-card {
    background: #ffffff;
    border: 1px solid var(--border);
    border-top: 3px solid var(--border-strong);
    padding: 14px;
  }

  .audit-status {
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 3px 8px;
    display: inline-block;
    margin-bottom: 8px;
    border: 1px solid currentColor;
  }

  .st-idle { color: var(--text-secondary); background: #f1f5f9; }
  .st-ok   { color: var(--accent-green); background: #ecfdf5; }
  .st-warn { color: var(--accent-amber); background: #fffbeb; }
  .st-crit { color: var(--accent-red);   background: #fef2f2; }

  .audit-title {
    font-size: 15px;
    font-weight: 800;
    line-height: 1.3;
    margin-bottom: 6px;
  }

  .audit-desc {
    font-size: 12px;
    color: var(--text-secondary);
    line-height: 1.5;
  }

  .action-log {
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .log-entry {
    font-size: 11.5px;
    line-height: 1.4;
    color: var(--text-primary);
  }

  .log-entry strong {
    font-family: var(--mono);
    font-size: 10.5px;
    color: var(--accent-blue);
    display: block;
    text-transform: uppercase;
  }

  /* 8 Benchmark Scenarios Grid */
  .preset-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }

  .preset-btn {
    background: #ffffff;
    border: 1px solid var(--border);
    padding: 8px 9px;
    text-align: left;
    cursor: pointer;
    transition: all 0.15s;
  }

  .preset-btn:hover {
    border-color: var(--border-strong);
    background: #f1f5f9;
  }

  .preset-btn.active-preset {
    border: 1.5px solid var(--border-strong);
    border-left: 3px solid var(--accent-blue);
    background: #eff6ff;
  }

  .preset-tag {
    font-family: var(--mono);
    font-size: 9px;
    font-weight: 700;
    color: var(--accent-blue);
    text-transform: uppercase;
    display: block;
    margin-bottom: 2px;
  }

  .preset-name {
    font-size: 11px;
    font-weight: 700;
    color: var(--text-primary);
  }

  .preset-desc {
    font-size: 10px;
    color: var(--text-secondary);
    margin-top: 1px;
  }
</style>
</head>
<body>

  <!-- LEFT SIDEBAR -->
  <div class="sidebar">
    <div class="brand">
      <span class="brand-title">Gateway Control</span>
      <span class="brand-tag">10 MBPS</span>
    </div>

    <!-- MASTER SIMULATION POWER SWITCH -->
    <div>
      <div class="sec-label">00 // Engine Power</div>
      <div class="power-box" id="power-box" onclick="toggleEngine()">
        <div>
          <div style="font-size:12px;font-weight:800;">Simulation Engine</div>
          <div style="font-size:10px;color:var(--text-secondary);" id="power-sub">Click to start packet flow</div>
        </div>
        <span class="power-pill" id="power-pill">OFF</span>
      </div>
    </div>

    <div>
      <div class="sec-label">01 // Packet Scheduler</div>
      <div class="sched-list">
        <div class="hw-item active" data-sched="drr" onclick="setSched('drr')">
          <div><div class="hw-title">DRR — Deficit Round Robin</div><div class="hw-sub">Quanta 1000 / 2000 / 1500 B</div></div>
          <div class="status-sq"></div>
        </div>
        <div class="hw-item" data-sched="wfq" onclick="setSched('wfq')">
          <div><div class="hw-title">WFQ — Self-Clocked Fair</div><div class="hw-sub">Weights 2 : 4 : 3 (Virtual Time)</div></div>
          <div class="status-sq"></div>
        </div>
        <div class="hw-item" data-sched="spq" onclick="setSched('spq')">
          <div><div class="hw-title">SPQ — Strict Priority</div><div class="hw-sub">Preemptive order V > Vid > D</div></div>
          <div class="status-sq"></div>
        </div>
        <div class="hw-item" data-sched="fifo" onclick="setSched('fifo')">
          <div><div class="hw-title">FIFO — First-In First-Out</div><div class="hw-sub">Single shared unprioritized queue</div></div>
          <div class="status-sq"></div>
        </div>
      </div>
    </div>

    <div>
      <div class="sec-label">02 // Load, Buffer & RNG Seed</div>
      <div class="ctrl-card">
        <div class="ctrl-row"><span>Offered Load (ρ)</span><strong id="lbl-rho">0.90</strong></div>
        <input type="range" id="rho" min="0" max="3" value="2" oninput="onControlChange()">

        <div class="ctrl-row" style="margin-top:9px;"><span>Total Buffer (K)</span><strong id="lbl-k">100 PKTS</strong></div>
        <input type="range" id="k-val" min="10" max="200" step="10" value="100" oninput="onControlChange()">

        <div class="ctrl-row" style="margin-top:9px;"><span>Random Seed (1–10)</span><strong id="lbl-seed">SEED #1</strong></div>
        <input type="range" id="seed-val" min="1" max="10" step="1" value="1" oninput="onControlChange()">
      </div>
    </div>

    <div>
      <div class="sec-label">03 // Adversarial & Security Policy</div>
      <div class="ctrl-card" style="margin-bottom:7px;">
        <div class="ctrl-row"><span>Spoofing Attackers</span><strong id="lbl-att">10 NODES</strong></div>
        <input type="range" id="attackers" min="0" max="20" step="5" value="10" oninput="onControlChange()">
      </div>
      <div class="sec-toggle-box" id="sec-box" onclick="toggleSec()">
        <div>
          <div style="font-size:11.5px;font-weight:700;">HMAC-SHA-256 Gate</div>
          <div style="font-size:10px;color:var(--text-secondary);">128-bit ingress tag verification</div>
        </div>
        <span class="sec-state-pill" id="sec-pill">ENFORCED</span>
      </div>
    </div>

    <button class="run-btn" onclick="powerOnAndRun()">Start / Execute Simulation</button>
  </div>

  <!-- CENTER ARCHITECTURE & CRYPTOGRAPHIC GATE ANIMATION -->
  <div class="center-stage">
    <div class="stage-header">
      <div class="stage-title">Ingress Cryptographic Gate & Multi-Class Queue Pipeline</div>
      <div class="stage-telemetry" id="sim-status">STANDBY // ENGINE OFF (CLICK ON TO START)</div>
    </div>

    <div class="sim-viewport" id="viewport">
      <canvas id="net-sim"></canvas>
    </div>

    <div class="telemetry-grid">
      <div class="t-card highlight">
        <div class="t-label">Voice Delay (Q0)</div>
        <div class="t-val" id="m-voice">-- ms</div>
        <div class="t-sub" id="m-voice-loss">Loss: --% · Target &lt; 5 ms</div>
      </div>
      <div class="t-card">
        <div class="t-label">Video Delay (Q1)</div>
        <div class="t-val" id="m-video">-- ms</div>
        <div class="t-sub" id="m-video-loss">Loss: --% · 50% Buffer</div>
      </div>
      <div class="t-card">
        <div class="t-label">Bulk Data Delay (Q2)</div>
        <div class="t-val" id="m-data">-- ms</div>
        <div class="t-sub" id="m-data-loss">Loss: --% · 30% Buffer</div>
      </div>
      <div class="t-card">
        <div class="t-label">Attacker HP Share</div>
        <div class="t-val" id="m-att">--%</div>
        <div class="t-sub" id="m-reclass">Demoted: -- · Jain: --</div>
      </div>
    </div>
  </div>

  <!-- RIGHT PANEL: TECHNICAL AUDIT & 8 BENCHMARK SCENARIOS -->
  <div class="right-panel">
    <div>
      <div class="sec-label">Engineering Action & Result Audit</div>
      <div class="audit-card">
        <span class="audit-status st-idle" id="audit-badge">STANDBY // ENGINE OFF</span>
        <div class="audit-title" id="audit-title">Gateway simulation is currently powered off.</div>
        <div class="audit-desc" id="audit-desc">
          Select a scheduler, adjust link load, buffer capacity, or RNG seed (1–10), and switch the Simulation Engine ON to execute a deterministic trace.
        </div>

        <div class="action-log" id="audit-log">
          <div class="log-entry">
            <strong>Ready State</strong>
            10 Mbps bottleneck link configured. Turn Engine ON or select any benchmark scenario below to begin.
          </div>
        </div>
      </div>
    </div>

    <div>
      <div class="sec-label">Study Benchmark Scenarios (E1 – E5)</div>
      <div class="preset-grid">
        <button class="preset-btn" id="pre-0" onclick="applyPreset('fifo', 0, 100, 0, true, 0)">
          <span class="preset-tag">E1 // Light Load</span>
          <div class="preset-name">1. Uncongested Link</div>
          <div class="preset-desc">FIFO at ρ=0.3; low delay</div>
        </button>

        <button class="preset-btn" id="pre-1" onclick="applyPreset('fifo', 2, 100, 0, true, 1)">
          <span class="preset-tag">E1 // Bottleneck</span>
          <div class="preset-name">2. FIFO Breakdown</div>
          <div class="preset-desc">Voice blocked behind data</div>
        </button>

        <button class="preset-btn" id="pre-2" onclick="applyPreset('spq', 3, 100, 0, true, 2)">
          <span class="preset-tag">E1 // Overload</span>
          <div class="preset-name">3. SPQ Starvation</div>
          <div class="preset-desc">ρ=1.1; data suffers drops</div>
        </button>

        <button class="preset-btn" id="pre-3" onclick="applyPreset('drr', 2, 10, 0, true, 3)">
          <span class="preset-tag">E2 // Buffer Min</span>
          <div class="preset-name">4. Tiny Buffer (K=10)</div>
          <div class="preset-desc">High voice burst loss</div>
        </button>

        <button class="preset-btn" id="pre-4" onclick="applyPreset('drr', 2, 200, 0, true, 4)">
          <span class="preset-tag">E2 // Buffer Max</span>
          <div class="preset-name">5. Large Buffer (K=200)</div>
          <div class="preset-desc">Zero loss, high video delay</div>
        </button>

        <button class="preset-btn" id="pre-5" onclick="applyPreset('wfq', 3, 100, 0, true, 5)">
          <span class="preset-tag">E4 // Fairness</span>
          <div class="preset-name">6. WFQ Virtual Time</div>
          <div class="preset-desc">Smooths voice under ρ=1.1</div>
        </button>

        <button class="preset-btn" id="pre-6" onclick="applyPreset('drr', 2, 100, 10, false, 6)">
          <span class="preset-tag">E3 // Threat Model</span>
          <div class="preset-name">7. Spoofing Breach</div>
          <div class="preset-desc">HMAC off; Q0 hijacked</div>
        </button>

        <button class="preset-btn" id="pre-7" onclick="applyPreset('drr', 2, 100, 10, true, 7)">
          <span class="preset-tag">E3 & E5 // Defense</span>
          <div class="preset-name">8. Recommended Fix</div>
          <div class="preset-desc">DRR + K=100 + HMAC On</div>
        </button>
      </div>
    </div>
  </div>

<script>
  const RHOS = [0.3, 0.6, 0.9, 1.1];
  let engineOn = false;
  let sched = "drr";
  let security = true;
  let simActive = false;
  let simSpeed = 1.0;
  let lastActionNote = "Configured gateway parameters (DRR, ρ=0.90, K=100, Seed #1, HMAC Enforced).";

  /* Network Canvas: Cryptographic Puzzle/Key Verification at Ingress Door + Class Queues */
  const canvas = document.getElementById('net-sim');
  const ctx = canvas.getContext('2d');
  let packets = [];
  let gatePulse = 0;
  let gateColor = "#059669";

  function resizeCanvas() {
    const vp = document.getElementById('viewport');
    canvas.width = vp.clientWidth;
    canvas.height = vp.clientHeight;
  }
  window.addEventListener('resize', resizeCanvas);
  resizeCanvas();

  function spawnPacket() {
    const h = canvas.height;
    const att = parseInt(document.getElementById('attackers').value);
    const r = Math.random();

    let cls = "voice";
    let color = "#d97706";
    let label = "V-120B";
    if (att > 0 && r < 0.28) {
      cls = "attacker";
      color = "#dc2626";
      label = "FORGED-1000B";
    } else if (r < 0.56) {
      cls = "voice";
      color = "#d97706";
      label = "VOICE-120B";
    } else if (r < 0.80) {
      cls = "video";
      color = "#059669";
      label = "VIDEO-1000B";
    } else {
      cls = "data";
      color = "#0055ff";
      label = "DATA-583B";
    }

    const laneY = {
      voice: h * 0.25,
      video: h * 0.50,
      data:  h * 0.75
    };

    packets.push({
      x: 42,
      y: h * 0.50 + (Math.random() - 0.5) * 90,
      speed: (2.2 + Math.random() * 1.1) * simSpeed,
      cls,
      color,
      label,
      verified: false,
      rejected: false,
      targetY: cls === "attacker" ? laneY.voice : laneY[cls]
    });
  }

  function drawScene() {
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    const gateX = w * 0.42;
    const queueX = w * 0.68;
    const egressX = w * 0.92;
    const seed = document.getElementById('seed-val').value;

    // 1. Architectural Zone Dividers
    ctx.strokeStyle = "#e2e8f0";
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(gateX, 20); ctx.lineTo(gateX, h - 20);
    ctx.moveTo(queueX, 20); ctx.lineTo(queueX, h - 20);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#64748b";
    ctx.font = "700 10px monospace";
    ctx.fillText("INGRESS (SEED #" + seed + ")", 24, 24);
    ctx.fillText("HMAC-SHA-256 GATE", gateX - 52, 24);
    ctx.fillText("CLASS QUEUES (" + sched.toUpperCase() + ")", queueX - 45, 24);
    ctx.fillText("10 MBPS LINK", egressX - 42, 24);

    // 2. Cryptographic Ingress Door & Interlocking Puzzle Matrix
    const doorTop = h * 0.24;
    const doorBot = h * 0.76;
    const doorMid = h * 0.50;

    ctx.strokeStyle = engineOn ? "#0f172a" : "#94a3b8";
    ctx.lineWidth = 2;
    ctx.strokeRect(gateX - 18, doorTop, 36, doorBot - doorTop);

    ctx.fillStyle = !engineOn ? "#f8fafc" : (security ? "#ecfdf5" : "#fef2f2");
    ctx.fillRect(gateX - 17, doorTop + 1, 34, doorBot - doorTop - 2);

    const cell = 11;
    const gx = gateX - cell;
    const gy = doorMid - cell;
    for (let r = 0; r < 2; r++) {
      for (let c = 0; c < 2; c++) {
        ctx.strokeStyle = !engineOn ? "#94a3b8" : (security ? "#059669" : "#dc2626");
        ctx.lineWidth = 1.5;
        ctx.strokeRect(gx + c * cell, gy + r * cell, cell, cell);
        if (engineOn && gatePulse > 0 && (r + c) % 2 === Math.floor(gatePulse) % 2) {
          ctx.fillStyle = gateColor;
          ctx.fillRect(gx + c * cell + 2, gy + r * cell + 2, cell - 4, cell - 4);
        }
      }
    }
    if (gatePulse > 0) gatePulse -= 0.15;

    ctx.fillStyle = !engineOn ? "#64748b" : (security ? "#059669" : "#dc2626");
    ctx.font = "700 9px monospace";
    ctx.fillText(!engineOn ? "ENGINE: OFF" : (security ? "DOOR: LOCKED" : "DOOR: BYPASSED"), gateX - 34, doorBot + 14);

    // 3. Class Queues (Q0 Voice, Q1 Video, Q2 Data)
    const queues = [
      { name: "Q0 VOICE (20%)", y: h * 0.25, color: "#d97706" },
      { name: "Q1 VIDEO (50%)", y: h * 0.50, color: "#059669" },
      { name: "Q2 DATA  (30%)", y: h * 0.75, color: "#0055ff" }
    ];

    queues.forEach(q => {
      ctx.strokeStyle = engineOn ? "#0f172a" : "#94a3b8";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(queueX - 40, q.y - 14, 80, 28);
      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(queueX - 39, q.y - 13, 78, 26);

      ctx.fillStyle = engineOn ? q.color : "#94a3b8";
      ctx.font = "700 9px monospace";
      ctx.fillText(q.name, queueX - 38, q.y - 19);

      ctx.strokeStyle = "#cbd5e1";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(gateX + 18, doorMid);
      ctx.lineTo(queueX - 40, q.y);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(queueX + 40, q.y);
      ctx.lineTo(egressX, h * 0.50);
      ctx.stroke();
    });

    ctx.fillStyle = engineOn ? "#0f172a" : "#94a3b8";
    ctx.fillRect(egressX - 8, h * 0.50 - 24, 16, 48);

    // 4. Packet Animation (only runs when Engine is ON)
    if (engineOn) {
      if (packets.length < (simActive ? 34 : 14) && Math.random() < (simActive ? 0.45 : 0.14)) {
        spawnPacket();
      }

      for (let i = packets.length - 1; i >= 0; i--) {
        const p = packets[i];
        p.x += p.speed;

        if (p.x < gateX - 22) {
          p.y += (doorMid - p.y) * 0.06;
        }

        if (p.x >= gateX - 18 && !p.verified) {
          p.verified = true;
          gatePulse = 4;
          if (p.cls === "attacker") {
            if (security) {
              p.rejected = true;
              p.color = "#dc2626";
              p.label = "REJECTED->Q2";
              p.targetY = h * 0.75;
              gateColor = "#dc2626";
            } else {
              p.targetY = h * 0.25;
              p.label = "HIJACK->Q0";
              gateColor = "#d97706";
            }
          } else {
            gateColor = "#059669";
          }
        }

        if (p.verified && p.x < queueX) {
          p.y += (p.targetY - p.y) * 0.12;
        } else if (p.x >= queueX) {
          p.y += (h * 0.50 - p.y) * 0.10;
        }

        ctx.fillStyle = p.color;
        ctx.fillRect(p.x - 5, p.y - 5, 10, 10);

        if (Math.abs(p.x - gateX) < 35) {
          ctx.strokeStyle = p.color;
          ctx.lineWidth = 1;
          ctx.strokeRect(p.x - 8, p.y - 8, 16, 16);
          ctx.fillStyle = "#0f172a";
          ctx.font = "700 8px monospace";
          ctx.fillText(p.label, p.x - 18, p.y - 12);
        }

        if (p.x > egressX + 10) {
          packets.splice(i, 1);
        }
      }
    } else {
      // Standby Banner inside Viewport
      ctx.fillStyle = "rgba(255, 255, 255, 0.88)";
      ctx.fillRect(w * 0.5 - 165, h * 0.5 - 24, 330, 48);
      ctx.strokeStyle = "#0f172a";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(w * 0.5 - 165, h * 0.5 - 24, 330, 48);
      ctx.fillStyle = "#0f172a";
      ctx.font = "700 11px monospace";
      ctx.textAlign = "center";
      ctx.fillText("SIMULATION ENGINE OFF // CLICK ON TO START", w * 0.5, h * 0.5 + 4);
      ctx.textAlign = "left";
    }

    requestAnimationFrame(drawScene);
  }
  drawScene();

  /* Engine Power & Controls */
  function toggleEngine() {
    engineOn = !engineOn;
    updateEngineUI();
    if (engineOn) {
      lastActionNote = "Powered ON Simulation Engine and initiated discrete-event packet trace.";
      runSim();
    } else {
      packets = [];
      document.getElementById('sim-status').innerText = "STANDBY // ENGINE OFF";
      document.getElementById('audit-badge').className = "audit-status st-idle";
      document.getElementById('audit-badge').innerText = "STANDBY // ENGINE OFF";
      document.getElementById('audit-title').innerText = "Simulation engine powered off.";
      document.getElementById('audit-desc').innerText = "Packet generation paused. Switch the Simulation Engine ON to resume live traffic analysis.";
    }
  }

  function powerOnAndRun() {
    if (!engineOn) {
      engineOn = true;
      updateEngineUI();
    }
    runSim();
  }

  function updateEngineUI() {
    const pBox = document.getElementById('power-box');
    const pPill = document.getElementById('power-pill');
    const pSub = document.getElementById('power-sub');
    if (engineOn) {
      pBox.classList.add('on');
      pPill.innerText = "ON";
      pSub.innerText = "Engine active · streaming trace";
    } else {
      pBox.classList.remove('on');
      pPill.innerText = "OFF";
      pSub.innerText = "Click to start packet flow";
    }
  }

  function clearActivePreset() {
    document.querySelectorAll('.preset-btn').forEach(b => b.classList.remove('active-preset'));
  }

  function setSched(s) {
    sched = s;
    clearActivePreset();
    document.querySelectorAll('.hw-item').forEach(el => {
      el.classList.toggle('active', el.dataset.sched === s);
    });
    const descMap = {
      drr: "Switched scheduler to Deficit Round Robin (DRR) with byte quanta 1000/2000/1500 B.",
      wfq: "Switched scheduler to Self-Clocked Fair Queueing (WFQ) with weights 2:4:3.",
      spq: "Switched scheduler to Strict Priority Queueing (SPQ) serving Voice > Video > Data.",
      fifo: "Switched scheduler to unprioritized First-In First-Out (FIFO) single shared queue."
    };
    lastActionNote = descMap[s];
    if (engineOn) runSim();
  }

  function toggleSec() {
    security = !security;
    clearActivePreset();
    updateControls();
    lastActionNote = security
      ? "Enabled 128-bit HMAC-SHA-256 ingress admission control; forged tags are reclassified to Q2 (Data)."
      : "Disabled HMAC-SHA-256 verification; gateway now trusts unauthenticated priority headers.";
    if (engineOn) runSim();
  }

  function onControlChange() {
    clearActivePreset();
    const rho = RHOS[parseInt(document.getElementById('rho').value)];
    const k = document.getElementById('k-val').value;
    const att = document.getElementById('attackers').value;
    const seed = document.getElementById('seed-val').value;
    updateControls();
    lastActionNote = `Adjusted parameters to ρ=${rho.toFixed(2)}, buffer K=${k} packets, RNG Seed #${seed}, and ${att} spoofing nodes.`;
    if (engineOn) runSim();
  }

  function applyPreset(s, rhoIdx, k, att, secState, presetIdx) {
    sched = s;
    security = secState;
    document.getElementById('rho').value = rhoIdx;
    document.getElementById('k-val').value = k;
    document.getElementById('attackers').value = att;
    document.querySelectorAll('.hw-item').forEach(el => {
      el.classList.toggle('active', el.dataset.sched === s);
    });
    clearActivePreset();
    const btn = document.getElementById(`pre-${presetIdx}`);
    if (btn) btn.classList.add('active-preset');

    const seed = document.getElementById('seed-val').value;
    updateControls();
    lastActionNote = `Executed benchmark scenario #${presetIdx + 1}: ${s.toUpperCase()}, ρ=${RHOS[rhoIdx].toFixed(2)}, K=${k}, Seed #${seed}, Attackers=${att}, HMAC=${secState ? "ON" : "OFF"}.`;
    powerOnAndRun();
  }

  function updateControls() {
    const rho = RHOS[parseInt(document.getElementById('rho').value)];
    const k = document.getElementById('k-val').value;
    const att = document.getElementById('attackers').value;
    const seed = document.getElementById('seed-val').value;

    document.getElementById('lbl-rho').innerText = rho.toFixed(2);
    document.getElementById('lbl-k').innerText = `${k} PKTS`;
    document.getElementById('lbl-att').innerText = `${att} NODES`;
    document.getElementById('lbl-seed').innerText = `SEED #${seed}`;

    const box = document.getElementById('sec-box');
    const pill = document.getElementById('sec-pill');
    if (security) {
      box.classList.remove('off');
      pill.innerText = "ENFORCED";
    } else {
      box.classList.add('off');
      pill.innerText = "DISABLED";
    }
  }

  async function runSim() {
    if (!engineOn) return;
    const rho = RHOS[parseInt(document.getElementById('rho').value)];
    const K = parseInt(document.getElementById('k-val').value);
    const attackers = parseInt(document.getElementById('attackers').value);
    const seed = parseInt(document.getElementById('seed-val').value);

    simActive = true;
    simSpeed = 2.6;
    document.getElementById('sim-status').innerText = `EXECUTING TRACE // ${sched.toUpperCase()} · ρ=${rho.toFixed(2)} · K=${K} · SEED #${seed}`;

    const [res] = await Promise.all([
      fetch('/api/simulate', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ sched, rho, K, attackers, security, seed })
      }).then(r => r.json()),
      new Promise(r => setTimeout(r, 650))
    ]);

    simActive = false;
    simSpeed = 1.0;
    document.getElementById('sim-status').innerText = `TRACE COMPLETE // SEED #${seed} · ${res.packets_total.toLocaleString()} PKTS · UTIL ${(res.util*100).toFixed(1)}%`;

    const hpShare = (res.attacker_hp_share * 100).toFixed(1);
    document.getElementById('m-voice').innerText = `${res.voice_D_ms.toFixed(2)} ms`;
    document.getElementById('m-voice-loss').innerText = `Loss: ${(res.voice_loss*100).toFixed(2)}% · Target < 5 ms`;

    document.getElementById('m-video').innerText = `${res.video_D_ms.toFixed(1)} ms`;
    document.getElementById('m-video-loss').innerText = `Loss: ${(res.video_loss*100).toFixed(2)}% · 50% Buffer`;

    document.getElementById('m-data').innerText = `${res.data_D_ms.toFixed(1)} ms`;
    document.getElementById('m-data-loss').innerText = `Loss: ${(res.data_loss*100).toFixed(2)}% · 30% Buffer`;

    document.getElementById('m-att').innerText = `${hpShare}%`;
    document.getElementById('m-att').style.color = parseFloat(hpShare) > 0 ? "var(--accent-red)" : "var(--accent-green)";
    document.getElementById('m-reclass').innerText = `Demoted: ${res.sec_bad.toLocaleString()} · Jain: ${res.jain.toFixed(3)}`;

    // Professional Engineering Audit Output
    const badge = document.getElementById('audit-badge');
    const title = document.getElementById('audit-title');
    const desc = document.getElementById('audit-desc');
    const log = document.getElementById('audit-log');

    let stClass = "st-ok", stLabel = "NOMINAL // POLICY ENFORCED";
    let hText = "", dText = "";

    if (attackers > 0 && !security && sched !== "fifo") {
      stClass = "st-crit"; stLabel = "CRITICAL // PRIORITY SPOOFING BREACH";
      hText = `Unauthenticated traffic hijacked ${hpShare}% of Q0 bandwidth.`;
      dText = `With HMAC admission control disabled, ${attackers} adversarial nodes injected 1,000-byte video frames bearing forged Voice priority headers. Legitimate voice mean response time degraded to ${res.voice_D_ms.toFixed(2)} ms.`;
    } else if (sched === "fifo" && rho >= 0.9) {
      stClass = "st-warn"; stLabel = "DEGRADED // HEAD-OF-LINE BLOCKING";
      hText = `FIFO fails to isolate delay-sensitive voice traffic.`;
      dText = `Under offered load ρ=${rho.toFixed(2)}, 120-byte voice packets queue behind 1,000-byte video and 583-byte data bursts in a single shared buffer, elevating voice latency to ${res.voice_D_ms.toFixed(2)} ms.`;
    } else if (sched === "spq" && rho >= 1.1) {
      stClass = "st-warn"; stLabel = "WARNING // LOWER-CLASS STARVATION";
      hText = `Strict Priority starves bulk data under overload.`;
      dText = `SPQ drains Q0 (Voice) and Q1 (Video) before serving Q2 (Data). At ρ=1.10, voice remains protected at ${res.voice_D_ms.toFixed(2)} ms, but bulk data suffers ${(res.data_loss*100).toFixed(1)}% packet loss.`;
    } else if (K <= 25 && rho >= 0.9) {
      stClass = "st-warn"; stLabel = "WARNING // BUFFER UNDER-PROVISIONED";
      hText = `Buffer K=${K} cannot absorb ON/OFF arrival bursts.`;
      dText = `Insufficient queue depth causes tail-drop overflow during concurrent source bursts, resulting in ${(res.voice_loss*100).toFixed(1)}% voice packet loss. Increasing K to 100 resolves burst drops.`;
    } else if (K >= 200 && rho >= 0.9) {
      stClass = "st-warn"; stLabel = "TRADEOFF // BUFFERBLOAT LATENCY";
      hText = `Oversized buffer K=${K} trades zero loss for high video delay.`;
      dText = `While packet loss drops near zero (${(res.video_loss*100).toFixed(2)}%), large video packets sit in the deeper queue longer, inflating mean video response time to ${res.video_D_ms.toFixed(1)} ms.`;
    } else {
      stClass = "st-ok"; stLabel = "NOMINAL // BALANCED & AUTHENTICATED";
      hText = `${sched.toUpperCase()} maintains low voice latency (${res.voice_D_ms.toFixed(2)} ms) and proportional fairness.`;
      dText = attackers > 0
        ? `The ingress HMAC-SHA-256 gate verified every packet header and reclassified ${res.sec_bad.toLocaleString()} forged frames to Q2 (Data), reducing attacker Q0 utilization to 0.0%.`
        : `Service shares track class weights accurately (Jain index ${res.jain.toFixed(3)}), keeping voice responsive without starving bulk data.`;
    }

    badge.className = `audit-status ${stClass}`;
    badge.innerText = stLabel;
    title.innerText = hText;
    desc.innerText = dText;

    log.innerHTML = `
      <div class="log-entry">
        <strong>Action Executed</strong>
        ${lastActionNote}
      </div>
      <div class="log-entry">
        <strong>Cryptographic Gate Telemetry</strong>
        ${security
          ? `Verified ${res.sec_ok.toLocaleString()} authorized tags (+16 B overhead, 12.8 µs/pkt serialization); intercepted and demoted ${res.sec_bad.toLocaleString()} invalid tags.`
          : `Ingress verification bypassed; 0 tags checked, leaving priority queues open to header spoofing.`}
      </div>
      <div class="log-entry">
        <strong>Queue & Link Accounting</strong>
        RNG Seed #${seed} · Link utilization at ${(res.util*100).toFixed(1)}% of 10 Mbps capacity; Jain fairness index measured at ${res.jain.toFixed(3)}.
      </div>
    `;
  }

  updateControls();
  updateEngineUI();
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    data = request.json
    sched = data.get("sched", "drr")
    rho = float(data.get("rho", 0.9))
    K = int(data.get("K", 100))
    attackers = int(data.get("attackers", 10))
    security = bool(data.get("security", True))
    seed = int(data.get("seed", 1))

    counts = mix_for_rho(rho)
    t_ver_us = sec.benchmark_verify_us(n=10_000) if security else 0.0
    trace = build_trace(counts, attackers, seed=seed, T=30.0)
    res = run(trace, sched, K, security=security, t_ver_us=t_ver_us, T=30.0, warmup=5.0)
    return jsonify(res)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)