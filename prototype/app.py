"""Streamlit interface for the Module C + D working prototype."""
import html
import streamlit as st

from legal_assistant.rag import LegalRAG
from legal_assistant.research import LEGAL_DOMAINS, conduct_research

st.set_page_config(page_title="LexIntel | Legal Case Intelligence", page_icon="⚖️", layout="wide")

@st.cache_resource
def get_rag():
    return LegalRAG()

rag = get_rag()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root { --navy:#101c2c; --navy2:#1b3048; --gold:#c6a15b; --gold2:#e2c98f; --paper:#f6f3ec; --ink:#1d2938; --muted:#687486; --line:#e4ded2; }
.stApp { background:radial-gradient(circle at 88% 0%,rgba(198,161,91,.10),transparent 26rem),linear-gradient(180deg,#faf8f2,#f1eee6); color:var(--ink); font-family:'DM Sans',sans-serif; }
[data-testid="stHeader"] { background:rgba(250,248,242,.92); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#101c2c,#1b3048); border-right:1px solid rgba(198,161,91,.3); }
[data-testid="stSidebar"] * { color:#f4f0e7 !important; }
[data-testid="stSidebar"] [data-testid="stMetricValue"] { color:var(--gold2) !important; }
.block-container { max-width:1440px; padding-top:4.5rem; padding-bottom:3rem; }
h1,h2,h3 { color:var(--navy) !important; font-family:'Playfair Display',Georgia,serif !important; }
p,label,.stMarkdown { color:var(--ink); }
.hero { position:relative; overflow:hidden; padding:2.25rem 2.5rem; border-radius:20px; background:linear-gradient(118deg,#101c2c,#1b3048 72%,#263b51); border:1px solid rgba(198,161,91,.45); box-shadow:0 18px 42px rgba(16,28,44,.16); margin:.4rem 0 1.25rem; }
.hero:after { content:"§"; position:absolute; right:4%; top:-52px; font:260px Georgia,serif; color:rgba(226,201,143,.08); pointer-events:none; }
.hero-kicker { color:var(--gold2); text-transform:uppercase; letter-spacing:.19em; font-size:.72rem; font-weight:700; margin-bottom:.8rem; }
.hero-title { color:#fffaf0 !important; font:700 clamp(2rem,4vw,3.2rem)/1.12 'Playfair Display',Georgia,serif; margin:0 0 .7rem; }
.hero-subtitle { color:#d4dce5 !important; font-size:1rem; max-width:760px; }
.hero-rule { width:76px; height:3px; background:var(--gold); margin:1.25rem 0 0; }
.section-label { color:#98743a; text-transform:uppercase; letter-spacing:.14em; font-size:.72rem; font-weight:700; margin:.2rem 0 .35rem; }
.panel-note { background:#fffdf8; border:1px solid var(--line); border-left:4px solid var(--gold); padding:.9rem 1.1rem; border-radius:9px; color:#4b596b; margin:.5rem 0 1.2rem; }
div[data-testid="stMetric"] { background:#fffdf8; border:1px solid var(--line); border-radius:13px; padding:.85rem 1rem; box-shadow:0 5px 16px rgba(16,28,44,.04); }
div[data-testid="stMetricLabel"] { color:var(--muted) !important; }
div[data-testid="stMetricValue"] { color:var(--navy) !important; }
.stTabs [data-baseweb="tab-list"] { gap:.5rem; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] {
    background:#e8e1d4 !important;
    border:1px solid #c9bdab !important;
    border-bottom:none !important;
    border-radius:10px 10px 0 0;
    padding:.7rem 1.1rem;
    color:#26364a !important;
    font-weight:700 !important;
}
.stTabs [data-baseweb="tab"] p,
.stTabs [data-baseweb="tab"] div,
.stTabs [data-baseweb="tab"] span { color:#26364a !important; }
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background:#17304b !important;
    color:#ffffff !important;
    border-color:#c6a15b !important;
    box-shadow:inset 0 3px 0 #c6a15b;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] p,
.stTabs [data-baseweb="tab"][aria-selected="true"] div,
.stTabs [data-baseweb="tab"][aria-selected="true"] span {
    color:#ffffff !important;
}
/* All Streamlit action buttons: readable at rest, not only on hover. */
.stButton > button,
.stButton > button[kind],
.stButton > button:disabled,
.stButton > button[disabled] {
    background: #17304b !important;
    background-color: #17304b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #17304b !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    opacity: 1 !important;
    filter: none !important;
    box-shadow: none !important;
}
.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}
.stButton > button:hover:not(:disabled) {
    background: #b38b45 !important;
    background-color: #b38b45 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: #b38b45 !important;
}
.stButton > button:disabled,
.stButton > button[disabled] {
    cursor: not-allowed !important;
    opacity: .78 !important;
}
/* High-contrast success notices for indexing and document removal. */
.success-note {
    display: block;
    width: 100%;
    box-sizing: border-box;
    padding: .9rem 1.05rem;
    margin: .55rem 0;
    border: 1px solid #9bc9a8;
    border-left: 5px solid #27834b;
    border-radius: 10px;
    background: #e8f5eb;
    color: #174b2b !important;
    font-weight: 600;
    line-height: 1.55;
}
.success-note strong, .success-note span {
    color: #174b2b !important;
}
[data-testid="stFileUploader"] section { background:#fffdf8; border:1px dashed #c8b994; border-radius:12px; }
/* File uploader: force contrast on Streamlit's native Browse/Upload control. */
div[data-testid="stFileUploader"] button,
div[data-testid="stFileUploader"] button[kind],
div[data-testid="stFileUploader"] button[data-testid],
div[data-testid="stFileUploaderDropzone"] button,
div[data-testid="stFileUploaderDropzone"] button[kind],
div[data-testid="stFileUploaderDropzone"] button[data-testid] {
    background: #17304b !important;
    background-color: #17304b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #17304b !important;
    opacity: 1 !important;
    filter: none !important;
}
div[data-testid="stFileUploader"] button span,
div[data-testid="stFileUploader"] button p,
div[data-testid="stFileUploader"] button svg,
div[data-testid="stFileUploaderDropzone"] button span,
div[data-testid="stFileUploaderDropzone"] button p,
div[data-testid="stFileUploaderDropzone"] button svg {
    color: #ffffff !important;
    fill: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}
div[data-testid="stFileUploader"] button:hover,
div[data-testid="stFileUploaderDropzone"] button:hover {
    background: #244766 !important;
    background-color: #244766 !important;
    border-color: #c6a15b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
[data-testid="stTextArea"] textarea { background:#fffdf8; border:1px solid #d9d1c3; border-radius:9px; color:var(--ink); }
[data-testid="stExpander"] { background:#fffdf8; border:1px solid var(--line); border-radius:10px; }
hr { border-color:var(--line); }
.footer { text-align:center; color:#7b8490; font-size:.78rem; padding:1.5rem 0 .4rem; }

/* Global contrast pass: labels, helper text, inputs, selectors and notices. */
:root {
    --ink: #1d2938;
    --muted: #526174;
    --line: #d8d0c2;
}
.stApp, .stApp p, .stApp label, .stApp li,
.stApp [data-testid="stMarkdownContainer"] {
    color: #1d2938;
}
.stCaption, [data-testid="stCaption"],
[data-testid="stWidgetLabel"] p,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] {
    color: #526174 !important;
    opacity: 1 !important;
}
/* Text inputs and text areas */
.stTextInput input, .stTextArea textarea,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #fffdf8 !important;
    color: #1d2938 !important;
    -webkit-text-fill-color: #1d2938 !important;
    border: 1px solid #9a907f !important;
    caret-color: #17304b !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder,
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #687486 !important;
    -webkit-text-fill-color: #687486 !important;
    opacity: 1 !important;
}
/* Selectbox, multiselect and dropdown menu */
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: #fffdf8 !important;
    border-color: #9a907f !important;
    color: #1d2938 !important;
}
[data-testid="stSelectbox"] *,
[data-testid="stMultiSelect"] * {
    color: #1d2938;
}
[data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"], [role="option"] {
    background: #fffdf8 !important;
    color: #1d2938 !important;
}
[role="option"]:hover, [role="option"][aria-selected="true"] {
    background: #e8e1d4 !important;
    color: #101c2c !important;
}
/* Multiselect selected chips */
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background: #17304b !important;
    color: #ffffff !important;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] *,
[data-testid="stMultiSelect"] [data-baseweb="tag"] svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}
/* Sliders and their value labels */
[data-testid="stSlider"] [data-testid="stMarkdownContainer"],
[data-testid="stSlider"] label,
[data-testid="stSlider"] output {
    color: #26364a !important;
}
[data-testid="stSlider"] [role="slider"] {
    border-color: #17304b !important;
}
/* Expanders and file uploader helper copy */
[data-testid="stExpander"] {
    background: #fffdf8 !important;
    border: 1px solid #b8ad9c !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] {
    color: #1d2938 !important;
}
[data-testid="stFileUploader"] section {
    background: #fffdf8 !important;
    border: 1px dashed #9a907f !important;
}
[data-testid="stFileUploader"] section *,
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] {
    color: #39485a !important;
    -webkit-text-fill-color: #39485a !important;
    opacity: 1 !important;
}
/* Streamlit alert variants, including warning/error/information boxes. */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    border-width: 1px !important;
}
[data-testid="stAlert"][kind="success"] {
    background: #e8f5eb !important;
    border-color: #9bc9a8 !important;
}
[data-testid="stAlert"][kind="success"] *,
[data-testid="stAlert"][kind="success"] p {
    color: #174b2b !important;
}
[data-testid="stAlert"][kind="warning"] {
    background: #fff4d9 !important;
    border-color: #d6ad50 !important;
}
[data-testid="stAlert"][kind="warning"] *,
[data-testid="stAlert"][kind="warning"] p {
    color: #65450b !important;
}
[data-testid="stAlert"][kind="error"] {
    background: #fdebea !important;
    border-color: #d98b87 !important;
}
[data-testid="stAlert"][kind="error"] *,
[data-testid="stAlert"][kind="error"] p {
    color: #7b211d !important;
}
[data-testid="stAlert"][kind="info"] {
    background: #eaf2fb !important;
    border-color: #9bb8d8 !important;
}
[data-testid="stAlert"][kind="info"] *,
[data-testid="stAlert"][kind="info"] p {
    color: #183d63 !important;
}
/* Progress bar and spinner visibility */
[data-testid="stProgress"] > div > div {
    background: #dce4eb !important;
}
[data-testid="stProgress"] [data-testid="stProgressBar"] {
    background: #1d6fa5 !important;
}
/* Ensure disabled controls remain legible and clearly disabled. */
.stButton > button:disabled,
.stButton > button[disabled] {
    background: #536477 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: #536477 !important;
    opacity: 1 !important;
}
.stButton > button:disabled *,
.stButton > button[disabled] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}

/* FINAL OVERRIDE — target Streamlit/BaseWeb internal elements, not just wrappers. */
.stApp h1, .stApp h2, .stApp h3,
.stApp [data-testid="stMarkdownContainer"] h1,
.stApp [data-testid="stMarkdownContainer"] h2,
.stApp [data-testid="stMarkdownContainer"] h3 {
    color: #101c2c !important;
    opacity: 1 !important;
}
/* Expander header is a summary element in Streamlit; force its resting state. */
[data-testid="stExpander"] details,
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] details > summary:hover,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary:hover {
    background: #fffdf8 !important;
    background-color: #fffdf8 !important;
    color: #17304b !important;
    opacity: 1 !important;
}
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg {
    color: #17304b !important;
    fill: #17304b !important;
    -webkit-text-fill-color: #17304b !important;
    opacity: 1 !important;
}
/* Selectbox: BaseWeb paints nested elements, so style the whole control tree. */
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
[data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"] {
    background: #fffdf8 !important;
    background-color: #fffdf8 !important;
    border-color: #9a907f !important;
    color: #1d2938 !important;
    -webkit-text-fill-color: #1d2938 !important;
    opacity: 1 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stSelectbox"] [role="combobox"] * {
    color: #1d2938 !important;
    -webkit-text-fill-color: #1d2938 !important;
    fill: #526174 !important;
    opacity: 1 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] input {
    color: #1d2938 !important;
    -webkit-text-fill-color: #1d2938 !important;
    background: transparent !important;
}
/* Popover options, including the selected option and menu portal. */
[data-baseweb="popover"],
[data-baseweb="popover"] *,
[data-baseweb="menu"],
[data-baseweb="menu"] *,
[role="listbox"],
[role="listbox"] *,
[role="option"] {
    background-color: #fffdf8 !important;
    color: #1d2938 !important;
    -webkit-text-fill-color: #1d2938 !important;
    opacity: 1 !important;
}
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background-color: #e8e1d4 !important;
    color: #101c2c !important;
}
/* Warning panel has an explicit class rather than relying on Streamlit alert internals. */
.legal-warning {
    background: #fff4d9 !important;
    color: #65450b !important;
    border: 1px solid #d6ad50 !important;
    border-left: 5px solid #b88728 !important;
    border-radius: 10px;
    padding: .9rem 1.05rem;
    margin: .6rem 0;
    line-height: 1.6;
}
.legal-warning, .legal-warning * {
    color: #65450b !important;
    -webkit-text-fill-color: #65450b !important;
}
/* Disabled action button: keep legible, use muted navy rather than grey-on-grey. */
.stButton > button:disabled,
.stButton > button[disabled] {
    background: #64778b !important;
    background-color: #64778b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #64778b !important;
    opacity: 1 !important;
}
/* Footer and dividers */
.footer { color: #526174 !important; }
hr { border-color: #c9c0b2 !important; }

/* =========================================================
   SITE-WIDE ACCESSIBILITY / CONTRAST OVERRIDES
   Applied across Module C, Module D, sidebar and all widgets.
   ========================================================= */
:root {
  --lex-navy: #142a40;
  --lex-navy-hover: #244765;
  --lex-paper: #fffdf8;
  --lex-ink: #1d2938;
  --lex-muted: #526174;
  --lex-border: #a99f90;
  --lex-gold: #b38b45;
}

/* Main canvas and persistent header */
.stApp, [data-testid="stAppViewContainer"] {
  background-color: #f6f3ec !important;
  color: var(--lex-ink) !important;
}
[data-testid="stHeader"] {
  background: #f6f3ec !important;
}
[data-testid="stToolbar"] {
  background: #f6f3ec !important;
}
[data-testid="stMain"] {
  color: var(--lex-ink) !important;
}
.stApp p, .stApp li, .stApp label,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaption"],
.stApp [data-testid="stWidgetLabel"] {
  color: var(--lex-ink) !important;
  opacity: 1 !important;
}
.stApp [data-testid="stCaption"] {
  color: var(--lex-muted) !important;
}

/* All sidebar content: readable against navy at rest and hover */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
  background: linear-gradient(180deg, #101c2c 0%, #1b3048 100%) !important;
  color: #fffaf0 !important;
}
[data-testid="stSidebar"] *:not(input):not(textarea) {
  color: #f5f2eb !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stCaption"] {
  color: #e5eaf0 !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] strong {
  color: #fffaf0 !important;
}
[data-testid="stSidebar"] hr {
  border-color: #627184 !important;
}
/* Sidebar buttons, navigation and collapse/expand controls */
[data-testid="stSidebar"] button,
[data-testid="stSidebar"] button *,
[data-testid="stSidebar"] [role="button"],
[data-testid="stSidebar"] [role="button"] * {
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] button,
[data-testid="stSidebar"] [role="button"] {
  background: #244765 !important;
  border: 1px solid #9aaaba !important;
}
[data-testid="stSidebar"] button:hover,
[data-testid="stSidebar"] [role="button"]:hover {
  background: #b38b45 !important;
  border-color: #e2c98f !important;
}

/* Every regular action button in all states */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button,
[data-testid="stLinkButton"] > a {
  background: var(--lex-navy) !important;
  background-color: var(--lex-navy) !important;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  border: 1px solid var(--lex-navy) !important;
  border-radius: 9px !important;
  font-weight: 700 !important;
  opacity: 1 !important;
  filter: none !important;
  box-shadow: none !important;
}
.stButton > button *,
.stDownloadButton > button *,
[data-testid="stFormSubmitButton"] > button * {
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  fill: #ffffff !important;
  opacity: 1 !important;
}
.stButton > button:hover:not(:disabled),
.stDownloadButton > button:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button:hover:not(:disabled) {
  background: var(--lex-gold) !important;
  background-color: var(--lex-gold) !important;
  border-color: var(--lex-gold) !important;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
}
.stButton > button:disabled,
.stButton > button[disabled],
.stDownloadButton > button:disabled,
[data-testid="stFormSubmitButton"] > button:disabled {
  background: #64778b !important;
  background-color: #64778b !important;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  border-color: #64778b !important;
  opacity: 1 !important;
  cursor: not-allowed !important;
}

/* Native file uploader button and dropzone copy */
[data-testid="stFileUploader"],
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
  background: #fffdf8 !important;
  color: var(--lex-ink) !important;
  border-color: #9a907f !important;
}
[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button {
  background: var(--lex-navy) !important;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  border: 1px solid var(--lex-navy) !important;
  opacity: 1 !important;
}
[data-testid="stFileUploader"] button *,
[data-testid="stFileUploaderDropzone"] button * {
  color: #ffffff !important;
  fill: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
}
[data-testid="stFileUploader"] section *,
[data-testid="stFileUploaderDropzone"] [data-testid="stFileUploaderDropzoneInstructions"] {
  color: #39485a !important;
  -webkit-text-fill-color: #39485a !important;
  opacity: 1 !important;
}

/* Inputs, select boxes, multiselects and dropdown popovers */
.stTextInput input, .stTextArea textarea, .stNumberInput input,
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
  background: #fffdf8 !important;
  color: var(--lex-ink) !important;
  -webkit-text-fill-color: var(--lex-ink) !important;
  border: 1px solid var(--lex-border) !important;
  caret-color: var(--lex-navy) !important;
  opacity: 1 !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder,
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
  color: #687486 !important;
  -webkit-text-fill-color: #687486 !important;
  opacity: 1 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stMultiSelect"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  background: #fffdf8 !important;
  color: var(--lex-ink) !important;
  border-color: var(--lex-border) !important;
  opacity: 1 !important;
}
[data-testid="stSelectbox"] *,
[data-testid="stMultiSelect"] * {
  color: var(--lex-ink) !important;
  -webkit-text-fill-color: var(--lex-ink) !important;
}
[data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"], [role="option"] {
  background: #fffdf8 !important;
  color: var(--lex-ink) !important;
  -webkit-text-fill-color: var(--lex-ink) !important;
  opacity: 1 !important;
}
[role="option"]:hover, [role="option"][aria-selected="true"] {
  background: #e8e1d4 !important;
  color: #101c2c !important;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
  background: var(--lex-navy) !important;
  color: #ffffff !important;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] *,
[data-testid="stMultiSelect"] [data-baseweb="tag"] svg {
  color: #ffffff !important;
  fill: #ffffff !important;
}

/* Checkboxes, radio controls, toggles and slider labels */
[data-testid="stCheckbox"] label,
[data-testid="stRadio"] label,
[data-testid="stToggle"] label,
[data-testid="stSlider"] label,
[data-testid="stSlider"] output {
  color: var(--lex-ink) !important;
  opacity: 1 !important;
}
[data-testid="stCheckbox"] svg,
[data-testid="stRadio"] svg,
[data-testid="stToggle"] svg {
  opacity: 1 !important;
}
[data-testid="stSlider"] [data-testid="stMarkdownContainer"] {
  color: var(--lex-ink) !important;
}

/* Expanders and all nested header/body text */
[data-testid="stExpander"],
[data-testid="stExpander"] details,
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] details > summary:hover {
  background: #fffdf8 !important;
  background-color: #fffdf8 !important;
  color: var(--lex-navy) !important;
  border-color: #b8ad9c !important;
  opacity: 1 !important;
}
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] * {
  color: var(--lex-navy) !important;
  fill: var(--lex-navy) !important;
  -webkit-text-fill-color: var(--lex-navy) !important;
  opacity: 1 !important;
}

/* Tabs: consistent contrast for both active and inactive states */
.stTabs [data-baseweb="tab-list"] {
  background: transparent !important;
  border-bottom: 1px solid #a99f90 !important;
}
.stTabs [data-baseweb="tab"] {
  background: #e8e1d4 !important;
  color: var(--lex-navy) !important;
  border: 1px solid #b8ad9c !important;
  opacity: 1 !important;
}
.stTabs [data-baseweb="tab"] *,
.stTabs [data-baseweb="tab"] p {
  color: var(--lex-navy) !important;
  -webkit-text-fill-color: var(--lex-navy) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
  background: var(--lex-navy) !important;
  border-color: var(--lex-gold) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] *,
.stTabs [data-baseweb="tab"][aria-selected="true"] p {
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
}

/* Alert boxes: success, warning, error and info */
[data-testid="stAlert"] { opacity: 1 !important; border-radius: 10px !important; }
[data-testid="stAlert"][kind="success"] { background: #e8f5eb !important; border-color: #9bc9a8 !important; }
[data-testid="stAlert"][kind="success"] * { color: #174b2b !important; }
[data-testid="stAlert"][kind="warning"] { background: #fff4d9 !important; border-color: #d6ad50 !important; }
[data-testid="stAlert"][kind="warning"] * { color: #65450b !important; }
[data-testid="stAlert"][kind="error"] { background: #fdebea !important; border-color: #d98b87 !important; }
[data-testid="stAlert"][kind="error"] * { color: #7b211d !important; }
[data-testid="stAlert"][kind="info"] { background: #eaf2fb !important; border-color: #9bb8d8 !important; }
[data-testid="stAlert"][kind="info"] * { color: #183d63 !important; }

/* Tables, code blocks, metrics, dividers and footer */
[data-testid="stDataFrame"], [data-testid="stTable"] {
  background: #fffdf8 !important;
  color: var(--lex-ink) !important;
}
[data-testid="stMetric"] {
  background: #fffdf8 !important;
  border: 1px solid #d8d0c2 !important;
}
[data-testid="stMetricLabel"] { color: #526174 !important; }
[data-testid="stMetricValue"] { color: var(--lex-navy) !important; }
.stCode, pre, code {
  background: #eef1f4 !important;
  color: #1d2938 !important;
}
hr { border-color: #c9c0b2 !important; }
.footer { color: #526174 !important; opacity: 1 !important; }

/* Keep keyboard focus visible throughout the application */
button:focus-visible, a:focus-visible, input:focus-visible,
textarea:focus-visible, [role="combobox"]:focus-visible,
[role="button"]:focus-visible {
  outline: 3px solid #c08b2c !important;
  outline-offset: 2px !important;
}


/* Final targeted fix: indexed-document selector (BaseWeb select control).
   The selected value was inheriting a dark theme surface with dark text. */
div[data-testid="stSelectbox"] [data-baseweb="select"],
div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
div[data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
div[data-testid="stSelectbox"] [data-baseweb="select"] [class*="control"],
div[data-testid="stSelectbox"] [data-baseweb="select"] [class*="singleValue"],
div[data-testid="stSelectbox"] [data-baseweb="select"] [class*="value"],
div[data-testid="stSelectbox"] [data-baseweb="select"] [class*="input"] {
    background: #fffdf8 !important;
    background-color: #fffdf8 !important;
    color: #17304b !important;
    -webkit-text-fill-color: #17304b !important;
    opacity: 1 !important;
}
div[data-testid="stSelectbox"] [data-baseweb="select"] *,
div[data-testid="stSelectbox"] [data-baseweb="select"] input,
div[data-testid="stSelectbox"] [data-baseweb="select"] span,
div[data-testid="stSelectbox"] [data-baseweb="select"] div {
    color: #17304b !important;
    -webkit-text-fill-color: #17304b !important;
    opacity: 1 !important;
}
div[data-testid="stSelectbox"] [data-baseweb="select"] svg {
    color: #17304b !important;
    fill: #17304b !important;
    opacity: 1 !important;
}
div[data-testid="stSelectbox"] [data-baseweb="select"]:hover,
div[data-testid="stSelectbox"] [data-baseweb="select"]:focus-within {
    border-color: #b38b45 !important;
    box-shadow: 0 0 0 2px rgba(179,139,69,.18) !important;
}
div[data-baseweb="popover"] [role="listbox"],
div[data-baseweb="popover"] [role="option"] {
    background: #fffdf8 !important;
    color: #17304b !important;
    -webkit-text-fill-color: #17304b !important;
}
div[data-baseweb="popover"] [role="option"]:hover,
div[data-baseweb="popover"] [role="option"][aria-selected="true"] {
    background: #e8e1d4 !important;
    color: #101c2c !important;
    -webkit-text-fill-color: #101c2c !important;
}


/* Document-removal choices: accessible high-contrast replacement for selectbox */
div[data-testid="stRadio"] > label { color:#17304b !important; font-weight:600 !important; }
div[data-testid="stRadio"] [role="radiogroup"] {
    background:#fffdf8 !important;
    border:1px solid #d8d0c2 !important;
    border-radius:10px !important;
    padding:.65rem .9rem !important;
    gap:.5rem !important;
}
div[data-testid="stRadio"] [role="radiogroup"] label,
div[data-testid="stRadio"] [role="radiogroup"] label *,
div[data-testid="stRadio"] [role="radiogroup"] p,
div[data-testid="stRadio"] [role="radiogroup"] span {
    color:#17304b !important;
    -webkit-text-fill-color:#17304b !important;
    opacity:1 !important;
}
div[data-testid="stRadio"] [role="radiogroup"] label {
    background:#f6f3ec !important;
    border:1px solid #d8d0c2 !important;
    border-radius:7px !important;
    padding:.45rem .7rem !important;
}
div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
    background:#e7edf4 !important;
    border-color:#b38b45 !important;
}

/* =========================================================
   UI FIX LAYER — selectors for current Streamlit DOM
   (older BaseWeb selectors above are kept for older versions)
   ========================================================= */
[data-testid="stTabs"] [role="tablist"] {
  gap: .5rem; background: transparent !important;
  border-bottom: 1px solid #a99f90 !important;
}
[data-testid="stTab"], button[role="tab"], div[role="tab"] {
  background: #e8e1d4 !important; border: 1px solid #b8ad9c !important;
  border-bottom: none !important; border-radius: 10px 10px 0 0 !important;
  padding: .7rem 1.1rem !important; opacity: 1 !important;
}
[data-testid="stTab"] *, button[role="tab"] *, div[role="tab"] * {
  color: #142a40 !important; -webkit-text-fill-color: #142a40 !important;
  font-weight: 700 !important; opacity: 1 !important;
}
[data-testid="stTab"][aria-selected="true"], button[role="tab"][aria-selected="true"], div[role="tab"][aria-selected="true"] {
  background: #142a40 !important; border-color: #b38b45 !important;
  box-shadow: inset 0 3px 0 #b38b45;
}
[data-testid="stTab"][aria-selected="true"] *, button[role="tab"][aria-selected="true"] *, div[role="tab"][aria-selected="true"] * {
  color: #ffffff !important; -webkit-text-fill-color: #ffffff !important;
}
[data-testid="stTabs"] [data-testid="stTabHighlight"], [data-testid="stTabs"] [data-baseweb="tab-highlight"] { background: transparent !important; }
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] * {
  color: #526174 !important; -webkit-text-fill-color: #526174 !important; opacity: 1 !important;
}
[data-testid="stExpander"] .stButton > button,
[data-testid="stExpander"] .stButton > button *,
[data-testid="stExpander"] .stButton > button p {
  color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; fill: #ffffff !important;
}
[data-testid="stFileUploader"] { background: transparent !important; }
[data-testid="stMultiSelect"] [data-tag] {
  background: #17304b !important; border-radius: 6px !important;
}
[data-testid="stMultiSelect"] [data-tag],
[data-testid="stMultiSelect"] [data-tag] * {
  color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; fill: #ffffff !important;
}
@media (max-width: 640px) {
  .hero { padding: 1.5rem 1.25rem; border-radius: 16px; }
  .hero:after { font-size: 180px; top: -30px; }
  [data-testid="stTab"], button[role="tab"], div[role="tab"] { padding: .55rem .7rem !important; }
  [data-testid="stTab"] *, button[role="tab"] *, div[role="tab"] * { font-size: .7rem !important; letter-spacing: 0 !important; }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="hero-kicker">Legal technology · AI-assisted analysis</div>
  <div class="hero-title">Legal Case Intelligence</div>
  <div class="hero-subtitle">A multi-agent workspace for examining legal documents and researching legal questions through evidence-led AI workflows.</div>
  <div class="hero-rule"></div>
</div>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="panel-note"><strong>Research-use notice:</strong> This educational prototype is not legal advice. '
    'Verify every proposition, citation, statute version and judgment against the original authoritative source.</div>',
    unsafe_allow_html=True,
)

tab_rag, tab_research = st.tabs(["⚖️  DOCUMENT ANALYSIS  ·  MODULE C", "⌕  LEGAL RESEARCH  ·  MODULE D"])

with tab_rag:
    st.markdown('<div class="section-label">Module C · Document intelligence</div>', unsafe_allow_html=True)
    st.header("Build a searchable legal knowledge base")
    st.caption("Upload judgments, statutes or agreements, index their contents, then ask questions grounded in the uploaded material.")
    uploads = st.file_uploader("Select legal documents (PDF or DOCX)", type=["pdf", "docx"], accept_multiple_files=True, key="legal_uploads")

    col_action, col_metric = st.columns([1, 2])
    with col_action:
        if st.button("Index documents", type="primary", disabled=not uploads, use_container_width=True):
            progress = st.progress(0)
            total = 0
            for i, file in enumerate(uploads):
                try:
                    count = rag.ingest(file.name, file.getvalue())
                    total += count
                    st.markdown(
                        f'<div class="success-note">{html.escape(file.name)}: indexed {count:,} text chunks.</div>',
                        unsafe_allow_html=True,
                    )
                except Exception as exc:
                    st.error(f"{file.name}: {exc}")
                progress.progress((i + 1) / len(uploads))
            st.markdown(
                f'<div class="success-note">Indexing complete. Added {total:,} chunks.</div>',
                unsafe_allow_html=True,
            )
    with col_metric:
        st.metric("Knowledge base · stored passages", f"{rag.count():,}")

    with st.expander("Manage indexed documents · remove a paper"):
        stored_sources = rag.list_sources()
        if not stored_sources:
            st.caption("No documents are currently indexed.")
        else:
            st.markdown("**Choose an indexed document to remove**")
            # Use visible radio choices instead of the poorly contrasting
            # BaseWeb select control; this remains readable in light/dark themes.
            selected_source = st.radio(
                "Indexed documents",
                stored_sources,
                key="delete_rag_source",
                label_visibility="collapsed",
            )
            st.markdown(
                '<div class="legal-warning"><strong>Important:</strong> This permanently removes every indexed passage for the selected filename '
                'from the local ChromaDB collection. It does not delete the original PDF/DOCX '
                'from your computer.</div>',
                unsafe_allow_html=True,
            )
            confirm_delete = st.checkbox(
                "I understand that this removes the selected document from the RAG knowledge base.",
                key="confirm_delete_rag_source",
            )
            if st.button(
                "Remove selected document",
                type="secondary",
                disabled=not confirm_delete,
                key="remove_rag_source",
            ):
                removed = rag.delete_source(selected_source)
                st.markdown(
                    f'<div class="success-note">Removed {removed:,} indexed passages for {html.escape(selected_source)}.</div>',
                    unsafe_allow_html=True,
                )
                st.rerun()

    st.divider()
    st.markdown('<div class="section-label">Ask the record</div>', unsafe_allow_html=True)
    st.subheader("Question the uploaded documents")
    question = st.text_area("Your legal question", placeholder="Example: What issue did the Court consider, what rule did it establish, and which passages support that conclusion?", key="rag_question", height=115)
    top_k = st.slider("Evidence passages to retrieve", 1, 10, 5)
    if st.button("Analyse documents", type="primary"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            with st.spinner("Searching the legal knowledge base and consulting the local language model..."):
                try:
                    answer, matches = rag.answer(question.strip(), top_k=top_k)
                    st.markdown("### Analysis")
                    st.write(answer)
                    if matches:
                        with st.expander(f"Review retrieved evidence · {len(matches)} passage{'' if len(matches) == 1 else 's'}"):
                            for item in matches:
                                st.markdown(f"**{item['source']} — passage {item['chunk']}** (distance: {item['distance']:.3f})")
                                st.write(item["text"])
                except Exception as exc:
                    st.error(str(exc))

with tab_research:
    st.markdown('<div class="section-label">Module D · External legal research</div>', unsafe_allow_html=True)
    st.header("Research across public legal sources")
    st.caption("Discover relevant pages, extract accessible legal material and synthesize a research brief with source links.")
    research_query = st.text_area("Research question", placeholder="Example: How have Indian courts interpreted the scope of Article 21? Identify relevant judgments and principles.", key="research_question", height=115)
    selected_domains = st.multiselect(
        "Limit research to these source domains",
        LEGAL_DOMAINS,
        default=["indiankanoon.org", "sci.gov.in", "indiacode.nic.in", "legislative.gov.in"],
    )
    max_results = st.slider("Maximum pages to retrieve", 2, 10, 6)
    if st.button("Conduct legal research", type="primary"):
        if not research_query.strip():
            st.warning("Enter a research question first.")
        elif not selected_domains:
            st.warning("Select at least one source domain.")
        else:
            with st.spinner("Discovering sources, extracting page content and preparing the research brief..."):
                try:
                    result = conduct_research(research_query.strip(), selected_domains, max_results=max_results)
                    st.markdown("### Research brief")
                    st.write(result["answer"])
                    st.markdown("### Sources reviewed")
                    for i, source in enumerate(result["sources"], 1):
                        st.markdown(f"**[{i}] [{source['title']}]({source['url']})**")
                        if source.get("snippet"):
                            st.caption(source["snippet"])
                        if source.get("error"):
                            st.warning(f"Could not retrieve page: {source['error']}")
                        elif source.get("text"):
                            with st.expander("Review extracted page text"):
                                st.write(source["text"][:5000])
                except Exception as exc:
                    st.error(str(exc))

with st.sidebar:
    st.markdown("## ⚖️ LexIntel")
    st.caption("LEGAL CASE INTELLIGENCE")
    st.divider()
    st.markdown("### Workspace status")
    st.markdown("**Module C · Document RAG**")
    st.caption("PDF/DOCX ingestion · embeddings · ChromaDB retrieval")
    st.markdown("**Module D · Legal Research**")
    st.caption("Curated sources · page extraction · LLM synthesis")
    st.divider()
    st.markdown("### Local AI engine")
    st.markdown("llama3.1:8b · Ollama")
    st.caption("The local Ollama service must be running.")
    st.divider()
    st.caption("Prototype build · Educational and research use")

st.markdown('<div class="footer">LEXINTEL · Evidence-led legal research · Always verify against authoritative sources</div>', unsafe_allow_html=True)
