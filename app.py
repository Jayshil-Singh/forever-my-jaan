import streamlit as st
import json, random, html, hmac, io
from streamlit.errors import StreamlitSecretNotFoundError
from PIL import Image, ImageDraw, ImageFont
import streamlit.components.v1 as components
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent
cfg = json.loads((ROOT / 'config.json').read_text(encoding='utf-8'))
st.set_page_config(page_title='Forever My Jaan | Patricia & Jayshil', page_icon='💌', layout='centered')
esc = lambda s: html.escape(str(s))
def secret(key):
    try:
        return str(st.secrets.get(key, ""))
    except (StreamlitSecretNotFoundError, FileNotFoundError):
        return ""
password = secret("VIEWER_PASSCODE")
if password and not st.session_state.get("authorized"):
    with st.form("gate"):
        entered = st.text_input("A private surprise — enter your passcode", type="password")
        if st.form_submit_button("Unlock"):
            if hmac.compare_digest(entered.encode(), password.encode()):
                st.session_state.authorized = True
                st.rerun()
            else:
                st.error("Incorrect passcode")
    st.stop()
if password and st.sidebar.button("Lock website"):
    st.session_state.clear()
    st.rerun()

st.markdown('''<style>
.stApp {background: radial-gradient(ellipse at 50% 0%, #671d38 0%, #2b101e 45%, #100a13 100%); color:#fff0e8;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:850px;padding-top:3rem;padding-bottom:4rem;}
h1,h2,h3 {font-family:Georgia,serif!important;color:#ffe1d0!important;}
p,label {color:#f8dedb;}
.hero {text-align:center;padding:65px 15px 45px;position:relative;}
.hero h1 {font-size:clamp(2.7rem,8vw,5rem);font-weight:400;line-height:1.05;margin:20px 0;}
.eyebrow {letter-spacing:.25em;font-size:.72rem;color:#f3b7a6;}
.panel {background:linear-gradient(135deg,#ffffff0c,#e7a18c12);border:1px solid #e7a18c40;border-radius:20px;padding:24px;margin:12px 0;line-height:1.8;}
.letter {font-family:Georgia,serif;font-size:1.15rem;white-space:pre-wrap;}
.stButton button {background:#f3c0ae;color:#361729;border:0;border-radius:30px;padding:.65rem 1.3rem;min-height:44px;}
.stButton button:hover {background:#ffe2d3;color:#361729;}
.spark {position:fixed;pointer-events:none;z-index:0;color:#f7b9bb;opacity:.35;animation:float 12s linear infinite;}
@keyframes float {from {transform:translateY(105vh) rotate(0deg);} to {transform:translateY(-15vh) rotate(35deg);}}
@media(prefers-reduced-motion:reduce){.spark{display:none;}}
</style>''', unsafe_allow_html=True)
st.markdown(''.join(f'<span aria-hidden="true" class="spark" style="left:{i*7%100}%;animation-delay:-{i*1.7}s;font-size:{12+i%4*5}px">{ "♡" if i%2 else "✦"}</span>' for i in range(15)),unsafe_allow_html=True)
st.markdown(f'<div class="hero"><div class="eyebrow">A LITTLE CORNER OF THE UNIVERSE · JUST FOR YOU</div><h1>Forever My Jaan<br><span style="font-size:.55em">{esc(cfg["her_name"])}</span></h1><p>Of all the people in this world, my heart found you.<br>And if I had a thousand lifetimes, I would still search for you in every single one.</p><div style="font-size:2rem;color:#f4b5b5">♡</div></div>',unsafe_allow_html=True)
if 'opened' not in st.session_state: st.session_state.opened=False
if not st.session_state.opened:
    if st.button('Open your surprise 💌',use_container_width=True):
        st.session_state.opened=True
        st.rerun()
    st.stop()
st.sidebar.caption("FOREVER MY JAAN · V4")
page = st.sidebar.radio("Explore our universe", ["Our story", "Love letters", "Play together", "Our universe", "Memories & music", "Our future", "Keepsake", "Private editor"])
if page == "Our story":
    @st.fragment(run_every="1s")
    def live_counter():
        now = datetime.now(ZoneInfo("Pacific/Fiji"))
        start = datetime.combine(date.fromisoformat(cfg["anniversary"]), datetime.min.time(), tzinfo=ZoneInfo("Pacific/Fiji"))
        seconds = max(0, int((now-start).total_seconds()))
        d, rem = divmod(seconds,86400)
        h, rem = divmod(rem,3600)
        m, s = divmod(rem,60)
        st.markdown(f'<div class="panel" style="text-align:center"><h2>{d:,} days · {h:02}:{m:02}:{s:02}</h2>Every second with you matters.</div>', unsafe_allow_html=True)
        next_date = start.date().replace(year=now.year)
        if next_date < now.date(): next_date = next_date.replace(year=now.year+1)
        st.caption(f"Next anniversary: {(next_date-now.date()).days} days")
    live_counter()
    st.header("Today's love note")
    st.info(cfg["daily_notes"][(datetime.now(ZoneInfo("Pacific/Fiji")).timetuple().tm_yday-1)%365])
