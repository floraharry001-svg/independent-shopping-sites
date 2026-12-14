"""Build autonomous static sites. No dependencies outside the Python standard library."""
from pathlib import Path
from html import escape as esc
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import argparse,base64,csv,json,re,zipfile,shutil,hashlib
LIT="https://litbuycn.com/"
CATS=['Shoes','Hoodies/Sweaters','T-Shirts','Jackets','Pants/Shorts','Headwear','Sets','underwear/underpants','Jersey','Accessories']
LINKS=[LIT+'category-911-Shoes.html']+[f'{LIT}search-{n}/name/Shoes.html' for n in range(912,921)]
COLORS=['#ffb4ca','#c4b0ff','#9edbff','#ffce79','#c0eda6','#ffacca','#a2e6ff','#d8c3ff','#baf1da','#ffda61']
DRAW={
'bag':'M4 7H20L21 21H3ZM8 9V6a4 4 0 0 1 8 0v3',
'book':'M12 6Q8 2 2 4V19Q8 17 12 21Q16 17 22 19V4Q16 2 12 6V21',
'sheet':'M3 3h18v18H3z M3 9h18M3 15h18M9 9v12M15 9v12',
'search':'M11 3a8 8 0 1 0 .001 16A8 8 0 0 0 11 3ZM17 17l5 5',
'close':'M5 5L19 19M5 19L19 5','menu':'M3 6h18M3 12h18M3 18h18',
'home':'M2 11L12 3l10 8M5 9v12h5v-7h4v7h5V9',
'down':'M6 9l6 6 6-6',
'grid':'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z',
'globe':'M12 2a10 10 0 1 0 .01 20A10 10 0 0 0 12 2ZM2 12h20M12 2C6 7 6 17 12 22C18 17 18 7 12 2Z',
'star':'M12 1v22M1 12h22M4 4l16 16M4 20L20 4',
'plus':'M12 4v16M4 12h16','check':'M4 12l5 5 11-11',
'pin':'M20 10Q20 15 12 22Q4 15 4 10a8 8 0 0 1 16 0M15 10a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
'tag':'M2 3h10l10 10-9 9L2 11zM8 7a1 1 0 1 1-2 0a1 1 0 1 1 2 0'
}
def icon(n):
 return f'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{DRAW[n]}"/></svg>'
MARK='<svg aria-hidden="true" viewBox="0 0 44 44" fill="none" xmlns="http://www.w3.org/2000/svg"><g transform="rotate(-20 22 22)" stroke="#101124" stroke-width="2.1"><circle cx="22" cy="22" r="18" fill="#e2ff4b"/><ellipse cx="22" cy="22" rx="8.5" ry="18"/><path d="M4 22H40M7 12Q22 18 37 12M7 32Q22 26 37 32"/></g><path d="M35 0Q36 8 44 9Q36 10 35 18Q34 10 26 9Q34 8 35 0" fill="#fff"/></svg>'
def external(url,body,cls=''):
 assert url.startswith('https://')
 return f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener nofollow">{body}</a>'
def cats(tile=False):
 items=[]
 for i,(c,url) in enumerate(zip(CATS,LINKS)):
  label=esc(c).replace('/','/<wbr>')
  pic=f'<span class="pic" style="background-position:{i%5*25}% {i//5*100}%"></span>'
  items.append(external(url,f'<span class="art" style="--paint:{COLORS[i]}">{pic}</span><span>{label}</span>','cat' if tile else 'choice'))
 return ''.join(items)
def categories():
 return f'<section class="wide category" id="categories"><div class="line"><h2>{icon("tag")}Shop by category</h2><span class="hint">{icon("globe")} Opens on Litbuy</span></div><div class="catlist">{cats(True)}</div></section>'
def dialog(key,title,content):
 return f'<dialog id="{key}" aria-labelledby="{key}-title"><div class="modal"><div class="handle"></div><div class="line"><h2 id="{key}-title">{title}</h2><button class="close" aria-label="Close">{icon("close")}</button></div>{content}</div></dialog>'
def table(d,edit):
 head=''.join('<th scope="col">'+esc(h)+'</th>' for h in d['columns'])
 body=''
 for idx,row in enumerate(d['rows']):
  body+='<tr>'
  for j,v in enumerate(row):
   body+='<td>'+(f'<input aria-label="{esc(d["columns"][j])} row {idx+1}" maxlength="256" value="{esc(str(v))}">' if edit else esc(str(v)))+'</td>'
  body+='</tr>'
 return f'<div class="scroller" tabindex="0" role="region" aria-label="Example rows"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

