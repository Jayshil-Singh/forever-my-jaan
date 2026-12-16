import streamlit as st
import json, random, html, hmac, io
from cms import load_local, THEMES, PAGES, unlocked
from streamlit.errors import StreamlitSecretNotFoundError
from PIL import Image, ImageDraw, ImageFont
import streamlit.components.v1 as components
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent
cfg = load_local()
st.set_page_config(page_title='Forever My Jaan | Patricia & Jayshil', page_icon='💌', layout='centered', initial_sidebar_state='collapsed')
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
:root{--rose:#efb6bb;--gold:#f4d4a5;--ink:#160c17}
.stApp{background:radial-gradient(ellipse at 12% 0%,#63263f66,transparent 45%),radial-gradient(ellipse at 90% 35%,#56233d55,transparent 50%),linear-gradient(150deg,#210f20,#100b16 70%);color:#f9e9e5}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1050px;padding:2rem 2rem 5rem}
h1,h2,h3{font-family:Georgia,'Times New Roman',serif!important;color:#ffe6d2!important;font-weight:400!important;letter-spacing:-.025em}
h2{margin-top:1.5rem!important}
p,label{color:#f7dedb}
.hero{text-align:center;padding:clamp(40px,8vw,100px) 20px 45px;position:relative;border:1px solid #e8bca344;border-radius:32px;background:radial-gradient(ellipse at top,#9e456044,transparent 70%),linear-gradient(135deg,#ffffff08,#ffffff02);overflow:hidden;box-shadow:0 25px 90px #0005}
.hero h1{font-size:clamp(2.8rem,8vw,6rem);line-height:1.05;margin:24px 0}
.hero p{max-width:580px;margin:0 auto;line-height:1.9;font-family:Georgia,serif;font-size:clamp(1rem,2vw,1.25rem)}
.eyebrow{letter-spacing:.23em;font-size:.7rem;color:#f4d4a5;text-transform:uppercase}
.seal{display:grid;place-items:center;margin:0 auto 24px;width:80px;height:80px;border:1px solid #f4d4a599;border-radius:50%;color:#f4d4a5;font:30px Georgia;box-shadow:0 0 35px #efb6bb33,inset 0 0 20px #efb6bb22}
.panel{background:linear-gradient(135deg,#ffffff0c,#e7a18c0b);border:1px solid #e7a18c40;border-radius:24px;padding:28px;margin:12px 0;line-height:1.8;box-shadow:0 12px 35px #0002}
.letter{font-family:Georgia,serif;font-size:1.15rem;white-space:pre-wrap}
.stButton button,.stDownloadButton button,[data-testid="stFormSubmitButton"] button{background:linear-gradient(110deg,#f7d9b8,#e7a4af);color:#341626;border:1px solid #f7d9b8;border-radius:16px;padding:.75rem 1.3rem;min-height:48px;font-weight:600;transition:transform .2s,box-shadow .2s}
.stButton button:hover,.stDownloadButton button:hover{transform:translateY(-2px);box-shadow:0 6px 24px #efb6bb40;color:#341626}
button:focus-visible{outline:3px solid #fff0cf!important;outline-offset:3px}
[data-testid="stExpander"]{border:1px solid #e7a18c40;border-radius:18px;background:#ffffff06;overflow:hidden}
[data-testid="stExpander"] summary{padding:14px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#32182d,#1a1020);border-right:1px solid #e7a18c33}
[data-testid="stImage"] img{border-radius:12px;border:5px solid #f8e5d8;box-shadow:0 10px 30px #0005}
[data-testid="stAlert"]{border-radius:18px}
.spark{position:fixed;pointer-events:none;z-index:0;color:#f7b9bb;opacity:.22;animation:float 15s linear infinite}
@keyframes float{from{transform:translateY(105vh) rotate(0deg)}to{transform:translateY(-15vh) rotate(35deg)}}
.chapter{padding:22px 0 8px;text-align:center}
.chapter h2{font-size:clamp(2rem,5vw,3.5rem);margin:8px 0!important}
.counter-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:16px 0}
.counter-cell{background:#ffffff09;border:1px solid #f4d4a544;border-radius:18px;padding:18px 5px;text-align:center}
.counter-cell strong{display:block;font:clamp(1.6rem,5vw,3rem) Georgia;color:#ffe0bd;font-variant-numeric:tabular-nums}
.counter-cell small{font-size:.7rem;letter-spacing:.12em;color:#f0c4c5;text-transform:uppercase}
@media(max-width:600px){.block-container{padding:1rem .85rem 3rem}.hero{padding:42px 12px 30px;border-radius:22px}.panel{padding:18px}.counter-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(prefers-reduced-motion:reduce){.spark{display:none}*{animation:none!important;transition:none!important}}
</style>''', unsafe_allow_html=True)
if cfg['particles']:
    st.markdown(''.join(f'<span aria-hidden="true" class="spark" style="left:{i*7%100}%;animation-delay:-{i*1.7}s;font-size:{12+i%4*5}px">{ "♡" if i%2 else "✦"}</span>' for i in range(15)),unsafe_allow_html=True)
bg,gold,rose=THEMES[cfg["theme"]]
st.markdown(f"<style>.stApp{{background:radial-gradient(ellipse at top,{rose}33,transparent 55%),{bg}}} .eyebrow,.seal{{color:{gold}}} h1,h2,h3{{color:{gold}!important}} .stButton button{{background:linear-gradient(110deg,{gold},{rose})}}</style>",unsafe_allow_html=True)
if not st.session_state.get("opened"):
    st.markdown(f'<div class="hero"><div class="seal">J ♡ P</div><div class="eyebrow">A LITTLE CORNER OF THE UNIVERSE · JUST FOR YOU</div><h1>Forever My Jaan<br><span style="font-size:.55em">{esc(cfg["her_name"])}</span></h1><p>Of all the people in this world, my heart found you.<br>And if I had a thousand lifetimes, I would still search for you in every single one.</p><div style="font-size:2rem;color:#f4b5b5">♡</div></div>',unsafe_allow_html=True)
if 'opened' not in st.session_state: st.session_state.opened=False
if not st.session_state.opened:
    if st.button('Open your surprise 💌',use_container_width=True):
        st.session_state.opened=True
        st.rerun()
    st.stop()
st.markdown('<div style="text-align:center;padding:12px 0"><span class="eyebrow">J ♡ P &nbsp; · &nbsp; FOREVER MY JAAN</span></div>',unsafe_allow_html=True)
pages = [p for p in PAGES if p not in cfg["hidden_pages"]]
page = st.radio("Explore our universe", pages, horizontal=True, label_visibility="collapsed", key="chapter_nav")
chapter_titles = {"Our story":"Every lifetime, you","Love letters":"Words from my heart","Play together":"Little moments of joy","Our universe":"Written in the stars","Memories & music":"Our little forever","Our future":"All our tomorrows","Keepsake":"A piece of our story","Storybook":"Pages of our love","Time capsules":"For a future tomorrow"}
st.markdown(f'<div class="chapter"><div class="eyebrow">CHAPTER {pages.index(page)+1:02} · {esc(page)}</div><h2>{esc(chapter_titles[page])}</h2></div>',unsafe_allow_html=True)
if page == "Storybook":
    index=st.number_input("Turn to page",min_value=1,max_value=len(cfg["timeline"]),step=1)
    chapter=cfg["timeline"][index-1]
    st.markdown(f'<div class="panel"><div class="eyebrow">PAGE {index}</div><h2>{esc(chapter["title"])}</h2>{esc(chapter["text"])}</div>',unsafe_allow_html=True)
    st.stop()
if page == "Time capsules":
    today=datetime.now(ZoneInfo("Pacific/Fiji")).date()
    for row in cfg["capsules"]:
        if date.fromisoformat(row["date"])>today:
            st.caption("A sealed surprise unlocks on "+row["date"])
    for row in unlocked(cfg["capsules"],today):
        with st.expander(row["title"]): st.write(row["message"])
    if not cfg["capsules"]: st.caption("More surprises are waiting to be written.")
    st.stop()
if page == "Our story":
    hour=datetime.now(ZoneInfo("Pacific/Fiji")).hour
    st.write(("Good morning" if hour<12 else "Good afternoon" if hour<18 else "Good evening")+", Jaan ♡")
    @st.fragment(run_every="1s")
    def live_counter():
        now = datetime.now(ZoneInfo("Pacific/Fiji"))
        start = datetime.combine(date.fromisoformat(cfg["anniversary"]), datetime.min.time(), tzinfo=ZoneInfo("Pacific/Fiji"))
        seconds = max(0, int((now-start).total_seconds()))
        d, rem = divmod(seconds,86400)
        h, rem = divmod(rem,3600)
        m, s = divmod(rem,60)
        cells = "".join(f'<div class="counter-cell"><strong>{value}</strong><small>{label}</small></div>' for label,value in [("Days",f"{d:,}"),("Hours",f"{h:02}"),("Minutes",f"{m:02}"),("Seconds",f"{s:02}")])
        st.markdown(f'<div class="panel" style="text-align:center"><div class="eyebrow">SINCE {start.strftime("%d %B %Y").upper()}</div><div class="counter-grid">{cells}</div>Every second with you matters.</div>', unsafe_allow_html=True)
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
    if "reason" in st.session_state: st.success(cfg["reasons"][min(st.session_state.reason,len(cfg["reasons"]))-1])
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
if page == "Memories & music":
    st.header("Our soundtrack and memories")
    if cfg.get("lyrics"): st.write(cfg["lyrics"])
    for voice in sorted((ROOT/"assets").glob("voice.*")):
        if voice.suffix.lower() in {".mp3",".wav",".ogg"}: st.audio(str(voice))
    for video in sorted((ROOT/"assets").glob("*.mp4")): st.video(str(video))
    if not any((ROOT/"assets").glob("*.mp4")): st.caption("A personal video can be added to assets.")
tracks=[p for p in sorted((ROOT/'assets').glob('*.mp3')) if p.stem != 'voice']
if tracks:
    music=st.selectbox("Our soundtrack",[p.name for p in tracks])
    st.audio((ROOT/"assets"/music).read_bytes(),format="audio/mp3")
st.header('Every day, I choose you')
try:
    start=date.fromisoformat(cfg['anniversary'])
    days=(datetime.now(ZoneInfo('Pacific/Fiji')).date()-start).days
    if days<0: raise ValueError('Future date')
    st.markdown(f'<div class="panel" style="text-align:center"><div style="font-size:3rem;color:#ffd1bc">{days:,}</div>days of our story, and counting ♡<br><small>Since {esc(cfg["anniversary"])} · {esc(cfg["her_name"])} &amp; {esc(cfg["your_name"])}</small></div>',unsafe_allow_html=True)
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