if page == "Love letters":
    st.header("Open when you need me")
    for title, message in cfg["open_when"].items():
        with st.expander("💌 "+title): st.write(message)
    st.header("100 reasons I love you")
    index = st.slider("Choose a reason",1,len(cfg["reasons"]),1)
    if st.button("Reveal this reason"): st.session_state.reason = index
    if "reason" in st.session_state: st.success(cfg["reasons"][st.session_state.reason-1])
    if st.button("Open my sealed letter"):
        st.session_state.letter_open = True
    if st.session_state.get("letter_open"):
        components.html('<div id="letter" style="color:#ffe0d5;font:18px Georgia;white-space:pre-wrap;line-height:1.6"></div><script>const t='+json.dumps(cfg["letter"]+"\\n\\n"+cfg["your_name"]).replace("<","\\u003c")+';let i=0;const el=document.getElementById("letter");if(matchMedia("(prefers-reduced-motion: reduce)").matches){el.textContent=t}else{const timer=setInterval(()=>{el.textContent=t.slice(0,++i);if(i>=t.length)clearInterval(timer)},12)}</script>',height=650,scrolling=True)
    st.stop()
if page == "Play together":
    st.header("How well do you know our story?")
    with st.form("quiz"):
        q1=st.radio("When did our story begin?",["20 February 2023","20 March 2023","14 February 2024"])
        q2=st.radio("What do I lovingly call you?",["Sunshine","Jaan","Angel"])
        q3=st.radio("What do I love about you?",["Only your smile","Only your voice","Everything"])
        if st.form_submit_button("See our score"):
            score=sum([q1=="20 February 2023",q2=="Jaan",q3=="Everything"])
            st.success(f"{score}/3 — every answer is another chance to celebrate us.")
    st.header("Spin the wheel of love")
    if st.button("Spin 🎡"): st.session_state.spin=random.choice(cfg["coupons"]+cfg["reasons"][:10])
    if "spin" in st.session_state: st.success(st.session_state.spin)
    st.header("Virtual hug")
    if st.button("Hug me 🤗"):
        st.balloons()
        st.success("A warm hug from Jayshil, just for you.")
    st.header("Love coupons")
    for i,coupon in enumerate(cfg["coupons"]):
        if st.button("Redeem: "+coupon,key=f"coupon{i}"): st.session_state[f"redeemed{i}"]=True
        if st.session_state.get(f"redeemed{i}"): st.caption("Redeemed in this visit — show Jayshil!")
    st.header("Scratch to reveal")
    components.html("""<canvas id="c" width="300" height="140" style="width:100%;max-width:300px;touch-action:none;border-radius:16px"></canvas><div id="msg" style="color:#ffd4c5;font:18px Georgia">Scratch the card to reveal a message.</div><button onclick="document.getElementById('msg').textContent='You are my favourite chapter, Jaan.'">Reveal without scratching</button><script>const c=document.getElementById('c'),x=c.getContext('2d');x.fillStyle='#b77b91';x.fillRect(0,0,300,140);x.fillStyle='white';x.font='20px Georgia';x.fillText('Scratch here ♡',75,75);let n=0;function draw(e){const r=c.getBoundingClientRect();x.globalCompositeOperation='destination-out';x.beginPath();x.arc((e.clientX-r.left)*300/r.width,(e.clientY-r.top)*140/r.height,20,0,7);x.fill();if(++n>20)document.getElementById('msg').textContent='You are my favourite chapter, Jaan.'}c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);draw(e)};c.onpointermove=e=>{if(e.buttons||c.hasPointerCapture(e.pointerId))draw(e)}</script>""",height=220)
    st.stop()
if page == "Our universe":
    st.header("A universe of little secrets")
    found=st.session_state.setdefault("found",[])
    for i,col in enumerate(st.columns(3)):
        with col:
            for j in range(3):
                k=i*3+j
                if st.button("✦ Star "+str(k+1),key=f"star{k}"):
                    if k not in found: found.append(k)
                    st.session_state.star=k
    if "star" in st.session_state: st.info(cfg["reasons"][st.session_state.star])
    st.progress(len(found)/9,text=f"Treasure hunt: {len(found)}/9 stars")
    if len(found)==9: st.success(cfg["surprise"])
    st.header("Virtual rose garden")
    for i in range(5):
        with st.expander("🌹 Rose "+str(i+1)): st.write(cfg["reasons"][i+10])
    st.stop()
if page == "Our future":
    st.header("Dreams we can make together")
    for i,dream in enumerate(cfg["dreams"]): st.checkbox(dream,key=f"dream{i}")
    st.caption("Your selections last for this browser session.")
    st.stop()
if page == "Keepsake":
    st.header("Our digital love certificate")
    im=Image.new("RGB",(1200,800),"#321526")
    draw=ImageDraw.Draw(im)
    draw.rectangle((30,30,1170,770),outline="#e9b4a3",width=4)
    font=ImageFont.load_default(size=42)
    for y,line in [(140,"FOREVER MY JAAN"),(290,cfg["her_name"]),(360,"&"),(430,cfg["your_name"]),(580,"Since "+cfg["anniversary"])]:
        draw.text((600,y),line,font=font,fill="#ffe0d0",anchor="mm")
    buf=io.BytesIO(); im.save(buf,format="PNG")
    st.image(buf.getvalue())
    st.download_button("Download our keepsake",buf.getvalue(),"forever-my-jaan.png","image/png")
    st.stop()
