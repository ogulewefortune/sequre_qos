import streamlit as st
import pandas as pd
from qos.config import mix_for_rho, offered_rho, VOICE, VIDEO, DATA, ATTACKER
from qos.traffic import build_trace
from qos.simulator import run
from qos import security as sec

st.set_page_config(page_title="Secure QoS Simulator", layout="wide")
st.title("Secure QoS Network Design — Interactive Simulator")
st.caption("10 Mbps Bottleneck Gateway · FIFO / SPQ / DRR / WFQ · HMAC-SHA-256 Admission Control")

# Sidebar controls
st.sidebar.header("Simulation Parameters")
sched = st.sidebar.selectbox("Scheduler", ["drr", "wfq", "spq", "fifo"], format_func=str.upper)
rho = st.sidebar.select_slider("Offered Load (ρ)", options=[0.3, 0.6, 0.9, 1.1], value=0.9)
K = st.sidebar.slider("Total Buffer Size K (packets)", min_value=10, max_value=200, value=100, step=10)
attackers = st.sidebar.slider("Priority-Spoofing Attackers", min_value=0, max_value=20, value=10)
security = st.sidebar.toggle("Enable HMAC-SHA-256 Admission Control", value=True)
duration = st.sidebar.slider("Simulation Duration (s)", min_value=15, max_value=120, value=30, step=15)
seed = st.sidebar.number_input("Random Seed", min_value=1, max_value=100, value=1)

# Run simulation
counts = mix_for_rho(rho)
t_ver_us = sec.benchmark_verify_us(n=20_000) if security else 0.0

with st.spinner("Running discrete-event simulation..."):
    trace = build_trace(counts, attackers, int(seed), float(duration))
    res = run(trace, sched, K, security=security, t_ver_us=t_ver_us, T=float(duration), warmup=5.0)

# Top KPI cards
c1, c2, c3, c4 = st.columns(4)
c1.metric("Link Utilization", f"{res['util']*100:.1f}%")
c2.metric("Jain Fairness Index", f"{res['jain']:.3f}")
c3.metric("Attacker High-Priority Share", f"{res['attacker_hp_share']*100:.1f}%")
c4.metric("Forged Packets Reclassified", f"{res['sec_bad']}")

# Class breakdown table & charts
classes = ["voice", "video", "data"] + (["attacker"] if attackers > 0 else [])
rows = []
for c in classes:
    rows.append({
        "Traffic Class": c.upper(),
        "Mean Delay (ms)": round(res[f"{c}_D_ms"], 2),
        "95th % Delay (ms)": round(res[f"{c}_D95_ms"], 2),
        "Packet Loss (%)": round(res[f"{c}_loss"] * 100, 2),
        "Avg Queue (pkts)": round(res[f"{c}_Q"], 2),
        "Goodput (Mbps)": round(res[f"{c}_goodput_mbps"], 3),
    })
df = pd.DataFrame(rows)

col_left, col_right = st.columns([1.2, 1])
with col_left:
    st.subheader("Per-Class Performance Metrics")
    st.dataframe(df, use_container_width=True, hide_index=True)

with col_right:
    st.subheader("Mean Response Time (ms) by Class")
    st.bar_chart(df.set_index("Traffic Class")["Mean Delay (ms)"])

# Live HMAC packet verifier demo
st.divider()
st.subheader("Live HMAC-SHA-256 Packet Header Verifier")
v1, v2, v3 = st.columns(3)
claimed_class = v1.selectbox("Claimed Priority Mark", ["VOICE (High)", "VIDEO (Med)", "DATA (Low)"])
tamper = v2.checkbox("Simulate Attacker Forgery / Tampering", value=False)

mark_id = {"VOICE (High)": VOICE, "VIDEO (Med)": VIDEO, "DATA (Low)": DATA}[claimed_class]
hdr = sec.header(src_id=7, mark=mark_id, seq=42, length=1000)
valid_tag = sec.make_tag(sec.SECURITY_KEY, hdr)
sent_tag = sec.forged_tag() if tamper else valid_tag
accepted = sec.verify(sec.SECURITY_KEY, hdr, sent_tag)

with v3:
    if accepted:
        st.success(f"VALID TAG (`{sent_tag.hex()[:12]}...`) → Admitted to {claimed_class}")
    else:
        st.error(f"INVALID TAG (`{sent_tag.hex()[:12]}...`) → Reclassified to DATA Queue")