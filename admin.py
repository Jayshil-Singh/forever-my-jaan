import streamlit as st
import json, hmac
from pathlib import Path
from datetime import date
from streamlit.errors import StreamlitSecretNotFoundError

st.set_page_config(page_title="Forever My Jaan | Administration",page_icon="⚙️",layout="wide")
ROOT=Path(__file__).parent
try:
    password=str(st.secrets.get("ADMIN_PASSCODE",""))
except (StreamlitSecretNotFoundError,FileNotFoundError):
    password=""
if not password:
    st.error("Administration disabled. Configure ADMIN_PASSCODE in this app's Streamlit secrets.")
    st.stop()
if not st.session_state.get("admin_authenticated"):
    st.title("Administration portal")
    with st.form("login"):
        attempt=st.text_input("Administrator passcode",type="password")
        if st.form_submit_button("Sign in"):
            if hmac.compare_digest(attempt.encode(),password.encode()):
                st.session_state.admin_authenticated=True
                st.rerun()
            else:
                st.error("Incorrect passcode")
    st.stop()
if st.sidebar.button("Sign out"):
    st.session_state.clear()
    st.rerun()
original=json.loads((ROOT/"config.json").read_text(encoding="utf-8"))
st.title("Forever My Jaan · Control centre")
st.caption("Customize your private romantic website. Export your changes and publish through GitHub.")
with st.form("customize"):
    profile,story,letters,notes,media=st.tabs(["Profile","Story & future","Letters","Daily messages & games","Media"])
    with profile:
        her=st.text_input("Her name",original["her_name"])
        yours=st.text_input("Your name",original["your_name"])
        anniversary=st.date_input("Anniversary",date.fromisoformat(original["anniversary"]),min_value=date(1900,1,1),max_value=date.today())
    with story:
        timeline=st.data_editor(original["timeline"],num_rows="dynamic",key="timeline")
        dreams=st.text_area("Bucket list (one per line)","\n".join(original["dreams"]))
    with letters:
        letter=st.text_area("Main love letter",original["letter"],height=300)
        surprise=st.text_area("Final surprise",original["surprise"])
        envelopes=st.data_editor([{"occasion":k,"message":v} for k,v in original["open_when"].items()],num_rows="dynamic",key="envelopes")
    with notes:
        reasons=st.text_area("Love reasons (one per line)","\n".join(original["reasons"]),height=250)
        daily=st.text_area("Daily messages (one per line)","\n".join(original["daily_notes"]),height=250)
        coupons=st.text_area("Love coupons (one per line)","\n".join(original["coupons"]))
    with media:
        lyrics=st.text_area("Song lyrics",original.get("lyrics",""),height=250)
        captions=st.data_editor([{"filename":p.name,"caption":original.get("captions",{}).get(p.name,"")} for p in sorted((ROOT/"assets").iterdir()) if p.suffix.lower() in {".jpg",".jpeg",".png",".webp"}] or [{"filename":"","caption":""}],num_rows="dynamic",key="captions")
        st.caption("Upload audio, photos and video to the repository assets folder.")
    submitted=st.form_submit_button("Validate and prepare changes")
if submitted:
    def lines(s): return [v.strip() for v in s.splitlines() if v.strip()]
    candidate=dict(original)
    candidate.update(her_name=her.strip(),your_name=yours.strip(),anniversary=anniversary.isoformat(),timeline=timeline,dreams=lines(dreams),letter=letter,surprise=surprise,open_when={r["occasion"]:r["message"] for r in envelopes if r.get("occasion") and r.get("message")},reasons=lines(reasons),daily_notes=lines(daily),coupons=lines(coupons),lyrics=lyrics,captions={r["filename"]:r.get("caption","") for r in captions if r.get("filename")})
    errors=[]
    if not candidate["her_name"] or not candidate["your_name"]: errors.append("Both names are required.")
    if len(candidate["reasons"])<15: errors.append("At least 15 reasons are needed for the interactive garden and stars.")
    if len(candidate["daily_notes"])!=365: errors.append("Exactly 365 daily messages are required.")
    if not candidate["timeline"] or any(not isinstance(r.get("title"),str) or not isinstance(r.get("text"),str) or not r["title"].strip() or not r["text"].strip() for r in timeline): errors.append("Each timeline row needs a title and text.")
    if not candidate["coupons"]: errors.append("At least one coupon is required.")
    if errors:
        st.session_state.pop("export_config",None)
        for error in errors: st.error(error)
    else:
        st.session_state.export_config=json.dumps(candidate,ensure_ascii=False,indent=2)
        st.success("Validation passed. Download your configuration below.")
if "export_config" in st.session_state:
    st.download_button("Download updated config.json",st.session_state.export_config,"config.json","application/json")
st.link_button("Open GitHub configuration","https://github.com/Jayshil-Singh/forever-my-jaan/edit/main/config.json")
st.link_button("Manage media in GitHub","https://github.com/Jayshil-Singh/forever-my-jaan/tree/main/assets")
st.info("Changes are not published automatically. Replace config.json in GitHub to update the romantic website.")
