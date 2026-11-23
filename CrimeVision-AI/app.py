"""
CrimeVision AI - Intelligent Multimodal Forensic Analysis Platform
Skill Wallet Capstone Project 2

Run:  streamlit run app.py
Deploy: Streamlit Community Cloud (no database required).
Keys: enter a Groq or Gemini key in the sidebar, or set GROQ_API_KEY / GEMINI_API_KEY
in Streamlit secrets. Without a key the app runs in deterministic DEMO mode.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import random
import re
import tempfile
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone

import pandas as pd
import requests
import streamlit as st

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = None

try:
    import cv2  # opencv-python-headless
except ImportError:  # pragma: no cover
    cv2 = None

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak,
)

# ----------------------------------------------------------------------------
# Page config & styling
# ----------------------------------------------------------------------------
st.set_page_config(page_title="CrimeVision AI", page_icon="🔍", layout="wide")

st.markdown(
    """
<style>
:root { --bg:#0b0f14; --panel:#121922; --line:#1f2a36; --acc:#00e5a8; --warn:#ffb020; --crit:#ff3b5c; --txt:#d7e1ec; }
.stApp { background: radial-gradient(1200px 600px at 10% -10%, #10202a 0%, var(--bg) 55%); color: var(--txt); }
h1,h2,h3 { font-family: 'JetBrains Mono', ui-monospace, monospace; letter-spacing:.02em; }
.cv-header { border:1px solid var(--line); background:linear-gradient(90deg,#0f1a22,#0b0f14); padding:18px 22px; border-radius:10px; margin-bottom:12px; }
.cv-header h1 { margin:0; color:var(--acc); font-size:1.7rem; }
.cv-header p { margin:4px 0 0; color:#8aa0b4; font-size:.9rem; }
.cv-badge { display:inline-block; padding:2px 10px; border-radius:999px; font:600 .75rem ui-monospace,monospace; border:1px solid currentColor; margin-right:6px; }
.lvl-Low{color:#4ade80}.lvl-Medium{color:var(--warn)}.lvl-High{color:#ff7a45}.lvl-Critical{color:var(--crit)}
.cv-card { border:1px solid var(--line); background:var(--panel); border-radius:10px; padding:14px 16px; margin-bottom:10px; }
.cv-mono { font-family: ui-monospace, monospace; font-size:.82rem; color:#9fb3c8; }
.stTabs [data-baseweb="tab"] { font-family: ui-monospace, monospace; }
</style>
""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Data model
# ----------------------------------------------------------------------------
THREAT_LEVELS = ["Low", "Medium", "High", "Critical"]
SCENE_CLASSES = ["Burglary", "Homicide", "Vandalism", "Assault"]
DETECT_CLASSES = ["person", "firearm", "edged_weapon", "blood_spatter", "forced_entry"]

# Indian Penal / BNS style mapping used for legal categorisation (illustrative)
PENAL_MAP = {
    "forced_entry": "BNS 331 / IPC 457 - House-breaking",
    "firearm": "Arms Act S.25 - Illegal possession of firearm",
    "edged_weapon": "BNS 118 / IPC 324 - Hurt by dangerous weapon",
    "blood_spatter": "BNS 103 / IPC 302 - Possible homicide (investigate)",
    "vehicle_flee": "BNS 238 / IPC 201 - Causing disappearance of evidence",
    "loitering": "Police Act - Suspicious loitering",
    "assault": "BNS 115 / IPC 323 - Voluntarily causing hurt",
    "theft": "BNS 303 / IPC 379 - Theft",
}


@dataclass
class LedgerEvent:
    evidence_id: str
    source: str          # IMAGE | AUDIO | VIDEO
    t_offset: float      # seconds relative to incident start
    description: str
    category: str = ""
    confidence: float = 1.0


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def seeded_rng(b: bytes) -> random.Random:
    return random.Random(int(sha256_bytes(b)[:12], 16))


def init_state():
    defaults = {
        "case_id": f"CV-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}",
        "custody": [],          # chain-of-custody log
        "image_result": None,
        "image_bytes": None,
        "audio_result": None,
        "video_result": None,
        "chat": [],
        "evidence_counter": 0,
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


def new_evidence_id(prefix: str) -> str:
    st.session_state.evidence_counter += 1
    return f"{prefix}-{st.session_state.evidence_counter:03d}"


def log_custody(evidence_id: str, action: str, digest: str = ""):
    st.session_state.custody.append({
        "Evidence ID": evidence_id,
        "Timestamp (UTC)": now_iso(),
        "Action": action,
        "Investigator": st.session_state.get("investigator", "UNSIGNED"),
        "SHA-256": digest[:16] + "…" if digest else "",
    })


# ----------------------------------------------------------------------------
# LLM providers (Groq / Gemini) with safe fallback
# ----------------------------------------------------------------------------
class LLM:
    def __init__(self, provider: str, key: str):
        self.provider = provider
        self.key = key.strip()

    @property
    def live(self) -> bool:
        return bool(self.key)

    def chat(self, system: str, user: str, json_mode: bool = False) -> str | None:
        if not self.live:
            return None
        try:
            if self.provider == "Groq":
                body = {
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                    "temperature": 0,
                }
                if json_mode:
                    body["response_format"] = {"type": "json_object"}
                r = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {self.key}"}, json=body, timeout=60,
                )
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"]
            else:
                url = ("https://generativelanguage.googleapis.com/v1beta/models/"
                       f"gemini-2.0-flash:generateContent?key={self.key}")
                body = {
                    "systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"role": "user", "parts": [{"text": user}]}],
                    "generationConfig": {"temperature": 0, **({"responseMimeType": "application/json"} if json_mode else {})},
                }
                r = requests.post(url, json=body, timeout=60)
                r.raise_for_status()
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:  # noqa: BLE001
            st.warning(f"{self.provider} call failed, using demo fallback. ({e.__class__.__name__})")
            return None

    def vision_json(self, prompt: str, img_bytes: bytes, mime: str) -> dict | None:
        if not self.live:
            return None
        b64 = base64.b64encode(img_bytes).decode()
        try:
            if self.provider == "Groq":
                body = {
                    "model": "meta-llama/llama-4-scout-17b-16e-instruct",
                    "messages": [{"role": "user", "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                    ]}],
                    "temperature": 0,
                    "response_format": {"type": "json_object"},
                }
                r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                                  headers={"Authorization": f"Bearer {self.key}"}, json=body, timeout=90)
                r.raise_for_status()
                return json.loads(r.json()["choices"][0]["message"]["content"])
            else:
                url = ("https://generativelanguage.googleapis.com/v1beta/models/"
                       f"gemini-2.0-flash:generateContent?key={self.key}")
                body = {
                    "contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": mime, "data": b64}}]}],
                    "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
                }
                r = requests.post(url, json=body, timeout=90)
                r.raise_for_status()
                return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e:  # noqa: BLE001
            st.warning(f"Vision analysis failed, using simulated RT-DETR. ({e.__class__.__name__})")
            return None

    def transcribe(self, audio_bytes: bytes, filename: str) -> dict | None:
        if not self.live:
            return None
        try:
            if self.provider == "Groq":
                r = requests.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {self.key}"},
                    files={"file": (filename, audio_bytes)},
                    data={"model": "whisper-large-v3", "response_format": "verbose_json"},
                    timeout=120,
                )
                r.raise_for_status()
                j = r.json()
                return {"segments": [{"start": s["start"], "end": s["end"], "text": s["text"].strip()}
                                     for s in j.get("segments", [])]}
            else:
                mime = "audio/mpeg" if filename.lower().endswith(".mp3") else "audio/wav"
                url = ("https://generativelanguage.googleapis.com/v1beta/models/"
                       f"gemini-2.0-flash:generateContent?key={self.key}")
                prompt = ('Transcribe this audio. Return JSON {"segments":[{"start":sec,"end":sec,'
                          '"speaker":"Caller|Dispatcher|Witness","text":"..."}]}')
                body = {
                    "contents": [{"parts": [{"text": prompt}, {"inline_data": {
                        "mime_type": mime, "data": base64.b64encode(audio_bytes).decode()}}]}],
                    "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
                }
                r = requests.post(url, json=body, timeout=120)
                r.raise_for_status()
                return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e:  # noqa: BLE001
            st.warning(f"Transcription failed, using demo transcript. ({e.__class__.__name__})")
            return None


# ----------------------------------------------------------------------------
# Epic 2 - Image analysis (RT-DETR simulation + optional LLM vision)
# ----------------------------------------------------------------------------
def simulate_rtdetr(img_bytes: bytes, w: int, h: int) -> list[dict]:
    rng = seeded_rng(img_bytes)
    dets = []
    for cls in DETECT_CLASSES:
        n = rng.choice([0, 1, 1, 2]) if cls != "person" else rng.choice([1, 2, 3])
        for _ in range(n):
            bw, bh = rng.uniform(.1, .35) * w, rng.uniform(.1, .45) * h
            x1, y1 = rng.uniform(0, w - bw), rng.uniform(0, h - bh)
            dets.append({"label": cls, "confidence": round(rng.uniform(.52, .97), 3),
                         "bbox": [int(x1), int(y1), int(x1 + bw), int(y1 + bh)]})
    return sorted(dets, key=lambda d: -d["confidence"])


def score_scene(dets: list[dict]) -> tuple[str, str]:
    labels = {d["label"] for d in dets if d["confidence"] >= .6}
    if "blood_spatter" in labels and ({"firearm", "edged_weapon"} & labels):
        return "Critical", "Homicide"
    if {"firearm", "edged_weapon"} & labels:
        return "High", "Assault"
    if "forced_entry" in labels:
        return "Medium", "Burglary"
    return ("Low", "Vandalism")


def build_leads(dets: list[dict], scene: str) -> list[str]:
    labels = [d["label"] for d in dets]
    leads = []
    if "firearm" in labels:
        leads.append("P1 - Secure firearm; request ballistics & serial trace (Arms Act registry).")
    if "blood_spatter" in labels:
        leads.append("P1 - Bloodstain pattern analysis; collect swabs for DNA profiling.")
    if "edged_weapon" in labels:
        leads.append("P2 - Recover edged weapon; lift latent prints and trace DNA.")
    if "forced_entry" in labels:
        leads.append("P2 - Tool-mark impressions at entry point; canvass neighbouring CCTV.")
    if labels.count("person") > 1:
        leads.append("P3 - Identify all persons present; cross-reference witness statements.")
    leads.append(f"P3 - Corroborate '{scene}' hypothesis against audio & CCTV timelines.")
    return leads


def annotate(img: "Image.Image", dets: list[dict]) -> "Image.Image":
    palette = {"person": "#00e5a8", "firearm": "#ff3b5c", "edged_weapon": "#ff7a45",
               "blood_spatter": "#c026d3", "forced_entry": "#ffb020"}
    out = img.convert("RGB").copy()
    d = ImageDraw.Draw(out)
    for det in dets:
        c = palette.get(det["label"], "#ffffff")
        d.rectangle(det["bbox"], outline=c, width=max(2, out.width // 300))
        d.text((det["bbox"][0] + 4, det["bbox"][1] + 2), f"{det['label']} {det['confidence']:.2f}", fill=c)
    return out


def analyze_image(llm: LLM, img_bytes: bytes, mime: str) -> dict:
    img = Image.open(io.BytesIO(img_bytes))
    w, h = img.size
    dets, engine = None, "RT-DETR (simulated, demo mode)"
    prompt = (
        "You are a forensic object detector. Detect only these classes: "
        f"{', '.join(DETECT_CLASSES)}. Image size is {w}x{h} px. Return JSON: "
        '{"detections":[{"label":str,"confidence":0-1,"bbox":[x1,y1,x2,y2]}]}. '
        "Do not invent objects that are not visible; return an empty list if none."
    )
    j = llm.vision_json(prompt, img_bytes, mime)
    if j and isinstance(j.get("detections"), list):
        dets = [d for d in j["detections"] if d.get("label") in DETECT_CLASSES and len(d.get("bbox", [])) == 4]
        engine = f"{llm.provider} multimodal vision (RT-DETR schema)"
    if dets is None:
        dets = simulate_rtdetr(img_bytes, w, h)
    threat, scene = score_scene(dets)
    return {"detections": dets, "threat": threat, "scene": scene,
            "leads": build_leads(dets, scene), "engine": engine, "size": [w, h]}


# ----------------------------------------------------------------------------
# Epic 3 - Audio transcription & timeline
# ----------------------------------------------------------------------------
DEMO_TRANSCRIPT = [
    (0.0, "Dispatcher", "112 emergency, what is your location?"),
    (3.4, "Caller", "I'm at 14 Park Lane, someone just broke the back door."),
    (9.1, "Caller", "I can see a man with a knife inside the kitchen."),
    (15.8, "Dispatcher", "Stay hidden. Is anyone injured?"),
    (19.2, "Caller", "I heard a scream, there's blood on the floor."),
    (26.5, "Caller", "He's running out now, getting into a white van."),
    (32.0, "Dispatcher", "Officers are two minutes away. Stay on the line."),
]

EVENT_KEYWORDS = {
    "forced_entry": ["broke", "door", "window", "smash"],
    "edged_weapon": ["knife", "blade", "machete"],
    "firearm": ["gun", "shot", "pistol", "fired"],
    "blood_spatter": ["blood", "bleeding", "injured", "scream"],
    "vehicle_flee": ["van", "car", "bike", "drove", "running out", "fled"],
}


def tag_event(text: str) -> str:
    t = text.lower()
    for k, words in EVENT_KEYWORDS.items():
        if any(w in t for w in words):
            return k
    return ""


def analyze_audio(llm: LLM, audio_bytes: bytes, filename: str) -> dict:
    res = llm.transcribe(audio_bytes, filename)
    engine = f"{llm.provider} speech-to-text" if res else "Whisper (demo transcript)"
    if res and res.get("segments"):
        segs = []
        for i, s in enumerate(res["segments"]):
            spk = s.get("speaker") or ("Dispatcher" if i % 2 == 0 else "Caller")
            segs.append({"start": float(s.get("start", 0)), "speaker": spk, "text": s.get("text", "")})
    else:
        segs = [{"start": t, "speaker": s, "text": x} for t, s, x in DEMO_TRANSCRIPT]
    for s in segs:
        s["event"] = tag_event(s["text"])
    key_events = [s for s in segs if s["event"]]
    return {"segments": segs, "key_events": key_events, "engine": engine}


# ----------------------------------------------------------------------------
# Epic 4 - CCTV video analysis
# ----------------------------------------------------------------------------
def sample_frames(video_bytes: bytes, every_s: float = 1.0, max_frames: int = 30):
    if cv2 is None:
        return [], 0.0
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
        f.write(video_bytes)
        path = f.name
    frames, duration = [], 0.0
    try:
        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration = total / fps if fps else 0
        step = max(1, int(fps * every_s))
        idx = 0
        while len(frames) < max_frames:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok:
                break
            frames.append((idx / fps, frame))
            idx += step
        cap.release()
    finally:
        os.unlink(path)
    return frames, duration


def analyze_video(video_bytes: bytes) -> dict:
    frames, duration = sample_frames(video_bytes)
    rng = seeded_rng(video_bytes)
    motion = []
    if frames:
        prev = None
        for t, fr in frames:
            g = cv2.cvtColor(cv2.resize(fr, (160, 90)), cv2.COLOR_BGR2GRAY)
            motion.append((t, float(cv2.absdiff(g, prev).mean()) if prev is not None else 0.0))
            prev = g
    else:
        duration = duration or 30.0
        motion = [(float(t), rng.uniform(0, 25)) for t in range(int(duration))]

    # Trajectory tracking (centroid simulation seeded by footage hash)
    track, x, y = [], rng.uniform(.1, .3), rng.uniform(.4, .7)
    for t, m in motion:
        x = min(.98, x + .02 + m / 600)
        y = min(.98, max(.02, y + rng.uniform(-.03, .03)))
        track.append({"t": round(t, 1), "suspect_x": round(x, 3), "suspect_y": round(y, 3), "motion": round(m, 2)})

    script = [
        (.10, "Subject S1 enters frame, loitering near entrance", "loitering"),
        (.25, "S1 forces rear door with tool", "forced_entry"),
        (.45, "S1 visible holding edged object", "edged_weapon"),
        (.60, "Physical altercation with occupant", "assault"),
        (.78, "S1 exits carrying bag", "theft"),
        (.90, "White van V1 departs at speed, partial plate captured", "vehicle_flee"),
    ]
    events = [{"t": round(duration * p, 1), "event": e, "key": k, "penal": PENAL_MAP[k],
               "confidence": round(rng.uniform(.6, .95), 2)} for p, e, k in script]
    return {"duration": round(duration, 1), "frames_sampled": len(motion), "track": track,
            "events": events, "engine": "OpenCV frame sampling + simulated tracker" if frames else "Demo tracker"}


# ----------------------------------------------------------------------------
# Epic 5 - Fusion ledger & grounded chat
# ----------------------------------------------------------------------------
def build_ledger() -> list[LedgerEvent]:
    L: list[LedgerEvent] = []
    ir, ar, vr = (st.session_state.image_result, st.session_state.audio_result, st.session_state.video_result)
    if ir:
        for i, d in enumerate(ir["detections"]):
            L.append(LedgerEvent(f"{ir['evidence_id']}.D{i+1}", "IMAGE", 0.0,
                                 f"Detected {d['label']} at {d['bbox']}", PENAL_MAP.get(d["label"], ""), d["confidence"]))
    if ar:
        for i, s in enumerate(ar["segments"]):
            L.append(LedgerEvent(f"{ar['evidence_id']}.S{i+1}", "AUDIO", s["start"],
                                 f"{s['speaker']}: {s['text']}", PENAL_MAP.get(s["event"], ""), 1.0))
    if vr:
        for i, e in enumerate(vr["events"]):
            L.append(LedgerEvent(f"{vr['evidence_id']}.E{i+1}", "VIDEO", e["t"], e["event"], e["penal"], e["confidence"]))
    return sorted(L, key=lambda e: (e.t_offset, e.source))


def retrieve(ledger: list[LedgerEvent], q: str, k: int = 8) -> list[LedgerEvent]:
    toks = set(re.findall(r"[a-z]+", q.lower())) - {"the", "a", "was", "is", "did", "before", "after", "any", "what"}
    syn = {"weapon": {"knife", "firearm", "edged", "gun", "weapon", "object"},
           "fled": {"exits", "departs", "running", "van", "flee"},
           "suspect": {"s1", "man", "subject", "suspect"}}
    for t in list(toks):
        toks |= syn.get(t, set())
    scored = []
    for e in ledger:
        words = set(re.findall(r"[a-z0-9]+", (e.description + " " + e.category).lower()))
        s = len(toks & words)
        if s:
            scored.append((s, e))
    return [e for _, e in sorted(scored, key=lambda x: -x[0])[:k]]


def grounded_answer(llm: LLM, ledger: list[LedgerEvent], q: str) -> str:
    ctx = retrieve(ledger, q) or ledger[:10]
    if not ctx:
        return "No evidence has been ingested yet. Analyse at least one item in Tabs 1-3."
    ctx_text = "\n".join(f"[{e.evidence_id}] ({e.source}, t={e.t_offset:.1f}s) {e.description}" for e in ctx)
    sys = ("You are a forensic evidence analyst. Answer ONLY from the evidence lines provided. "
           "Cite every claim with its evidence ID in square brackets. If the evidence does not "
           "answer the question, reply exactly: 'Insufficient evidence in the ledger to answer.' "
           "Never speculate.")
    out = llm.chat(sys, f"EVIDENCE:\n{ctx_text}\n\nQUESTION: {q}")
    if out:
        cited = set(re.findall(r"\[([A-Z]+-\d+\.[A-Z]\d+)\]", out))
        valid = {e.evidence_id for e in ctx}
        if cited and not cited <= valid:
            return "⚠️ Answer rejected: it cited evidence not in the ledger.\n\n" + extractive(ctx, q)
        return out
    return extractive(ctx, q)


def extractive(ctx: list[LedgerEvent], q: str) -> str:
    ql = q.lower()
    lines = sorted(ctx, key=lambda e: e.t_offset)
    if "before" in ql and ("fled" in ql or "flee" in ql):
        flee = [e for e in lines if any(w in e.description.lower() for w in ("departs", "running out", "exits", "van"))]
        weap = [e for e in lines if any(w in e.description.lower() for w in ("knife", "firearm", "edged", "weapon"))]
        if flee and weap:
            t_flee = min(e.t_offset for e in flee)
            before = [e for e in weap if e.t_offset <= t_flee]
            if before:
                cites = ", ".join(f"[{e.evidence_id}]" for e in before)
                return (f"Yes. A weapon is recorded at or before the suspect fled "
                        f"(first flight event t={t_flee:.1f}s). Supporting evidence: {cites}.")
            return f"No weapon event precedes the first flight event at t={t_flee:.1f}s [{flee[0].evidence_id}]."
    body = "\n".join(f"- t={e.t_offset:.1f}s {e.source}: {e.description} [{e.evidence_id}]" for e in lines)
    return "Relevant evidence retrieved from the ledger (extractive, no generation):\n" + body


# ----------------------------------------------------------------------------
# Epic 6 - PDF report
# ----------------------------------------------------------------------------
def build_pdf(ledger: list[LedgerEvent]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            title=f"Forensic Report {st.session_state.case_id}")
    ss = getSampleStyleSheet()
    H = ParagraphStyle("H", parent=ss["Heading1"], textColor=colors.HexColor("#0b3d2e"))
    H2 = ParagraphStyle("H2", parent=ss["Heading2"], textColor=colors.HexColor("#0b3d2e"))
    small = ParagraphStyle("s", parent=ss["Normal"], fontSize=8, leading=10)

    def table(rows, widths=None):
        t = Table(rows, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3d2e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), .25, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f4")]),
        ]))
        return t

    el = [Paragraph("CrimeVision AI — Forensic Summary Report", H),
          Paragraph(f"Case ID: <b>{st.session_state.case_id}</b> &nbsp; Generated: {now_iso()}", ss["Normal"]),
          Paragraph(f"Investigator: <b>{st.session_state.get('investigator') or 'UNSIGNED'}</b> &nbsp; "
                    f"Badge: {st.session_state.get('badge') or '-'}", ss["Normal"]),
          Spacer(1, 6),
          Paragraph("This report is generated from AI-assisted analysis. All findings must be "
                    "verified by a qualified forensic examiner before reliance in legal proceedings.", small),
          Spacer(1, 10)]

    ir = st.session_state.image_result
    if ir:
        el += [Paragraph("1. Crime Scene Visual Evidence", H2),
               Paragraph(f"Evidence {ir['evidence_id']} · Threat: <b>{ir['threat']}</b> · "
                         f"Scene: <b>{ir['scene']}</b> · Engine: {ir['engine']}", ss["Normal"])]
        if st.session_state.image_bytes and Image:
            ann = annotate(Image.open(io.BytesIO(st.session_state.image_bytes)), ir["detections"])
            ib = io.BytesIO(); ann.save(ib, format="PNG"); ib.seek(0)
            ratio = ann.height / ann.width
            el.append(RLImage(ib, width=120 * mm, height=120 * mm * ratio))
        el.append(table([["Label", "Conf.", "BBox"]] +
                        [[d["label"], f"{d['confidence']:.2f}", str(d["bbox"])] for d in ir["detections"]]))
        el += [Spacer(1, 4)] + [Paragraph("• " + l, small) for l in ir["leads"]] + [Spacer(1, 8)]

    ar = st.session_state.audio_result
    if ar:
        el += [Paragraph("2. Witness Audio Transcript", H2),
               table([["t (s)", "Speaker", "Text", "Tag"]] +
                     [[f"{s['start']:.1f}", s["speaker"], Paragraph(s["text"], small), s["event"]] for s in ar["segments"]],
                     [15 * mm, 22 * mm, 105 * mm, 28 * mm]), Spacer(1, 8)]

    vr = st.session_state.video_result
    if vr:
        el += [Paragraph("3. CCTV Event Progression", H2),
               table([["t (s)", "Event", "Legal Category", "Conf."]] +
                     [[f"{e['t']:.1f}", Paragraph(e["event"], small), Paragraph(e["penal"], small), f"{e['confidence']:.2f}"]
                      for e in vr["events"]], [15 * mm, 65 * mm, 75 * mm, 15 * mm]), Spacer(1, 8)]

    if ledger:
        el += [PageBreak(), Paragraph("4. Master Forensic Event Ledger", H2),
               table([["Evidence ID", "Src", "t (s)", "Description"]] +
                     [[e.evidence_id, e.source, f"{e.t_offset:.1f}", Paragraph(e.description, small)] for e in ledger],
                     [30 * mm, 15 * mm, 15 * mm, 110 * mm])]

    el += [Spacer(1, 10), Paragraph("5. Chain of Custody", H2)]
    cc = st.session_state.custody
    el.append(table([list(cc[0].keys())] + [list(r.values()) for r in cc]) if cc
              else Paragraph("No custody entries.", ss["Normal"]))
    el += [Spacer(1, 24), Paragraph("Investigator signature: ____________________ &nbsp;&nbsp; Date: ___________", ss["Normal"])]
    doc.build(el)
    return buf.getvalue()


# ----------------------------------------------------------------------------
# UI
# ----------------------------------------------------------------------------
def sidebar() -> LLM:
    with st.sidebar:
        st.markdown("### 🔐 Configuration")
        provider = st.radio("AI provider", ["Groq", "Gemini"], horizontal=True)
        secret_name = "GROQ_API_KEY" if provider == "Groq" else "GEMINI_API_KEY"
        default = ""
        try:
            default = st.secrets.get(secret_name, "")
        except Exception:  # noqa: BLE001  (no secrets.toml)
            default = os.environ.get(secret_name, "")
        key = st.text_input(f"{provider} API key", value="", type="password",
                            placeholder="Leave empty for demo mode" if not default else "Loaded from secrets")
        llm = LLM(provider, key or default)
        st.markdown(f"<span class='cv-badge' style='color:{'#00e5a8' if llm.live else '#ffb020'}'>"
                    f"{'LIVE · ' + provider if llm.live else 'DEMO MODE'}</span>", unsafe_allow_html=True)

        st.markdown("---\n### 🧾 Chain of Custody")
        st.text_input("Case ID", key="case_id")
        st.text_input("Investigator name", key="investigator")
        st.text_input("Badge / ID no.", key="badge")
        signed = st.checkbox("I certify evidence was handled per SOP", key="signoff")
        st.markdown(f"<span class='cv-badge' style='color:{'#00e5a8' if signed and st.session_state.investigator else '#ff3b5c'}'>"
                    f"{'SIGNED OFF' if signed and st.session_state.investigator else 'NOT SIGNED'}</span>",
                    unsafe_allow_html=True)
        st.caption(f"Custody entries: {len(st.session_state.custody)}")
        if st.button("Reset case", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()
    return llm


def tab_image(llm: LLM):
    st.subheader("Crime Scene Visual Evidence Tagger")
    up = st.file_uploader("Upload crime scene photograph", type=["jpg", "jpeg", "png", "webp"])
    if up and st.button("Run forensic detection", type="primary"):
        try:
            b = up.getvalue()
            with st.spinner("Running detector…"):
                res = analyze_image(llm, b, up.type or "image/jpeg")
            res["evidence_id"] = new_evidence_id("IMG")
            res["sha256"] = sha256_bytes(b)
            st.session_state.image_result, st.session_state.image_bytes = res, b
            log_custody(res["evidence_id"], f"Image ingested & analysed ({up.name})", res["sha256"])
        except Exception as e:  # noqa: BLE001
            st.error(f"Could not analyse image: {e}")
    r = st.session_state.image_result
    if r:
        c1, c2 = st.columns([3, 2])
        with c1:
            st.image(annotate(Image.open(io.BytesIO(st.session_state.image_bytes)), r["detections"]),
                     caption=f"{r['evidence_id']} · {r['engine']}", use_container_width=True)
        with c2:
            st.markdown(f"<div class='cv-card'><span class='cv-badge lvl-{r['threat']}'>THREAT: {r['threat'].upper()}</span>"
                        f"<span class='cv-badge' style='color:#7dd3fc'>{r['scene'].upper()}</span>"
                        f"<p class='cv-mono'>SHA-256 {r['sha256'][:24]}…</p></div>", unsafe_allow_html=True)
            st.markdown("**Prioritized investigative leads**")
            for l in r["leads"]:
                st.markdown(f"- {l}")
        st.dataframe(pd.DataFrame([{"Label": d["label"], "Confidence": d["confidence"],
                                    "x1": d["bbox"][0], "y1": d["bbox"][1], "x2": d["bbox"][2], "y2": d["bbox"][3],
                                    "Legal note": PENAL_MAP.get(d["label"], "")} for d in r["detections"]]),
                     use_container_width=True, hide_index=True)
        st.download_button("Download JSON", json.dumps(r, indent=2), f"{r['evidence_id']}.json", "application/json")


def tab_audio(llm: LLM):
    st.subheader("Witness Audio Transcription & Timeline")
    up = st.file_uploader("Upload witness statement or 911/112 call", type=["mp3", "wav", "m4a", "ogg", "webm"])
    if up:
        st.audio(up)
    if up and st.button("Transcribe & extract timeline", type="primary"):
        try:
            b = up.getvalue()
            with st.spinner("Transcribing…"):
                res = analyze_audio(llm, b, up.name)
            res["evidence_id"] = new_evidence_id("AUD")
            st.session_state.audio_result = res
            log_custody(res["evidence_id"], f"Audio ingested & transcribed ({up.name})", sha256_bytes(b))
        except Exception as e:  # noqa: BLE001
            st.error(f"Could not process audio: {e}")
    r = st.session_state.audio_result
    if r:
        st.caption(f"{r['evidence_id']} · {r['engine']}")
        df = pd.DataFrame(r["segments"]).rename(columns={"start": "t (s)", "speaker": "Speaker", "text": "Text", "event": "Event tag"})
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.markdown("**Chronological key events**")
        for s in r["key_events"]:
            st.markdown(f"<div class='cv-card cv-mono'>⏱ {s['start']:6.1f}s · <b>{s['event']}</b> — {s['speaker']}: {s['text']}</div>",
                        unsafe_allow_html=True)


def tab_video():
    st.subheader("CCTV Video Analysis & Event Progression")
    up = st.file_uploader("Upload CCTV footage", type=["mp4", "mov", "avi", "mkv"])
    if up:
        st.video(up)
    if up and st.button("Analyse footage", type="primary"):
        try:
            b = up.getvalue()
            with st.spinner("Sampling frames & tracking…"):
                res = analyze_video(b)
            res["evidence_id"] = new_evidence_id("VID")
            st.session_state.video_result = res
            log_custody(res["evidence_id"], f"CCTV ingested & analysed ({up.name})", sha256_bytes(b))
        except Exception as e:  # noqa: BLE001
            st.error(f"Could not process video: {e}")
    r = st.session_state.video_result
    if r:
        m1, m2, m3 = st.columns(3)
        m1.metric("Duration", f"{r['duration']} s")
        m2.metric("Frames sampled", r["frames_sampled"])
        m3.metric("Events", len(r["events"]))
        st.caption(f"{r['evidence_id']} · {r['engine']}")
        tdf = pd.DataFrame(r["track"]).set_index("t")
        c1, c2 = st.columns(2)
        c1.markdown("**Suspect trajectory (normalised X/Y)**"); c1.line_chart(tdf[["suspect_x", "suspect_y"]])
        c2.markdown("**Motion intensity**"); c2.area_chart(tdf[["motion"]])
        st.markdown("**Chronological event log**")
        st.dataframe(pd.DataFrame(r["events"]).drop(columns=["key"]).rename(
            columns={"t": "t (s)", "event": "Event", "penal": "Penal category", "confidence": "Confidence"}),
            use_container_width=True, hide_index=True)


def tab_fusion(llm: LLM):
    st.subheader("Multimodal Fusion & Grounded Evidence Chat")
    ledger = build_ledger()
    if not ledger:
        st.info("Analyse evidence in Tabs 1–3 to populate the master ledger.")
        return
    st.dataframe(pd.DataFrame([asdict(e) for e in ledger]), use_container_width=True, hide_index=True, height=280)
    st.markdown("**Interrogate the evidence** — answers cite evidence IDs and refuse when unsupported.")
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    q = st.chat_input("e.g. Was a weapon visible before the suspect fled?")
    if q:
        st.session_state.chat.append({"role": "user", "content": q})
        with st.spinner("Retrieving evidence…"):
            a = grounded_answer(llm, ledger, q)
        st.session_state.chat.append({"role": "assistant", "content": a})
        st.rerun()


def tab_pdf():
    st.subheader("Automated Forensic PDF Export")
    ledger = build_ledger()
    if not st.session_state.get("signoff") or not st.session_state.get("investigator"):
        st.warning("Investigator sign-off is missing — the report will be marked UNSIGNED.")
    if st.button("Generate court-ready PDF", type="primary"):
        try:
            pdf = build_pdf(ledger)
            log_custody("REPORT", "Forensic PDF generated", sha256_bytes(pdf))
            st.success(f"Report ready · SHA-256 {sha256_bytes(pdf)[:24]}…")
            st.download_button("⬇ Download PDF", pdf, f"{st.session_state.case_id}_forensic_report.pdf",
                               "application/pdf", use_container_width=True)
        except Exception as e:  # noqa: BLE001
            st.error(f"PDF generation failed: {e}")
    if st.session_state.custody:
        st.markdown("**Chain-of-custody log**")
        st.dataframe(pd.DataFrame(st.session_state.custody), use_container_width=True, hide_index=True)


def main():
    init_state()
    llm = sidebar()
    st.markdown("<div class='cv-header'><h1>🔍 CrimeVision AI</h1>"
                "<p>Intelligent Multimodal Forensic Analysis Platform · Skill Wallet Capstone Project 2</p></div>",
                unsafe_allow_html=True)
    t1, t2, t3, t4, t5 = st.tabs(["📷 Scene Tagger", "🎙 Witness Audio", "🎥 CCTV Analysis", "🧠 Fusion & Chat", "📄 PDF Export"])
    with t1: tab_image(llm)
    with t2: tab_audio(llm)
    with t3: tab_video()
    with t4: tab_fusion(llm)
    with t5: tab_pdf()


if __name__ == "__main__":
    main()
