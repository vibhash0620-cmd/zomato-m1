"""Nocturne Gourmand dark theme (from the Stitch design system)."""

from __future__ import annotations

import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400..700;1,400..700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --base: #0c0e12;
  --s1: #12151b;
  --s2: #1a1f29;
  --s3: #222834;
  --stroke: #2c3444;
  --stroke-hi: #363f52;
  --amber: #f97316;
  --amber-press: #e65c00;
  --flame: #fb923c;
  --text: #f8fafc;
  --text-2: #cbd5e1;
  --muted: #64748b;
  --ok: #10b981;
  --warn: #f59e0b;
  --crit: #ef4444;
  --serif: "Playfair Display", Georgia, serif;
  --sans: "Plus Jakarta Sans", system-ui, sans-serif;
}

html, body, [class*="css"], .stApp { font-family: var(--sans); }

.stApp {
  background:
    radial-gradient(ellipse 60% 40% at 25% -5%, rgba(249,115,22,0.07), transparent 70%),
    var(--base);
}
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer[data-testid="stFooter"], div[data-testid="stToolbar"] { visibility: hidden; }
section[data-testid="stSidebar"] { display: none; }

.block-container {
  max-width: 1360px;
  padding: 1rem 2rem 3rem;
}

/* ---------- Header / footer ---------- */
.bm-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.9rem 1.25rem; margin-bottom: 1.5rem;
  background: rgba(18,21,27,0.85);
  border: 1px solid var(--stroke); border-radius: 1rem;
  backdrop-filter: blur(16px);
  box-shadow: 0 12px 32px -6px rgba(0,0,0,0.55), 0 0 0 1px rgba(249,115,22,0.08);
}
.bm-brand { display: flex; align-items: center; gap: 0.75rem; }
.bm-logo {
  display: inline-flex; align-items: center; justify-content: center;
  width: 38px; height: 38px; border-radius: 10px;
  background: rgba(249,115,22,0.14); color: var(--flame);
  border: 1px solid rgba(249,115,22,0.3);
}
.bm-brand-name { font-family: var(--serif); font-size: 1.5rem; font-weight: 600; color: var(--flame); line-height: 1; }
.bm-brand-name.small { font-size: 1.15rem; }
.bm-brand-tag {
  font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--muted); margin-top: 4px;
}
.bm-footer {
  display: flex; justify-content: space-between; align-items: flex-end; gap: 2rem; flex-wrap: wrap;
  margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid var(--stroke);
}
.bm-footer .quote { font-family: var(--serif); font-style: italic; color: var(--text-2); margin: 0.4rem 0 0; font-size: 0.95rem; }
.bm-footer .fine { color: var(--muted); font-size: 0.75rem; max-width: 420px; margin: 0; text-align: right; }
.chip-ai {
  font-family: var(--sans); font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--flame); background: rgba(249,115,22,0.15); padding: 2px 8px; border-radius: 999px; margin-left: 6px;
}

/* ---------- Pills / labels ---------- */
.status-pill {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 12px; border-radius: 999px;
  font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  background: var(--base); border: 1px solid var(--stroke);
}
.status-pill i { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.status-pill.live { color: var(--ok); }
.status-pill.live i { background: var(--ok); box-shadow: 0 0 0 0 rgba(16,185,129,0.6); animation: pulse 2s infinite; }
.status-pill.idle { color: var(--warn); }
.status-pill.idle i { background: var(--warn); }
.status-pill.small { padding: 3px 9px; }
@keyframes pulse { 70% { box-shadow: 0 0 0 7px rgba(16,185,129,0); } 100% { box-shadow: 0 0 0 0 rgba(16,185,129,0); } }

.label-caps { font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }
.label-caps.accent { color: var(--flame); }
.label-caps.muted { color: var(--muted); margin-top: 1.25rem; }

.pill {
  display: inline-flex; align-items: center; padding: 4px 11px; border-radius: 999px;
  font-size: 12px; font-weight: 600; color: var(--text-2);
  background: var(--s1); border: 1px solid var(--stroke);
}
.pill.accent { color: var(--flame); background: rgba(249,115,22,0.12); border-color: rgba(249,115,22,0.4); }
.pill.warn { color: var(--warn); background: rgba(245,158,11,0.1); border-color: rgba(245,158,11,0.35); }
.pill.hint { color: var(--text-2); }

/* ---------- Preference panel (st.form) ---------- */
div[data-testid="stForm"] {
  position: relative; overflow: hidden;
  background: var(--s1); border: 1px solid var(--stroke); border-radius: 1.5rem;
  padding: 1.5rem 1.5rem 1.25rem;
  box-shadow: 0 8px 24px -4px rgba(0,0,0,0.45);
}
div[data-testid="stForm"]::before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
  background: linear-gradient(90deg, transparent, var(--amber), transparent); opacity: 0.6;
}
.panel-head { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.25rem; }
.panel-title { font-family: var(--serif); font-size: 1.35rem; font-weight: 500; color: var(--text); }
.panel-sub { font-size: 12px; color: var(--muted); margin-top: 2px; }

