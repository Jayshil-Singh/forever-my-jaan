import streamlit as st
import json, hmac
from cms import Store, load_local, validate, THEMES, PAGES, MEDIA_TYPES, media_files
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
token=str(st.secrets.get("CMS_GITHUB_TOKEN",""))
store=Store(token) if token else None
try:
    original,revision=store.config() if store else (load_local(),None)
except Exception:
    st.error("Cannot read published configuration. Check token and connectivity.")
    st.stop()
st.title("Forever My Jaan · Control centre")
st.caption("Connected to GitHub" if store else "Read-only publishing mode: configure CMS_GITHUB_TOKEN")
def save(section,patch):
    try:
        candidate=dict(original,**patch)
        validate(candidate)
        if not store:
            st.warning("Not saved to GitHub. Configure CMS_GITHUB_TOKEN.")
            st.download_button("Export "+section,json.dumps(candidate,ensure_ascii=False,indent=2),"config.json",key="export_"+section)
            return
        result=store.publish(candidate,revision)
        st.success("Saved to GitHub: "+result["commit"]["sha"][:8])
    except Exception as e:
        st.error("Save failed. Check inputs, token or concurrent changes; reload before retrying.")
def lines(s): return [v.strip() for v in s.splitlines() if v.strip()]
profile,story,letters,notes,media,appearance,schedule,backup=st.tabs(["Profile","Story & future","Letters","Messages & games","Media library","Appearance","Scheduled surprises","Backups"])
with profile:
    with st.form("profile"):
        her=st.text_input("Her name",original["her_name"])
        yours=st.text_input("Your name",original["your_name"])
        anniversary=st.date_input("Anniversary",date.fromisoformat(original["anniversary"]),min_value=date(1900,1,1),max_value=date.today())
        if st.form_submit_button("Save profile",disabled=not store): save("profile",dict(her_name=her.strip(),your_name=yours.strip(),anniversary=anniversary.isoformat()))
with story:
    with st.form("story"):
        timeline=st.data_editor(original["timeline"],num_rows="dynamic",key="timeline")
        dreams=st.text_area("Bucket list","\n".join(original["dreams"]))
        if st.form_submit_button("Save story & future",disabled=not store): save("story",dict(timeline=timeline,dreams=lines(dreams)))
with letters:
    with st.form("letters"):
        letter=st.text_area("Main love letter",original["letter"],height=300)
        surprise=st.text_area("Final surprise",original["surprise"])
        envelopes=st.data_editor([{"occasion":k,"message":v} for k,v in original["open_when"].items()],num_rows="dynamic",key="envelopes")
        if st.form_submit_button("Save letters",disabled=not store): save("letters",dict(letter=letter,surprise=surprise,open_when={r["occasion"]:r["message"] for r in envelopes if r.get("occasion") and r.get("message")}))
with notes:
    with st.form("notes"):
        reasons=st.text_area("Love reasons","\n".join(original["reasons"]),height=250)
        daily=st.text_area("Daily messages","\n".join(original["daily_notes"]),height=250)
        coupons=st.text_area("Love coupons","\n".join(original["coupons"]))
        if st.form_submit_button("Save messages & games",disabled=not store): save("notes",dict(reasons=lines(reasons),daily_notes=lines(daily),coupons=lines(coupons)))
with media:
    st.caption("Choose a folder. Each upload is committed directly to GitHub. Existing files are not overwritten.")
    for category,tab in zip(MEDIA_TYPES,st.tabs([k.title() for k in MEDIA_TYPES])):
        with tab:
            st.code("assets/"+category+"/")
            try:
                names=store.media_list(category) if store else [p.name for p in media_files(category)]
                st.write("Files:",", ".join(names) or "No files yet")
            except Exception: st.warning("Cannot list remote folder.")
            st.link_button("Open GitHub folder","https://github.com/Jayshil-Singh/forever-my-jaan/tree/main/assets/"+category)
            with st.form("upload_"+category):
                uploads=st.file_uploader("Select files (10 MB each)",type=MEDIA_TYPES[category],accept_multiple_files=True,key="files_"+category)
                if st.form_submit_button("Save "+category+" to GitHub",disabled=not store):
                    for f in uploads:
                        try:
                            result=store.upload(f.name,f.getvalue(),category)
                            st.success(f.name+" saved: "+result["commit"]["sha"][:8])
                        except Exception: st.error(f.name+" not saved: check size, filename, duplicate or connection.")
                    if not uploads: st.warning("Select at least one file.")
    with st.form("media_settings"):
        lyrics=st.text_area("Song lyrics",original.get("lyrics",""),height=200)
        captions=st.data_editor([{"filename":k,"caption":v} for k,v in original.get("captions",{}).items()] or [{"filename":"","caption":""}],num_rows="dynamic",key="captions")
        st.caption("Use the photo filename or assets-relative path, e.g. photos/photo01.jpg.")
        if st.form_submit_button("Save media settings",disabled=not store): save("media",dict(lyrics=lyrics,captions={r["filename"]:r.get("caption") or "" for r in captions if r.get("filename")}))
with appearance:
    with st.form("appearance"):
        theme=st.selectbox("Theme",list(THEMES),index=list(THEMES).index(original["theme"]))
        hidden=st.multiselect("Hide chapters",PAGES[1:],default=original["hidden_pages"])
        particles=st.checkbox("Floating hearts",original["particles"])
        if st.form_submit_button("Save appearance",disabled=not store): save("appearance",dict(theme=theme,hidden_pages=hidden,particles=particles))
with schedule:
    with st.form("schedule"):
        rows=st.data_editor(original["capsules"] or [{"date":"","title":"","message":""}],num_rows="dynamic",key="capsules")
        if st.form_submit_button("Save scheduled surprises",disabled=not store): save("schedule",dict(capsules=[r for r in rows if any(r.values())]))
with backup:
    st.download_button("Download current configuration",json.dumps(original,ensure_ascii=False,indent=2),"backup-config.json")
    st.link_button("View GitHub history","https://github.com/Jayshil-Singh/forever-my-jaan/commits/main/config.json")
st.caption("Each Save commits only its section. Streamlit may restart after commits; save one tab before editing another.")