CSS=r'''@font-face{font-family:Display;src:url(display.woff) format("woff");font-weight:700;font-style:italic;font-display:swap}
:root{--ink:#14132a;--acid:#dfff49;--violet:#6442ed;--paper:#faf9f4;--line:2px solid var(--ink);--shadow:3px 3px 0 var(--ink);--space:clamp(1.65rem,2.5vw,2.35rem);color:var(--ink);background:var(--paper);font-family:Arial,Helvetica,sans-serif;font-size:100%;scroll-padding-top:5rem}
*{box-sizing:border-box}
body,h1,h2,h3,p{margin:0}
a,button,summary,input,select{-webkit-tap-highlight-color:transparent;color:inherit;font:inherit}
a{text-decoration:none}
p{line-height:1.55}
button,summary,select{cursor:pointer}
button,input,select{border:0;background:none;padding:0}
button,a,summary{touch-action:manipulation}
svg{flex:none;display:block}
:focus-visible{outline:3px solid #1773ed;outline-offset:4px}
[hidden],.menuicon,.dock{display:none!important}
::selection{background:#ffe267;color:var(--ink)}
.wide{width:min(90%,1280px);margin-inline:auto}
.skip{position:fixed;top:-8rem;left:1rem;background:white;padding:1rem;color:var(--ink);z-index:60}
.skip:focus{top:.5rem}
header{background:rgba(13,12,34,.94);color:white;backdrop-filter:blur(22px) saturate(140%);-webkit-backdrop-filter:blur(22px) saturate(140%);position:sticky;top:0;z-index:25;border-bottom:1px solid #ffffff25}
.nav,.nav nav,.nav nav>a,.brand,.drop summary,.find,.hint,.kicker,.actions,.btn,.line,h2,.city,.query,.sort,.tools,.local,.tools button,.ref h3,.articlelinks,.controls{display:flex;align-items:center}
.nav{min-height:4.3rem;justify-content:space-between;gap:1.5rem}
.brand{font-weight:1000;letter-spacing:-1.35px;font-size:1.55rem;gap:.42rem;color:white;white-space:nowrap}
.brand b{color:var(--acid)}
.brand svg{width:2.55rem;height:2.55rem}
.nav nav{gap:clamp(1.15rem,2.7vw,2.9rem);font-size:.96rem;font-weight:700}
.nav nav>a,.drop summary{padding:.9rem 0;gap:.4rem}
.nav a:hover,summary:hover,.drop[open] summary{color:var(--acid)}
summary{list-style:none}
summary::-webkit-details-marker{display:none}
.drop summary svg,.hint svg,.city svg,.sort svg{width:1rem;height:1rem}
.drop[open] summary svg{transform:rotate(180deg)}
.drop{position:relative}
.dropbox{position:absolute;top:3.4rem;left:50%;transform:translateX(-50%);width:28rem;background:#18162c;color:white;box-shadow:0 16px 40px #0f062637;border:1px solid #ffffff38;border-radius:1rem;padding:1.15rem;max-height:75vh;overflow:auto}
.dropbox>div,.twocol{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;padding-top:.8rem}
.dropbox strong{color:#e4e2fb;font-size:.92rem}
.choice{display:flex;align-items:center;gap:.5rem;min-width:0;font-size:.89rem;padding:.25rem 0}
.choice:hover{color:var(--acid)}
.choice .art{width:2.4rem;height:2.4rem;flex:none;border-radius:.5rem}
.find{gap:.6rem;border:1px solid #ffffff52;background:#ffffff0d;color:#fff;font-size:.9rem;border-radius:2rem;padding:.54rem .72rem .54rem .9rem}
.find:hover{background:#ffffff21}
kbd{font:inherit;min-width:1.4rem;border:1px solid #ffffff55;color:#fff;border-radius:5px;padding:1px;margin-left:.75rem}
.hero{color:white;position:relative;isolation:isolate;overflow:hidden;background:#27116c url(cover.webp) no-repeat center 37%/cover;border-bottom:3px solid var(--ink)}
.paris{background-color:#025050;background-image:url(cover.webp)}
.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#1406467d 0%,#1a0b4d42 34%,transparent 61%),linear-gradient(55deg,#0f0d39a8 12%,transparent 44%);z-index:-1}
.paris:before{background:linear-gradient(90deg,#062834aa,transparent 60%)}
.hero-inner{position:relative;display:flex;align-items:center;min-height:clamp(23rem,29vw,28rem);padding-block:1.6rem}
.kicker,.city,.read span,.read small,.hint{font-weight:700;font-size:.8rem;line-height:1.3;gap:.45rem}
.kicker,.city{text-transform:uppercase;letter-spacing:.085em}
.kicker{color:var(--acid);gap:.56rem}
.kicker svg{stroke-width:3;width:1.2rem;height:1.2rem}
.copy{min-width:0;max-width:50%}
h1{text-wrap:balance}
.copy h1{font:italic 700 clamp(3.8rem,5.85vw,5.85rem)/.92 Display,Impact,sans-serif;letter-spacing:-.028em;margin:.52rem 0 1rem;text-transform:uppercase}
.copy h1>*{display:block;width:max-content;max-width:100%;padding:0 .13em .07em 0;margin-bottom:-.07em;filter:drop-shadow(1px 2px 0 #111026) drop-shadow(2px 3px 0 #120f2b)}
.copy h1 em{color:#ffdf45;background:linear-gradient(#ffff9e 4%,#ffe84d 43%,#ffb42c 87%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(1px 2px #ef5a34) drop-shadow(1px 2px #f73870) drop-shadow(2px 3px #1b103e)}
.copy p{font-size:clamp(1rem,1.25vw,1.15rem);max-width:28rem;line-height:1.43;text-wrap:pretty;font-weight:500;text-shadow:0 1px 3px #13052c}
.actions,.tools,.articlelinks{gap:.85rem;flex-wrap:wrap;margin-top:1.15rem}
.btn,.local,.tools button{width:fit-content;gap:.5rem;font-weight:750;border:var(--line);background:#fff;color:var(--ink);padding:.84rem 1.15rem;border-radius:.72rem;box-shadow:var(--shadow);transition:transform .17s ease,box-shadow .17s ease;justify-content:center}
.lime,.local,.tools #download{background:var(--acid)}
.btn:hover,.tools button:hover,.local:hover,.cat:hover .art{transform:translate(-1px,-3px);box-shadow:4px 6px 0 var(--ink)}
.copy small{display:block;margin-top:.79rem;font-size:.8rem;color:#f3f0ff;text-shadow:0 1px 2px #171234}
.city{position:absolute;right:0;bottom:1.4rem;background:var(--ink);padding:.5rem .8rem;border:1px solid #ffffff78;border-radius:3rem;color:white;font-size:.75rem}
.city svg{color:var(--acid)}
.line{justify-content:space-between;gap:.9rem;flex-wrap:wrap}
main>section.wide{padding-block:var(--space)}
main>section.wide+section.wide{border-top:1.5px solid #d2d0d4}
h2{font-size:clamp(1.55rem,2.25vw,2.05rem);letter-spacing:-.048em;gap:.62rem;line-height:1.15;font-weight:850;text-wrap:balance}
h2 svg{width:1em;height:1em;stroke:var(--violet);stroke-width:2.4px}
.hint{color:#514f65;font-size:.9rem;font-weight:500}
.catlist{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:clamp(.55rem,1.04vw,1.05rem);margin-top:1.15rem}
.cat{display:flex;flex-direction:column;align-items:center;gap:.83rem;text-align:center;font-weight:700;font-size:clamp(.875rem,1vw,.96rem);line-height:1.12;letter-spacing:-.025em}
.art{display:grid;place-items:center;background:var(--paint);overflow:hidden}
.cat .art{width:100%;aspect-ratio:1.18;border:var(--line);border-radius:1rem;box-shadow:var(--shadow);transition:transform .17s ease,box-shadow .17s ease}
.pic{height:79%;aspect-ratio:1;background-image:url(icons.webp);background-repeat:no-repeat;background-size:500% 200%;filter:drop-shadow(1px 2px 0 #0002)}
.cat:hover,.pair a:hover,.crumb a:hover,.articlelinks .source:hover{color:var(--violet)}
.controls{gap:.7rem}
#count{font-size:.93rem;letter-spacing:0;display:inline-block;background:#e7e1ff;color:#4626b8;border-radius:2rem;padding:.27rem .63rem}
.query,.sort{border:1.5px solid #aaa8b7;background:white;border-radius:.72rem;position:relative}
.query{gap:.65rem;padding:.75rem .9rem;min-width:0}
.query input{width:100%;min-width:0;outline:0}
.query input::placeholder{color:#696677;opacity:1}
.query:focus-within{outline:2px solid var(--violet);outline-offset:1px}
.controls .query{width:min(22rem,33vw)}
.sort svg{position:absolute;right:.8rem;pointer-events:none}
.sort select{appearance:none;position:relative;padding:.78rem 2.3rem .78rem 1rem;font-weight:600;font-size:.94rem}
#cards,.reads{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.18rem;margin-top:1.3rem}
.card,.read,.ref{border:var(--line);border-radius:1rem;box-shadow:var(--shadow);background:white;overflow:hidden;min-width:0}
.cardtop{display:flex;align-items:center;gap:.9rem;padding:1.05rem 1.1rem;background:radial-gradient(#15132925 .9px,transparent 1px) right/6px 6px,var(--paint);position:relative;isolation:isolate}
.cardtop:before{content:"";position:absolute;inset:0;background:linear-gradient(105deg,var(--paint) 60%,transparent);z-index:-1}
.letter{display:grid;place-items:center;height:3.4rem;aspect-ratio:1;background:#fffef8;border:var(--line);border-radius:50%;font:italic 700 1.62rem/1 Display,sans-serif;letter-spacing:-1px;box-shadow:2px 2px 0 var(--ink);transform:rotate(-8deg)}
.card h3{font-size:clamp(1.35rem,1.68vw,1.6rem);letter-spacing:-.055em}
.card p{font-size:.91rem;line-height:1.25;margin-top:4px}
.pair{display:grid;grid-template-columns:42fr 58fr;border-top:var(--line)}
.pair a,.quick a,.choice,.read span,#results a{display:flex;align-items:center;gap:.45rem;font-weight:700}
.pair a{justify-content:center;padding:.94rem .3rem;font-size:.93rem}
.pair a+a{border-left:var(--line)}
.pair svg,.read svg,#results svg{width:1.05rem;height:1.05rem}
.pair a:hover,.quick a:hover,#results a:hover{background:#f0ebff}
#empty{margin:1rem 0}
#clear,.source,.crumb a,footer a:not(.brand),noscript a{text-decoration:underline;text-underline-offset:.2em;font-weight:700}
.read{padding:1.25rem;position:relative;border-top:.52rem solid var(--paint)}
.read:hover{background:#f4f1ff}
.read>div{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:.45rem}
.read small{font-weight:500;color:#595269}
.read h3{font-size:1.3rem;line-height:1.12;letter-spacing:-.036em;margin:.87rem 0 .6rem}
.read p{font-size:1rem;color:#49465b;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.notes h2{margin-bottom:1rem}
.notes details{border-bottom:1px solid #bdbbcc}
.notes summary{font-size:1.1rem;font-weight:700;display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:1.05rem 0}
.notes summary:hover{color:#5332cb}
.notes summary:after{content:"+";font-size:1.5rem}
.notes details[open] summary:after{content:"−"}
.notes p{padding-bottom:1rem;max-width:52rem;color:#454053}
footer{background:var(--ink);padding:2.6rem 0;color:#fff;margin-top:1.6rem}
footer .wide{display:flex;align-items:center;gap:2.35rem;justify-content:space-between}
footer p{max-width:46rem;color:#e0def0;font-size:.93rem}
body.locked{overflow:hidden}
dialog{border:var(--line);border-radius:1.4rem;background:white;color:var(--ink);padding:0;width:min(94%,35rem);max-width:100vw;max-height:86dvh;box-shadow:5px 5px var(--ink)}
dialog::backdrop{background:#080919a8;backdrop-filter:blur(5px)}
.modal{padding:1.5rem}
.handle{display:none}
.modal h2{font-size:1.7rem}
.modal h3{margin-top:1.4rem}
.close{padding:.5rem;border:1px solid #c2c0d0;border-radius:100%}
.modal .query,.quick{margin-top:1rem}
#results{max-height:54vh;overflow-y:auto;margin-top:.75rem}
#results>div{display:grid;grid-template-columns:1fr auto;align-items:center;border-top:1px solid #dedbe6}
#results a{padding:.95rem .45rem;min-width:0}
#results a+a{font-size:.9rem;color:#4b2ac0}
.quick{display:flex;gap:.6rem}
.quick a{border-radius:.65rem;background:#ece9ff;padding:.7rem;flex:1;justify-content:center;font-size:.95rem}
.twocol .choice:hover{color:var(--violet)}
.feature{display:grid;grid-template-columns:minmax(0,2fr) minmax(15rem,1fr);gap:1.5rem}
.feature .reads{grid-template-columns:repeat(2,minmax(0,1fr))}
.ref{background:#e6deff;align-self:start;padding:1.4rem}
.ref h3{font-size:1.25rem;gap:.5rem;letter-spacing:-.02em}
.ref p,.sample>p,.work>p{margin:.75rem 0 1rem;max-width:60rem}
.ref a{display:inline-block;font-size:.96rem}
.scroller{overflow-x:auto;border:var(--line);border-radius:.85rem;background:white}
table{border-collapse:collapse;width:100%;text-align:left}
td,th{border:1px solid #d1cddd;border-width:0 1px 1px 0;padding:1rem;min-width:8rem}
th{background:#272544;color:white;font-size:.96rem}
tr:last-child td{border-bottom:none}
tr :last-child{border-right:none}
.work td{padding:0}
td input{width:100%;min-width:10.5rem;display:block;padding:1rem}
td input:focus{outline:3px solid #7152ff;outline-offset:-3px;background:#f1edff}
.tools #download{margin-left:auto}
.work [role=status]{font-size:.95rem;padding-top:.95rem}
.articlebox{display:grid;grid-template-columns:minmax(0,2fr) minmax(17rem,1fr);gap:clamp(2rem,6vw,6rem);padding-block:3rem;max-width:1160px}
.crumb{margin-bottom:2.25rem;font-size:.95rem}
article .kicker{color:#5c39d2}
article h1{font:italic 700 clamp(2.6rem,4.7vw,4.6rem)/1 Display,sans-serif;letter-spacing:-.02em;margin:1rem 0 1.9rem}
article h2{font-size:1.52rem;margin:1.8rem 0 .65rem}
article p{font-size:1.14rem;line-height:1.75;color:#313043;overflow-wrap:anywhere}
.sidebar h2{margin-top:2.3rem;font-size:1.5rem}
.sidebar .reads{grid-template-columns:1fr}
@media(min-width:1680px){.hero{background-size:100% auto;background-position:center 35%}.hero-inner{min-height:29rem}}
@media(max-width:1130px){
 .wide{width:92%}.nav nav{gap:1.3rem}
 #cards,.reads{grid-template-columns:repeat(3,minmax(0,1fr))}
 #reading.wide:not(.feature) .reads{grid-template-columns:1fr 1fr}
 .catlist{gap:.58rem}.cat{font-size:.85rem}.cat .art{border-radius:.8rem}
 .copy{max-width:54%}.copy p{max-width:25rem}
 .hero:before{background:linear-gradient(90deg,#1007339e 5%,#17073e76 40%,transparent 68%)}
 .feature{grid-template-columns:1fr}.feature .ref{margin-top:.3rem}
}
@media(max-width:930px){
 .find span,.find kbd{display:none}.find{padding:.7rem}
 .hero-inner{min-height:22rem}.copy{max-width:62%}
 .catlist{grid-template-columns:repeat(5,minmax(0,1fr));gap:1rem}
 .cat .art{aspect-ratio:1.7}.cat{font-size:.91rem}
 .cardtop{padding:.9rem;gap:.6rem}.card h3{font-size:1.3rem}
 .letter{height:2.8rem;font-size:1.3rem}
 .pair a{font-size:.875rem;gap:.32rem}
 .articlebox{grid-template-columns:1fr}.sidebar .reads{grid-template-columns:repeat(2,minmax(0,1fr))}
 .hero{background-position:56% 50%}
}
@media(max-width:760px){
 :root{scroll-padding-top:4rem}
 .wide{width:91%}.brand{font-size:1.4rem}.brand svg{height:2.1rem;width:2.1rem}
 .nav{min-height:3.6rem;gap:.6rem}.nav nav{display:none}.find{margin-left:auto;border:0;background:transparent}
 .menuicon{display:block!important;padding:.6rem}
 .dock{display:flex!important;position:fixed;z-index:20;bottom:0;width:100%;padding:.44rem 4% calc(.44rem + env(safe-area-inset-bottom));background:rgba(14,13,35,.95);backdrop-filter:blur(20px);color:white;border-top:1px solid #ffffff38;box-shadow:0 -5px 20px #18112620}
 .dock>*{display:grid;place-items:center;gap:.25rem;flex:1;font-size:.78rem;font-weight:700;padding:.24rem}
 .dock svg{color:var(--acid);height:1.32rem;width:1.32rem}
 dialog{width:100%;margin:auto 0 0;border:0;border-radius:1.5rem 1.5rem 0 0;animation:slide .19s ease-out both}
 @keyframes slide{from{transform:translateY(50%)}to{transform:none}}
 .modal{padding:.15rem 5% calc(1.6rem + env(safe-area-inset-bottom))}
 .handle{display:grid;place-items:center;height:1.65rem;touch-action:none}
 .handle:after{content:"";width:3rem;height:5px;border-radius:1rem;background:#bab9c4}
 .city{display:none}.copy{max-width:80%}.copy h1{font-size:clamp(3rem,8vw,3.85rem)}
 .hero{background-position:64% center}.hero:before{background:linear-gradient(90deg,#19104ec4, #150d42a6 42%,transparent 81%),linear-gradient(0deg,#0f0d3be6 0%,transparent 66%)}
 .paris:before{background:linear-gradient(90deg,#032729ba, #0b3432b0 42%,transparent 85%),linear-gradient(0deg,#072c2fea,transparent 68%)}
 .copy p{max-width:22rem}.btn{padding:.78rem .9rem;font-size:.94rem;gap:.35rem}
 .hero-inner{min-height:21rem}
 .catlist{gap:1rem .6rem}.cat .art{aspect-ratio:1.22}.cat{font-size:.875rem;gap:.63rem}
 #cards{grid-template-columns:1fr 1fr;gap:1rem}
 .cardtop{padding:1rem}.pair a{padding:1rem .25rem}
 .controls{width:100%}.controls .query{flex:1}
 .feature .reads,.sidebar .reads{grid-template-columns:1fr}
 .line h2{font-size:1.52rem}
 footer{padding-bottom:calc(6.8rem + env(safe-area-inset-bottom))}
 footer .wide{display:grid;gap:1.2rem}
 .articlebox{padding-top:1.55rem}
 article p{font-size:1.05rem}
 .crumb{margin-bottom:1.55rem}
 .tools button,.local{font-size:.94rem;padding:.72rem}
}
@media(max-width:540px){
 .hero{background-position:76% top;background-size:auto 100%}
 .hero-inner{min-height:0;padding:1.35rem 0 1.2rem}
 .copy{max-width:100%;width:100%}
 .copy h1{font-size:clamp(2.38rem,9.45vw,3.23rem);margin:.74rem 0 1.2rem;line-height:.99}
 .copy p{max-width:79%;font-size:1rem;line-height:1.38}
 .copy small{font-size:.75rem}.kicker{font-size:.75rem;letter-spacing:.05em}
 .actions{display:grid;grid-template-columns:1fr 1fr;gap:.54rem;margin-top:1.1rem}
 .btn{border-radius:.65rem;font-size:clamp(.875rem,3.6vw,.97rem);padding:.85rem .15rem;width:100%;letter-spacing:-.025em}.btn svg{width:1.08rem}
 .line{gap:.85rem}.category .line{gap:.4rem}.category h2{font-size:1.37rem}
 .hint{font-size:.81rem;gap:.3rem}.hint svg{width:.95rem}
 .catlist{display:flex;margin:1rem -4.9% -.7rem;padding:0 4.9% .7rem;overflow-x:auto;scroll-snap-type:x proximity;scroll-padding-left:4.9%;scrollbar-width:thin;gap:.85rem}
 .cat{flex:none;width:5.84rem;scroll-snap-align:start}.cat .art{aspect-ratio:1.13}
 #cards,.reads,#reading.wide:not(.feature) .reads{grid-template-columns:1fr}
 #cards{gap:.95rem;margin-top:.95rem}
 .card{display:flex;justify-content:space-between;background:var(--paint)}
 .cardtop{flex:1;padding:.8rem;gap:.7rem}
 .pair{display:flex;flex-direction:column;border:0;border-left:var(--line);background:white}
 .pair a{justify-content:flex-start;padding:.85rem .69rem;min-height:44px;gap:.42rem}
 .pair a+a{border:0;border-top:var(--line)}
 .card h3{font-size:1.32rem}.card p{font-size:.9rem}
 .controls{gap:.52rem}.query{padding:.75rem .6rem;gap:.35rem}.sort select{padding-left:.6rem;padding-right:1.88rem}.sort svg{right:.5rem}
 .tools{gap:.53rem}.tools #download{margin:0}
 .articlelinks{align-items:flex-start;flex-direction:column;gap:1.25rem}
 .choice{font-size:.875rem;line-height:1.15;overflow-wrap:anywhere}
}
@media(max-width:370px){.letter,.hint svg,.btn svg{display:none}.cardtop{padding:.63rem}.hint{font-size:.78rem}.category h2{font-size:1.25rem}.twocol{gap:6px}.choice .art{width:2rem;height:2rem}.quick a{font-size:.88rem;padding:.64rem .42rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
.brand b{font-weight:750;font-style:italic}
.nav nav{margin-left:auto}
.nav .jump{font-weight:bold;display:flex;gap:.5rem;align-items:center;color:var(--ink);padding:.72rem 1rem;background:var(--acid);border-radius:.85rem}
.copy h1{font-size:clamp(3.6rem,5.36vw,5.5rem)}
.copy h1 em{font-size:.95em}
.copy h1 em i{font-size:.57em;vertical-align:top;position:relative;top:.16em}
.journal .reads{grid-template-columns:repeat(3,minmax(0,1fr))}
.first .line{align-items:center}
.checklist{display:grid;grid-template-columns:1.4fr 1fr;gap:2rem}
.checklist .line{margin-bottom:1.15rem}
.checklist output{background:#15162b;color:#fff;font-size:.93rem;padding:.35rem .8rem;border-radius:1rem;font-weight:700}
.task{display:flex;min-height:3rem;align-items:center;gap:.9rem;border-block-start:1px solid #d0cfd8;padding:.76rem 0;line-height:1.38;cursor:pointer}
.task input{width:1.26rem;height:1.26rem;accent-color:var(--violet);flex-shrink:0}
.task:has(:checked) span{color:#565465;text-decoration:line-through}
blockquote{margin:1rem 0}
.ref{background:var(--info,#e3defb)}
.read h3{font-size:1.42rem}
.work .line .source{display:flex;align-items:center;gap:.45rem}
.tagline{display:flex;gap:1.4rem;align-items:start}
.dock a,.dock button{color:white}
nav.crumb{line-height:1.5}
.crumb span{color:#6e677e}
@media(max-width:960px){.nav .jump{display:none}.nav nav{gap:1.1rem}.checklist{gap:1.2rem}}
@media(max-width:760px){.menuicon{margin-left:auto}.journal .reads,.checklist{grid-template-columns:1fr}.brand{font-size:1.32rem}.nav .brand{min-width:0}.copy h1{font-size:clamp(2.36rem,8.4vw,3.95rem)}.checklist h2{max-width:75%}.brand b{font-size:1rem}.nav .brand>span{line-height:1.15}.quick a{font-size:.88rem}.task{min-height:3.25rem}footer{margin-top:0}.articlelinks{gap:1.6rem}.sidebar .reads{grid-template-columns:1fr}}
@media(max-width:540px){.copy h1{font-size:clamp(2.18rem,9.42vw,3.22rem)}.copy h1 em{font-size:.98em}.copy p{max-width:75%}.nav .brand{font-size:1.32rem}.quick a{padding:.7rem .35rem}.nav .brand b{font-size:1.13rem}.work .line{align-items:start}.hero-inner{padding-block:1.2rem}.tools button{font-size:.88rem;padding:.68rem}.tools #download{margin-left:auto}.read{padding:1rem}.checklist output{font-size:.85rem}}
@media(max-width:375px){.brand svg{width:1.8rem}.nav .brand{font-size:1.2rem}.nav .brand b{font-size:.94rem}.quick{gap:.35rem}.copy p{max-width:85%}}
'''
JS=r''''use strict';
const one=(s,p=document)=>p.querySelector(s),all=(s,p=document)=>Array.from(p.querySelectorAll(s));
const sheets=all('dialog');
function openSheet(id){
  const d=document.getElementById(id);
  if(!d)return;
  sheets.filter(o=>o.open).forEach(o=>o.close());
  d.showModal();
  document.body.classList.add('locked');
  
}
all('[data-open]').forEach(b=>b.onclick=()=>openSheet(b.dataset.open));
sheets.forEach(d=>{
  one('.close',d).onclick=()=>d.close();
  d.addEventListener('click',e=>{if(e.target===d||e.target.closest('a'))d.close()});
  d.onclose=()=>{if(!one('dialog[open]'))document.body.classList.remove('locked')};
  let start;
  const handle=one('.handle',d);
  handle.ontouchstart=e=>start=e.touches[0].clientY;
  handle.ontouchend=e=>{if(e.changedTouches[0].clientY>start+54)d.close()};
});
const drop=one('.drop');
document.addEventListener('click',e=>{if(!drop.contains(e.target)||e.target.closest('a'))drop.open=false});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&drop.open){drop.open=false;one('summary',drop).focus()}
  if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.target.closest('input,textarea,[contenteditable]')){e.preventDefault();openSheet('menu')}
});
const work=one('.work');
if(work){
 const body=one('tbody',work), sample=body.innerHTML, cols=all('th',work).map(h=>h.textContent);
 const message=one('[role=status]',work);
 const labels=()=>all('tr',body).forEach((r,i)=>all('input',r).forEach((v,j)=>v.setAttribute('aria-label',cols[j]+' row '+(i+1))));
 labels();
 one('#add').onclick=()=>{
   const r=body.insertRow();
   cols.forEach(()=>{let input=document.createElement('input');input.maxLength=256;r.insertCell().append(input)});
   labels();one('input',r).focus();message.textContent='Row added.'
 };
 one('#reset').onclick=()=>{if(window.confirm('Restore the three sample rows? This clears your changes.')){body.innerHTML=sample;labels();message.textContent='Sample restored.'}};
 one('#download').onclick=()=>{
   const rows=all('tr',body).map(r=>all('input',r).map(i=>i.value));
   const quote=v=>'"'+(/^\s*[=+@-]/.test(v)?"'":"")+v.replace(/"/g,'""')+'"';
   const csv=[cols,...rows].map(r=>r.map(quote).join(',')).join('\r\n');
   const url=URL.createObjectURL(new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8;'}));
   let a=document.createElement('a');a.href=url;a.download=work.dataset.filename+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
   message.textContent=rows.length+' rows exported.'
 };
 work.oninput=()=>message.textContent='Download your changes before leaving this page.'
}
const checklist=one('.checklist');
if(checklist){
 const checks=all('input[type=checkbox]',checklist);
 const counter=one('output',checklist);
 const key=checklist.dataset.storage;
 let state=[];
 try{state=JSON.parse(localStorage.getItem(key)||'[]')}catch(e){}
 if(!Array.isArray(state))state=[];
 const refresh=()=>{
  const values=checks.map(box=>box.checked);
  counter.textContent=values.filter(Boolean).length+' / '+checks.length;
  try{localStorage.setItem(key,JSON.stringify(values))}catch(e){}
 };
 checks.forEach((box,i)=>{box.checked=Boolean(state[i]);box.onchange=refresh});
 refresh();
}
'''
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'guides.json').read_text(encoding='utf-8'))
CITIES=[('nyc','New York, USA'),('paris','Paris, France'),('london','London, UK'),('sf','San Francisco, USA')]
PALETTES=[('#dfff49','#e6deff','#6242db'),('#77f7d8','#ffdfec','#532cca'),('#ffde4b','#c4f3fa','#2943b5'),('#ffb7d6','#fff0ca','#932762'),('#9fecff','#e6f3cd','#2057be'),('#ffc275','#e3e1ff','#5b32b0')]
def slug(name,sheet):
 return re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')+('-spreadsheet-2027' if sheet else '-guide')
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(data,bytes):path.write_bytes(data)
 else:path.write_text(data,encoding='utf-8')