div[data-testid="stForm"] [data-testid="stWidgetLabel"] p {
  color: var(--text) !important; font-size: 12px !important; font-weight: 600 !important;
  letter-spacing: 0.02em;
}
div[data-testid="stForm"] [data-baseweb="select"] > div,
div[data-testid="stForm"] [data-baseweb="input"] > div,
div[data-testid="stForm"] [data-baseweb="base-input"],
div[data-testid="stForm"] textarea {
  background-color: var(--base) !important;
  border: 1px solid var(--stroke) !important;
  border-radius: 8px !important;
  color: var(--text) !important;
}
div[data-testid="stForm"] [data-baseweb="select"] > div { min-height: 44px; }
div[data-testid="stForm"] [data-baseweb="select"] > div:hover,
div[data-testid="stForm"] textarea:hover { border-color: var(--stroke-hi) !important; }
div[data-testid="stForm"] [data-baseweb="select"] > div:focus-within,
div[data-testid="stForm"] [data-baseweb="input"] > div:focus-within,
div[data-testid="stForm"] textarea:focus {
  border-color: var(--amber) !important;
  box-shadow: 0 0 0 3px rgba(249,115,22,0.15) !important;
}
div[data-testid="stForm"] textarea::placeholder { color: var(--muted); }

/* Budget radio → segmented control */
div[data-testid="stForm"] div[role="radiogroup"] {
  display: grid !important; grid-template-columns: repeat(4, 1fr) !important; gap: 4px;
  width: 100% !important; max-width: 100% !important;
  padding: 4px; background: var(--base); border: 1px solid var(--stroke); border-radius: 999px;
}
div[data-testid="stForm"] div[role="radiogroup"] > div { width: 100%; margin: 0 !important; }
div[data-testid="stForm"] div[role="radiogroup"] label {
  display: flex; width: 100%; margin: 0; justify-content: center; padding: 7px 4px; border-radius: 999px;
  border: 1px solid transparent; cursor: pointer; transition: all 0.15s ease;
}
div[data-testid="stForm"] div[role="radiogroup"] label > div { width: 100%; justify-content: center; }
/* hide the radio circle, keep the text */
div[data-testid="stForm"] div[role="radiogroup"] label > div > div:first-child { display: none !important; }
div[data-testid="stForm"] div[role="radiogroup"] label > div > div:last-child { margin: 0 !important; width: 100%; }
div[data-testid="stForm"] div[role="radiogroup"] label p {
  color: #94a3b8 !important; font-size: 12px !important; font-weight: 500 !important; text-align: center;
}
div[data-testid="stForm"] div[role="radiogroup"] label:hover p { color: var(--text) !important; }
div[data-testid="stForm"] div[role="radiogroup"] label:has(input:checked) {
  background: var(--s2); border-color: var(--stroke-hi); box-shadow: 0 2px 8px rgba(0,0,0,0.4);
}
div[data-testid="stForm"] div[role="radiogroup"] label:has(input:checked) p {
  color: var(--flame) !important; font-weight: 700 !important;
}
div[data-testid="stRadio"],
div[data-testid="stElementContainer"]:has(> div[data-testid="stRadio"]) { width: 100% !important; }
div[data-testid="stFormSubmitButton"], div[data-testid="stFormSubmitButton"] > div { width: 100%; }
div[data-testid="stFormSubmitButton"] button { width: 100% !important; }

