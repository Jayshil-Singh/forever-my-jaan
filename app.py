import streamlit as st
import json, random, html
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent
cfg = json.loads((ROOT / 'config.json').read_text(encoding='utf-8'))
st.set_page_config(page_title='Forever My Jaan | Patricia & Jayshil', page_icon='💌', layout='centered')
esc = lambda s: html.escape(str(s))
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
for music in sorted((ROOT/'assets').glob('*.mp3'))[:1]:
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
        with cols[i%2]: st.image(str(p),use_container_width=True)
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