if page == "Private editor":
    admin=secret("ADMIN_PASSCODE")
    if not admin:
        st.info("Set ADMIN_PASSCODE in Streamlit secrets to enable the private editor.")
        st.stop()
    if not st.session_state.get("admin_ok"):
        with st.form("admin_gate"):
            attempt=st.text_input("Admin passcode",type="password")
            if st.form_submit_button("Unlock editor"):
                if hmac.compare_digest(attempt.encode(),admin.encode()):
                    st.session_state.admin_ok=True
                    st.rerun()
                else: st.error("Incorrect passcode")
        st.stop()
    st.caption("Edit and download configuration; replace config.json in GitHub to publish. No server-side persistence.")
    edited=st.text_area("Configuration",json.dumps(cfg,ensure_ascii=False,indent=2),height=400)
    try:
        candidate=json.loads(edited)
        if not isinstance(candidate,dict) or not all(k in candidate for k in cfg): raise ValueError("Missing required keys")
        st.download_button("Download updated config.json",json.dumps(candidate,ensure_ascii=False,indent=2),"config.json","application/json")
    except (ValueError,TypeError): st.error("Invalid configuration")
    st.stop()
if page == "Memories & music":
    st.header("Our soundtrack and memories")
    if cfg.get("lyrics"): st.write(cfg["lyrics"])
    for voice in sorted((ROOT/"assets").glob("voice.*")):
        if voice.suffix.lower() in {".mp3",".wav",".ogg"}: st.audio(str(voice))
    for video in sorted((ROOT/"assets").glob("*.mp4")): st.video(str(video))
    if not any((ROOT/"assets").glob("*.mp4")): st.caption("A personal video can be added to assets.")
for music in [p for p in sorted((ROOT/'assets').glob('*.mp3')) if p.stem != 'voice'][:1]:
    st.caption('Our soundtrack · press play')
    st.audio(music.read_bytes(),format='audio/mp3')
st.header('Every day, I choose you')
try:
    start=date.fromisoformat(cfg['anniversary'])
    days=(datetime.now(ZoneInfo('Pacific/Fiji')).date()-start).days
    if days<0: raise ValueError('Future date')
    st.markdown(f'<div class="panel" style="text-align:center"><div style="font-size:3rem;color:#ffd1bc">{days:,}</div>days of our story, and counting ♡<br><small>Since 20 February 2023 · Patricia &amp; Jayshil</small></div>',unsafe_allow_html=True)
except (ValueError,TypeError):
    st.markdown('<div class="panel" style="text-align:center">One day at a time. One lifetime together.</div>',unsafe_allow_html=True)
st.header('Our story')
for i,item in enumerate(cfg['timeline'],1):
    st.markdown(f'<div class="panel"><span class="eyebrow">CHAPTER {i:02}</span><h3>{esc(item["title"])}</h3>{esc(item["text"])}</div>',unsafe_allow_html=True)
st.header('Little reasons, endless love')
for i,reason in enumerate(cfg['reasons'],1):
    with st.expander(f'♡  Open reason {i:02}'):
        st.write(reason)
st.header('Our memories')
photos=sorted(p for p in (ROOT/'assets').iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'})
if photos:
    cols=st.columns(2)
    for i,p in enumerate(photos):
        with cols[i%2]: st.image(str(p),caption=cfg.get('captions',{}).get(p.name,''),use_container_width=True)
else:
    st.markdown('<div class="panel">The best pictures are the moments we carry in our hearts. ♡</div>',unsafe_allow_html=True)
st.header('A letter from my heart')
with st.expander('Break the seal 💌'):
    st.markdown(f'<div class="panel letter">{esc(cfg["letter"])}\n\n{esc(cfg["your_name"])}</div>',unsafe_allow_html=True)
st.header('A jar full of love')
st.caption('Whenever you need a little reminder, open the jar.')
if st.button('Pick a love note ♡',use_container_width=True):
    options=[r for r in cfg['reasons'] if r!=st.session_state.get('note')] or cfg['reasons']
    st.session_state.note=random.choice(options) if options else 'You are loved.'
if 'note' in st.session_state:
    st.markdown(f'<div class="panel">{esc(st.session_state.note)}</div>',unsafe_allow_html=True)
st.header('One last thing…')
if st.button('Reveal my final surprise ❤️',use_container_width=True):
    st.session_state.revealed=True
    st.balloons()
if st.session_state.get('revealed'):
    st.markdown(f'<div class="panel" style="text-align:center;font-family:Georgia;font-size:1.4rem">❤️<br>{esc(cfg["surprise"])}</div>',unsafe_allow_html=True)
st.markdown(f'<div class="hero" style="padding:35px 0"><div class="eyebrow">MADE WITH LOVE · {esc(cfg["your_name"])}</div>♡</div>',unsafe_allow_html=True)