/* Slider */
div[data-testid="stForm"] [data-testid="stSlider"] [role="slider"] {
  background: var(--text); border: 2px solid var(--amber); box-shadow: 0 2px 8px rgba(0,0,0,0.6);
}
div[data-testid="stForm"] [data-testid="stSlider"] [data-testid="stThumbValue"] { color: var(--flame); font-weight: 700; }
div[data-testid="stForm"] [data-testid="stTickBarMin"],
div[data-testid="stForm"] [data-testid="stTickBarMax"] { color: var(--muted); }

/* Buttons */
div[data-testid="stForm"] button[kind="primaryFormSubmit"],
div[data-testid="stForm"] button[data-testid="stBaseButton-primaryFormSubmit"] {
  width: 100%; border: none; border-radius: 8px; padding: 0.7rem 1rem;
  background: linear-gradient(90deg, #f97316, #fb923c);
  color: var(--base); font-weight: 700;
  box-shadow: 0 4px 16px rgba(249,115,22,0.35);
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}
div[data-testid="stForm"] button[kind="primaryFormSubmit"]:hover,
div[data-testid="stForm"] button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
  transform: scale(1.01); box-shadow: 0 6px 24px rgba(249,115,22,0.5); color: var(--base);
}
div[data-testid="stForm"] button[kind="primaryFormSubmit"]:active,
div[data-testid="stForm"] button[data-testid="stBaseButton-primaryFormSubmit"]:active {
  background: var(--amber-press); transform: scale(0.99);
}
div[data-testid="stForm"] button[kind="secondaryFormSubmit"],
div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"],
.stButton > button {
  width: 100%; background: transparent; color: var(--text-2);
  border: 1px solid var(--stroke); border-radius: 8px; font-weight: 600;
}
div[data-testid="stForm"] button[kind="secondaryFormSubmit"]:hover,
div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
.stButton > button:hover { background: var(--s3); border-color: var(--stroke-hi); color: var(--text); }
.stButton > button:focus-visible, div[data-testid="stForm"] button:focus-visible {
  box-shadow: 0 0 0 2px var(--base), 0 0 0 4px rgba(249,115,22,0.65) !important;
}
.stButton { margin-top: 0.75rem; }

/* ---------- Results ---------- */
.synthesis {
  position: relative; display: flex; gap: 0.9rem; align-items: flex-start;
  padding: 1rem 1.25rem 1rem 1.5rem; margin-bottom: 1rem;
  background: linear-gradient(135deg, var(--s3), var(--s2) 60%, var(--s1));
  border: 1px solid var(--stroke); border-radius: 1rem; overflow: hidden;
}
.synthesis::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: var(--amber); }
.synthesis-icon {
  flex: none; width: 34px; height: 34px; border-radius: 8px;
  display: inline-flex; align-items: center; justify-content: center;
  background: rgba(249,115,22,0.15); color: var(--flame);
}
.editorial {
  font-family: var(--serif); font-style: italic; font-size: 15px; line-height: 24px;
  letter-spacing: 0.01em; color: var(--text-2); margin: 0.25rem 0 0;
}

.meta-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; margin: 0.25rem 0 1rem; }
.meta-title { font-weight: 600; font-size: 18px; color: var(--text); margin-right: 0.6rem; }
.meta-sub { font-size: 12px; color: var(--muted); }
.meta-pills { display: flex; gap: 0.4rem; flex-wrap: wrap; }
.meta-pills.center { justify-content: center; margin-top: 0.6rem; }

.rec-card {
  display: flex; gap: 1.25rem;
  background: var(--s2); border: 1px solid var(--stroke); border-radius: 1rem;
  padding: 1.25rem 1.4rem; margin-bottom: 1rem;
  box-shadow: 0 8px 24px -4px rgba(0,0,0,0.45);
  transition: background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
  animation: rise 0.35s ease both;
}
.rec-card:hover {
  background: var(--s3); border-color: var(--stroke-hi);
  box-shadow: 0 12px 32px -6px rgba(0,0,0,0.55), 0 0 0 1px rgba(249,115,22,0.12);
}
@keyframes rise { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }

