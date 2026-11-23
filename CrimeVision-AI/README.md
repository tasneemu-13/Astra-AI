# CrimeVision AI

Intelligent Multimodal Forensic Analysis Platform (Skill Wallet Capstone Project 2).

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
1. Push this folder to GitHub.
2. New app → select `app.py`.
3. Optional: add `GROQ_API_KEY` or `GEMINI_API_KEY` under App settings → Secrets.

Without a key the app runs in demo mode (seeded simulated RT-DETR, demo transcript, simulated tracker).

## Tabs
1. Scene Tagger: detection, threat level, scene class, leads
2. Witness Audio: Whisper transcription, speaker tags, timeline
3. CCTV Analysis: frame sampling, trajectory, penal-category event log
4. Fusion & Chat: master ledger and evidence-cited chat
5. PDF Export: ReportLab report with chain of custody