def textlimit(value,size=154):
 return value if len(value)<=size else value[:size-1].rsplit(' ',1)[0].rstrip(',.')+'…'
def validate_host(h):
 if len(h)>253 or not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+',h):raise ValueError(h)
 return h
class Site:
 def __init__(self,d,i,sheet,host,folder):
  self.d=d;self.i=i;self.sheet=sheet;self.id=slug(d['name'],sheet)
  self.brand=d['name']+(' Spreadsheet 2027' if sheet else ' Guide')
  self.kind='sheet' if sheet else 'guide'
  self.host=host;self.root=folder/self.id;self.production=not host.endswith(('.localhost','.invalid','.test'))
  self.origin='https://'+host+'/' if self.production else 'http://'+host+'/'
  self.photo,self.city=CITIES[(2*i+int(sheet)+(i//2))%4]
  self.accent,self.panel,self.purple=PALETTES[(i+int(sheet)*3)%len(PALETTES)]
  self.articles=d['articles'][3:6] if sheet else d['articles'][:3]
  self.urlmap={};self.pages=[]
  self.home='index.html' if not self.production else './'
  self.tool='Worksheet' if sheet else 'Checklist'
  self.rootlink='worksheet' if sheet else 'checklist'
 def nav(self,rel):
  home=rel+self.home
  logo=f'<a class="brand" href="{home}">{MARK}<span>{esc(self.d["name"])} <b>{"Sheets" if self.sheet else "Guide"}</b></span></a>'
  top=f"""<header><div class="wide nav">{logo}<nav aria-label="Main"><a href="{home}">Home</a><details class="drop"><summary>Categories {icon("down")}</summary><div class="dropbox"><strong>Categories on Litbuy</strong><div>{cats()}</div></div></details><a href="{home}#reading">Articles</a><a href="{home}#about">About</a></nav><a class="jump" href="{home}#{self.rootlink}">{icon("sheet" if self.sheet else "check")}{self.tool}</a><button class="menuicon" aria-label="Open navigation" data-open="menu">{icon("menu")}</button></div></header>"""
  shortcuts=f'<div class="quick"><a href="{home}">Home</a><a href="{home}#{self.rootlink}">{self.tool}</a><a href="{home}#reading">Articles</a></div>'
  popup=dialog('menu','Explore',shortcuts+'<h3>Categories on Litbuy</h3><div class="twocol">'+cats()+'</div>')
  dock=f'<nav class="dock" aria-label="Mobile"><a href="{home}">{icon("home")}Home</a><a href="{home}#{self.rootlink}">{icon("sheet" if self.sheet else "check")}{self.tool}</a><button data-open="menu">{icon("grid")}Categories</button><a href="{home}#reading">{icon("book")}Articles</a></nav>'
  foot=f'<footer><div class="wide">{logo}<p>Independent editorial resource. No affiliation with or endorsement by any shopping platform. Shopping links open Litbuy in a new tab.</p><a href="{home}#about">About</a></div></footer>{dock}{popup}'
  return top,foot
 def hero(self):
  sub='Spreadsheet <i>2027</i>' if self.sheet else 'Buying guide'
  main=external(LIT,icon('bag')+'buy spreadsheet','btn lime')+external(LIT,icon('sheet')+'View spreadsheet','btn white')
  return f"""<section class="hero {'paris' if self.photo=='paris' else ''}"><div class="wide hero-inner"><div class="copy"><span class="kicker">{icon('star')}{esc(self.d['topic'])}</span><h1><span>{esc(self.d['name'])}</span> <em>{sub}</em></h1><p>{esc(self.d[self.kind])}</p><div class="actions">{main}</div><small>Both links open Litbuy in a new tab</small></div><span class="city">{icon('pin')}{self.city}</span></div></section>"""
 def href(self,a):
  return a['slug']+('/' if self.production else '/index.html')
 def reads(self,skip=None):
  blocks=[]
  for j,a in enumerate(self.articles):
   if a==skip:continue
   link=('../' if skip else '')+self.href(a)
   intro=textlimit(a['parts'][0][1].split('. ')[0].rstrip('.')+'.',135)
   blocks.append(f"""<a class="read" href="{link}" style="--paint:{COLORS[(j+2*self.i+int(self.sheet))%10]}"><div><span>{icon('sheet' if self.sheet else 'book')}{esc(a['parts'][0][0])}</span><small>2 min read</small></div><h3>{esc(a['title'])}</h3><p>{esc(intro)}</p></a>""")
  return '<div class="reads">'+''.join(blocks)+'</div>'
 def note(self):
  src=external(self.d['source'],'Platform reference','source') if self.d['source'] else ''
  return f'<aside class="ref"><h3>{icon("pin")}{esc(self.d["name"])} notes</h3><p>{esc(self.d["note"])}</p>{src}</aside>'
 def checklist(self):
  items=''.join(f'<label class="task"><input type="checkbox"><span>{esc(a)}</span></label>' for a in self.d[self.kind+'_check'])
  return f'<section id="checklist" class="wide checklist" data-storage="{self.id}-progress"><div><div class="line"><h2>{icon("check")}{"Worksheet review" if self.sheet else esc(self.d["topic"])+" checklist"}</h2><output aria-live="polite">0 / 3</output></div>{items}</div>{self.note()}</section>'
 def workbook(self):
  d=self.d
  return f"""<section class="wide work" id="worksheet" data-filename="{self.id}"><div class="line"><h2>{icon("sheet")}{esc(d["topic"])} worksheet</h2><a class="source" href="example.csv" download>Original CSV</a></div><p>Replace the sample values with your own. Download a copy before leaving this page.</p>{table(d,True)}<div class="tools"><button id="add">{icon("plus")} Add row</button><button id="reset">Reset</button><button id="download">{icon("sheet")}Download CSV</button></div><div role="status"></div></section>"""
 def front(self):
  title=esc(self.d["topic"])+(' tutorials' if self.sheet else ' articles')
  reads=f'<section class="wide journal" id="reading"><h2>{icon("book")}{title}</h2>{self.reads()}</section>'
  if self.sheet:
   main=self.workbook()+reads+self.checklist()+categories()
   note='The 2027 edition uses illustrative examples. Edit the table directly, then download a CSV and open it in your preferred spreadsheet app for formulas. Your entries stay in this browser tab until you leave.'
  else:
   main=self.checklist()+reads+f'<section class="wide sample"><div class="line"><h2>{icon("grid")}Example comparison</h2><a class="source" download href="example.csv">Sample CSV</a></div><p>{esc(self.d["sheet"])} These figures are practice examples.</p>{table(self.d,False)}</section>'+categories()
   note='Use the checklist with your own measurements and quotes. Tick marks are stored in this browser when local storage is available. Check any service terms with the platform before ordering.'
  about=f'<section class="wide notes" id="about"><h2>About this {"worksheet" if self.sheet else "guide"}</h2><p>{note}</p><details><summary>Where do shopping links lead?</summary><p>The two shopping buttons lead to the Litbuy homepage. Each category opens its own listing on Litbuy. All editorial articles on this site are free to read.</p></details></section>'
  return self.hero()+main+about
 def article(self,a):
  body=''.join(f'<h2>{esc(h)}</h2><p>{esc(p)}</p>' for h,p in a['parts'])
  home='../'+self.home
  return f"""<div class="wide articlebox"><div><nav class="crumb" aria-label="Breadcrumb"><a href="{home}">{esc(self.brand)} home</a> / <span>Articles</span></nav><article><div class="kicker">{icon("star")}{esc(self.d['topic'])} · 2 min read</div><h1>{esc(a['title'])}</h1>{body}<div class="articlelinks"><a class="local" href="{home}#{self.rootlink}">Open {self.tool.lower()}</a><a class="source" href="{home}">Back to home</a></div></article></div><div class="sidebar">{self.note()}<h2>Related reading</h2>{self.reads(a)}</div></div>"""
 def render(self,a=None):
  route=a['slug']+'/' if a else ''
  rel='../' if a else './'
  url=self.origin+route
  title=(a['title']+' | '+self.brand) if a else self.brand+' – '+self.d['topic']+(' worksheet' if self.sheet else ' & practical tips')
  intro=self.d[self.kind]+(' Edit examples and export a CSV.' if self.sheet else ' Explore the checklist and three worked examples.')
  desc=textlimit(self.brand+' — '+(a['parts'][0][1] if a else intro))
  self.pages.append((url,title,desc))
  cover=self.origin+'assets/cover.webp'
  top,foot=self.nav(rel)
  obj={'@type':'Article' if a else 'CollectionPage','@id':url+'#page','url':url,'name':title,'description':desc,'inLanguage':'en','image':cover,'isPartOf':{'@id':self.origin+'#site'}}
  graph=[{'@type':'WebSite','@id':self.origin+'#site','name':self.brand,'url':self.origin,'inLanguage':'en'},obj]
  if a:
   obj.update(headline=a['title'],mainEntityOfPage=url)
   graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':self.brand,'item':self.origin},{'@type':'ListItem','position':2,'name':a['title'],'item':url}]})
  else:
   obj['hasPart']=[{'@type':'Article','url':self.origin+i['slug']+'/','name':i['title']} for i in self.articles]
  schema=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('</','<\\/')
  index='index,follow,max-image-preview:large' if self.production else 'noindex,follow'
  preload='' if a else '<link rel="preload" href="assets/cover.webp" as="image" fetchpriority="high">'
  page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}"><meta name="robots" content="{index}"><meta name="theme-color" content="#111125">
<link rel="canonical" href="{url}"><link rel="icon" href="{rel}assets/mark.svg"><link rel="stylesheet" href="{rel}assets/site.css"><link rel="preload" as="font" href="{rel}assets/display.woff" type="font/woff" crossorigin>{preload}
<meta property="og:type" content="{'article' if a else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{esc(self.brand)}"><meta property="og:image" content="{cover}"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{schema}</script><script defer src="{rel}assets/app.js"></script></head>
<body style="--acid:{self.accent};--info:{self.panel};--violet:{self.purple}"><a class="skip" href="#main">Skip to content</a>{top}<main id="main">{self.article(a) if a else self.front()}</main>{foot}</body></html>"""
  write(self.root/route/'index.html',page)
 def export(self,media,github):
  assets=self.root/'assets'
  assets.mkdir(parents=True,exist_ok=True)
  for f in ('icons.webp','display.woff','OFL.txt'):write(assets/f,media[f])
  write(assets/'cover.webp',media[self.photo+'.webp'])
  write(assets/'site.css',CSS)
  write(assets/'app.js',JS)
  write(assets/'mark.svg',MARK.replace('#e2ff4b',self.accent))
  write(self.root/'.nojekyll','')
  if github and self.production:write(self.root/'CNAME',self.host+'\n')
  self.render()
  for a in self.articles:self.render(a)
  with (self.root/'example.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([self.d['columns']]+self.d['rows'])
  write(self.root/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f' <url><loc>{url}</loc></url>\n' for url,_,_ in self.pages)+'</urlset>\n')
  write(self.root/'robots.txt','User-agent: *\n'+('Allow: /\nSitemap: '+self.origin+'sitemap.xml\n' if self.production else 'Disallow: /\n'))
  write(self.root/'404.html',f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page missing | {esc(self.brand)}</title><meta name="robots" content="noindex"></head><body><h1>Page not found</h1><a href="/">Back to {esc(self.brand)}</a></body></html>')
  if self.production:
   key=hashlib.sha256(('indexnow-'+self.host).encode()).hexdigest()[:32]
   write(self.root/(key+'.txt'),key)

def pack(directory,file):
 with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
  for f in sorted(directory.rglob('*')):
   if f.is_file():z.write(f,f.relative_to(directory).as_posix())

class Check(HTMLParser):
 def __init__(self):
  super().__init__();self.links=[];self.ids=set();self.files=[];self.can=[];self.h=0
 def handle_starttag(self,tag,pairs):
  d=dict(pairs)
  if 'id' in d:
   assert d['id'] not in self.ids
   self.ids.add(d['id'])
  if tag=='h1':self.h+=1
  if tag=='a':self.links.append(d)
  if tag=='link' and d.get('rel')=='canonical':self.can.append(d['href'])
  elif tag=='link':self.files.append(d['href'])
  if 'src' in d:self.files.append(d['src'])

def verify(s):
 root=s.root.resolve()
 expected={root/'index.html',*(root/a['slug']/'index.html' for a in s.articles)}
 tests={}
 for f in expected:
  h=Check();h.feed(f.read_text(encoding='utf-8'));tests[f]=h
  assert h.h==1 and h.can==[s.origin+('' if f.parent==root else f.parent.name+'/')]
  for fi in h.files:
   p=(f.parent/fi).resolve();assert root in p.parents and p.is_file(),p
  if f.parent==root:
   assert [v['href'] for v in h.links if v.get('class')=='cat']==LINKS
   assert len([v for v in h.links if v.get('href')==LIT])==2
 for f,h in tests.items():
  targets=set()
  for link in h.links:
   a=urlsplit(link['href'])
   if a.scheme:
    assert a.scheme=='https' and link.get('target')=='_blank' and link.get('rel')=='noopener nofollow',link
   else:
    p=(f.parent/a.path).resolve() if a.path else f
    if p.is_dir():p=p/'index.html'
    assert root in p.parents and p.exists(),(link,p)
    if a.fragment:assert a.fragment in tests[p].ids,(a,p)
    targets.add(p)
  assert expected-{f}<=targets,(s.id,f)
 assert [u.text for u in ET.parse(root/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]==[e[0] for e in s.pages]
 return len(tests)

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--suffix',default='localhost',help='Base domain for independent hostnames. Defaults to local preview.')
 parser.add_argument('--hosts',type=Path,help='JSON dictionary overriding individual hostnames')
 parser.add_argument('--only',help='Build only one slug')
 parser.add_argument('--github',action='store_true',help='Write CNAME for an already authorized custom domain')
 parser.add_argument('--out',type=Path,default=Path('output'))
 args=parser.parse_args()
 root=args.out.resolve()
 if root.exists() and any(root.iterdir()):parser.error('Choose an empty output folder.')
 subs=json.loads(args.hosts.read_text()) if args.hosts else {}
 suffix=args.suffix.strip().lower()
 hosts={};sites=[];lengths=[];titles=set();texts=set()
 media={}
 for fn in ('graphics.json','covers.json'):
  for name,items in json.loads((HERE/fn).read_text()).items():media[name]=base64.b64decode(''.join(items),validate=True)
 assert len({d['name'].lower() for d in DATA})==len(DATA)
 for i,d in enumerate(DATA):
  assert len(d['articles'])==6
  for sheet in (False,True):
   key=slug(d['name'],sheet)
   if args.only and args.only!=key:continue
   host=validate_host(subs.get(key,key+'.'+suffix))
   assert host not in hosts.values() and key not in hosts and all(part not in key for part in ('..','/'))
   hosts[key]=host
   s=Site(d,i,sheet,host,root/'sites')
   assert len(d[s.kind+'_check'])==len(s.articles)==3
   for a in s.articles:
    t=''.join(x[1] for x in a['parts'])
    assert 1320<=len(t)<=1650 and t not in texts,(key,a['title'],len(t))
    assert re.fullmatch('[a-z0-9-]+',a['slug'])
    lengths.append(len(t));texts.add(t)
   sites.append(s)
 if not sites:parser.error('No matching slug.')
 if subs.keys()-{slug(d['name'],s) for d in DATA for s in (False,True)}:parser.error('Unknown slug in host map.')
 (root/'archives').mkdir(parents=True)
 for s in sites:
  s.export(media,args.github)
  verify(s)
  for url,t,desc in s.pages:
   assert t not in titles
   titles.add(t)
  pack(s.root,root/'archives'/(s.id+'.zip'))
 write(root/'hosts.json',json.dumps(hosts,indent=2))
 write(root/'inventory.json',json.dumps([dict(site=s.id,hostname=s.host,keyword=s.brand,mode='production' if s.production else 'preview',topic=s.d['topic'],city=s.city,pages=[dict(url=p,title=t,description=d) for p,t,d in s.pages]) for s in sites],indent=2,ensure_ascii=False))
 rows=[]
 for s in sites:
  rows.append(f'<tr data-q="{esc((s.brand+" "+s.id).lower())}"><td>{esc(s.brand)}</td><td>{esc(s.d["topic"])}</td><td><code>{s.id}</code></td><td><a href="sites/{s.id}/index.html">预览</a></td><td><a href="archives/{s.id}.zip" download>ZIP</a></td></tr>')
 ispreview=all(not s.production for s in sites)
 title='独立站预览' if ispreview else '独立站构建清单'
 note='本地预览包。解压总包后点击预览可打开各站。尚未绑定域名，搜索引擎索引已关闭。' if ispreview else '站点包已按指定主机名生成。预览需使用静态服务器，实际发布状态请以托管后台为准。'
 write(root/'index.html',f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>
 *{{box-sizing:border-box}}body{{margin:0;background:#fcfbf6;font:16px/1.55 Arial,'Microsoft YaHei',sans-serif;color:#14132a}}header{{background:#181634;color:#fff;padding:28px 5%}}h1{{margin:0;font-size:clamp(24px,4vw,36px)}}b{{color:#dcff58}}main{{padding:22px 5%}}input{{font:inherit;padding:10px 16px;width:min(380px,100%);border:2px solid #21163a;border-radius:10px}}section{{overflow:auto;margin-top:16px;max-height:72vh;border:1px solid #c8c5d9;border-radius:12px}}table{{width:100%;border-spacing:0;text-align:left;background:#fff}}th,td{{white-space:nowrap;padding:12px 16px;border-bottom:1px solid #ddd9e6}}th{{background:#373165;color:white;position:sticky;top:0}}tr:nth-child(even){{background:#f3f0ff}}a{{color:#4e2aaa;font-weight:700}}td:first-child{{font-weight:bold}}code{{font-size:15px}}p{{max-width:880px;margin-bottom:0}}</style></head>
 <body><header><h1>{title}　<b>{len(sites)} 站</b></h1><p>{len(lengths)} 篇英文文章　·　{len(titles)} 个内容页面</p><p>{note}</p></header><main><input placeholder="按平台或站点名筛选" type="search" aria-label="查找站点"><section><table><thead><tr><th>网站</th><th>内容主题</th><th>二级域名前缀</th><th>首页</th><th>独立文件包</th></tr></thead><tbody>{''.join(rows)}</tbody></table></section></main><script>document.querySelector('input').oninput=e=>document.querySelectorAll('tbody tr').forEach(r=>r.hidden=!r.dataset.q.includes(e.target.value.trim().toLowerCase()))</script></body></html>""")
 stats=f'Validated {len(sites)} standalone sites, {len(titles)} indexable-content paths and {len(lengths)} unique articles. Article bodies range from {min(lengths)} to {max(lengths)} characters.'
 print(stats)
 if ispreview:print('Local preview only. No hosts have been provisioned. Indexing is disabled.')
if __name__=='__main__':main()