.rank-col { flex: none; width: 56px; display: flex; flex-direction: column; align-items: center; gap: 8px; }
.rank-num {
  width: 48px; height: 48px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-family: var(--serif); font-size: 1.5rem; font-weight: 600; color: var(--flame);
  background: rgba(249,115,22,0.1); border: 1px solid rgba(249,115,22,0.35);
}
.rank-tag {
  font-size: 9px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--flame); text-align: center; line-height: 1.2;
}
.rec-body { flex: 1; min-width: 0; }
.rec-card h3.rec-name, .state-card h2 {
  font-family: var(--serif) !important; letter-spacing: 0 !important;
}
.rec-name { font-size: 20px; line-height: 28px; font-weight: 600; color: var(--text); margin: 0; padding: 0; }
.rec-card:hover .rec-name { color: var(--flame); }
.rec-loc { display: flex; align-items: center; gap: 6px; color: var(--text-2); font-size: 13px; margin-top: 2px; }
.rec-loc .ic { color: var(--amber); }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 0.7rem 0 0.2rem; }
.chip {
  padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 500; color: var(--text-2);
  background: var(--s1); border: 1px solid var(--stroke);
}
.rec-stats { display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; margin: 0.5rem 0 0.2rem; font-size: 13px; }
.rating { display: flex; align-items: center; gap: 5px; color: var(--amber); }
.rating strong { font-size: 18px; color: var(--text); font-weight: 600; }
.dot { color: var(--muted); }
.cost .band { color: var(--flame); font-weight: 700; }
.cost .amount { color: var(--text-2); }

.why {
  margin-top: 0.8rem; padding: 10px 14px;
  background: var(--s1); border-left: 2px solid var(--amber); border-radius: 0 8px 8px 0;
}
.why .editorial { font-size: 14px; }

/* States */
.state-card {
  text-align: center; padding: 2.5rem 1.75rem;
  background: var(--s2); border: 1px solid var(--stroke); border-radius: 1.5rem;
}
.state-card h2 { font-family: var(--serif); font-size: 1.6rem; font-weight: 600; color: var(--text); margin: 0.5rem 0; padding: 0; }
.state-card p { color: #94a3b8; max-width: 520px; margin: 0.4rem auto 0; line-height: 1.6; font-size: 14px; }
.state-card .fine { color: var(--muted); font-size: 12px; margin-top: 1.25rem; }
.state-icon {
  width: 64px; height: 64px; margin: 0 auto 0.75rem; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; font-size: 1.6rem;
  color: var(--flame); background: rgba(249,115,22,0.1); border: 1px solid rgba(249,115,22,0.3);
}
.state-card.empty { background: radial-gradient(ellipse at top, rgba(249,115,22,0.07), transparent 65%), var(--s2); }

.notice {
  background: var(--s2); border: 1px solid rgba(239,68,68,0.3); border-left: 3px solid var(--crit);
  border-radius: 8px; padding: 0.85rem 1.1rem; margin: 0 0 1rem; color: var(--text);
}
.notice.warn { border-color: rgba(245,158,11,0.3); border-left-color: var(--warn); }
.notice.info { border-color: rgba(249,115,22,0.3); border-left-color: var(--amber); }
.notice-title { font-weight: 700; font-size: 14px; }
.notice p { margin: 0.2rem 0 0; color: var(--text-2); font-size: 13px; }

/* Skeleton */
.sk {
  border-radius: 8px;
  background: linear-gradient(90deg, var(--s2) 25%, var(--s3) 50%, var(--s2) 75%);
  background-size: 200% 100%; animation: shimmer 1.4s infinite linear;
}
.sk-rank { width: 48px; height: 48px; border-radius: 12px; }
.sk-title { height: 22px; width: 55%; margin-bottom: 12px; }
.sk-line { height: 12px; width: 85%; margin-bottom: 10px; }
.sk-line.short { width: 35%; }
.sk-block { height: 64px; margin-top: 14px; border-radius: 8px; }
@keyframes shimmer { to { background-position: -200% 0; } }

/* Streamlit spinner / captions on dark */
.stSpinner > div { border-top-color: var(--amber) !important; }
div[data-testid="stCaptionContainer"] { color: var(--muted); }

@media (max-width: 900px) {
  .block-container { padding: 0.75rem 1rem 2rem; }
  .bm-header { flex-direction: column; align-items: flex-start; gap: 0.75rem; }
  .bm-footer .fine { text-align: left; }
}
@media (max-width: 600px) {
  .rec-card { flex-direction: column; gap: 0.75rem; }
  .rank-col { flex-direction: row; width: auto; }
}
@media (prefers-reduced-motion: reduce) {
  .rec-card, .sk, .status-pill i { animation: none; }
}
</style>
"""


def apply_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
