import re
# FLAK, Fassung 3: Spiellogik aus NEON BASTION, eigener WW2-Look, WebGL-Renderer, Rangabzeichen.
import json,re
s=open('/home/claude/neonbastion/index.html').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
r=open('/home/claude/tools/render4.js').read().replace('/*@ATLAS@*/',open('/home/claude/flak/atlas.json').read()).replace('/*@LIGHTS@*/',open('/home/claude/flak/ground.json').read())
i=s.index('/* ---------- Hintergrund ---------- */');j=s.index('/* ---------- UI ---------- */')
s=s[:i]+r+s[j:]
rep(", cv=$('c'), ctx=cv.getContext('2d');",", cv=$('c');")
rep('<canvas id="c" style="position:fixed;inset:0;width:100%;height:100%;touch-action:none"></canvas>','<canvas id="c" style="position:fixed;inset:0;width:100%;height:100%;touch-action:none"></canvas>\n<canvas id="tx" style="position:fixed;inset:0;width:100%;height:100%;pointer-events:none"></canvas>')
rep("cv.width=W*DPR;cv.height=H*DPR;SC=clamp(Math.min(W,H)/620,.5,1.5)}","cv.width=tcv.width=Math.round(W*DPR);cv.height=tcv.height=Math.round(H*DPR);SC=clamp(Math.min(W,H)/620,.5,1.5);glResize()}")
# Effekte an die Spiellogik hängen: Explosion, Trümmer aus Flugzeugteilen, Mündungsfeuer
i=s.index("function shards(e){");j=s.index("\n",i);s=s[:i]+"function shards(e){wreck(e)} // Abschuss: Flugzeug trudelt ab und schlägt ein (siehe Renderer)"+s[j:]
rep("function explode(x,y,r,d,c,cue='blast'){","function explode(x,y,r,d,c,cue='blast'){\n if(cue==='blast'&&booms.length<26)boom(x,y,r*1.3);")
rep(" const n=1+u('multi')+(EV.multi?3:0),sp=EV.multi?.15:.13;S.salvo++;"," const n=1+u('multi')+(EV.multi?3:0),sp=EV.multi?.15:.13;S.salvo++;core.mz=.07;")
for k in ['audio','best','lang','meta']: s=s.replace("'nb-%s'"%k,"'flak-%s'"%k)
rep("<title>NEON BASTION</title>","<title>FLAK</title>")
m=re.search(r'<meta name="claude:search" content="[^"]*">',s)
s=s.replace(m.group(0),'<meta name="claude:search" content="FLAK ist ein endloses Wave-Defense-Spiel im Stil alter Weltkriegs-Strategiespiele: Ein Flakgeschütz auf einer Betonstellung wehrt Wellen von Flugzeugen, Hubschraubern und Luftschiffen ab, gesehen wie auf einer Luftaufnahme mit Feldwegen, Wald und Lager. Nach jeder Welle wählt man eine von drei Karten, baut bis zu sechs Skills aus, steigt im Rang auf und schaltet Erfolge frei. Erdige Farben, Rauch, mehrstufige Explosionen, Trümmer aus Flugzeugteilen, gerendert mit WebGL. Idle-Spiel, Roguelite, Tower Defense, Deutsch und Englisch.">')
rep("<h1>NEON<br>BASTION</h1>",'<h1>FLAK</h1>\n  <div id="rank"></div>')
T=[("Dein Kern kämpft von allein.<br>","Dein Geschütz wehrt die Flieger von allein ab.<br>","Your core fights on its own.<br>","Your gun fends off the aircraft on its own.<br>"),
("KERN ZERSTÖRT","STELLUNG GEFALLEN","CORE DESTROYED","POSITION LOST"),
("Orbitalklingen","Begleitjäger","Orbital Blades","Wingmen"),
("+1 Klinge, Klingen schwingen weit nach außen","+1 Begleitjäger, sie kreisen weit nach außen","+1 blade, blades swing far outward","+1 wingman, they circle far outward"),
("{0} Klingen schwingen bis Radius {1} nach außen","{0} Begleitjäger kreisen bis Radius {1}","{0} blades swing outward up to radius {1}","{0} wingmen circle up to radius {1}"),
("Zweiter Klingenring, doppelter Schaden","Zweite Staffel, doppelter Schaden","Second blade ring, double damage","Second squadron, double damage"),
("Sägering","Geschwader","Saw Ring","Squadron"),
("Klingenwurf","Bordkanonen","Blade Throw","Wing Guns"),
("Klingen verschießen bei Treffern ein Projektil","Begleitjäger feuern bei Treffern ein Projektil","Blades fire a projectile on hit","Wingmen fire a projectile on hit"),
("Regelmäßige Schockwelle um den Kern","Regelmäßige Druckwelle um die Stellung","Periodic shockwave around the core","Periodic shockwave around the position")]
for de,de2,en,en2 in T:
    assert s.count(de)>=2,(s.count(de),de); s=s.replace(de,de2)
    assert s.count(en)>=1,en; s=s.replace(en,en2)
rep('  <div class="small" id="best"></div>','  <div class="small" id="best"></div>\n  <div class="small" id="nogl" style="display:none;color:#c9705f" data-t>Dieses Gerät unterstützt kein WebGL2.</div>')
RANKS=[("Rekrut","Recruit"),("Gefreiter","Private"),("Obergefreiter","Corporal"),("Unteroffizier","Sergeant"),("Feldwebel","Staff Sergeant"),("Oberfeldwebel","Master Sergeant"),("Leutnant","Lieutenant"),("Oberleutnant","First Lieutenant"),("Hauptmann","Captain"),("Major","Major"),("Oberst","Colonel"),("General","General")]
rep("const EN={","const EN={'Dieses Gerät unterstützt kein WebGL2.':'This device does not support WebGL2.','RANG':'RANK',"+''.join("'%s':'%s',"%(a,b) for a,b in RANKS))
# ---- gedeckte Farben: Feldgrau, Oliv, Sand, Rost
i=s.index("const ET={");j=s.index("};",i);blk=s[i:j]
for k,c in {'drone':'#a7ad98','runner':'#cdbd8e','weaver':'#8d9a68','tank':'#ab9d88','splitter':'#99a3ad','shooter':'#b3b480','mini':'#99a3ad','boss':'#b0705f'}.items():
    blk,n=re.subn(r"(\b%s:\{[^}]*c:')#[0-9a-f]{6}'"%k,r"\g<1>%s'"%c,blk);assert n==1,k
s=s[:i]+blk+s[j:]
m=re.search(r"const RAR=\[.*?\];",s);rar=m.group(0)
for a,b in [('#2be4ff','#b9b4a0'),('#ff2bd6','#9db7c4'),('#ff7a1a','#d9a441'),('#fff23d','#c9553f')]:
    assert a in rar,a;rar=rar.replace(a,b)
s=s.replace(m.group(0),rar)
rep("const ITEMS={heal:{ic:'HP+',c:'#3dff9a'},bomb:{ic:'BMB',c:'#ff7a1a'},boost:{ic:'DMG',c:'#fff23d'},ice:{ic:'ICE',c:'#8fe9ff'}}","const ITEMS={heal:{ic:'HP+',c:'#9fb36e'},bomb:{ic:'BMB',c:'#d08a3a'},boost:{ic:'DMG',c:'#e0b24a'},ice:{ic:'ICE',c:'#a9c3cf'}}")
rep("style=\"--c:'+(e?'#fff23d':RAR[c.r].c)+'\"","style=\"--c:'+(e?'#d9a441':RAR[c.r].c)+'\"")
# ---- Rangabzeichen: eigener Rang nach Rekord, Abzeichen je Skill-Stufe, Abzeichen in der Erfolgsliste
rep("function menuText(){\n achBackfill();achBtn();","""// Rangabzeichen aus ranks.png: 12 Stufen in 4 Farben (Bronze, Silber, Gold, Schwarz)
const rk=(i,row)=>'<i class="rk" style="background-position:-'+Math.max(0,Math.min(11,i))*28+'px -'+row*28+'px"></i>';
const lvRank=l=>rk(l-1,l>=9?2:l>=5?1:0);
const RANKN=%s,RANKW=[0,3,6,10,14,18,22,27,32,38,45,55];
function menuText(){
 achBackfill();achBtn();
 let ri=0;for(let i=0;i<RANKW.length;i++)if(M.best>=RANKW[i])ri=i;
 $('rank').innerHTML=rk(ri,2)+'<span>'+tr('RANG')+': '+tr(RANKN[ri]).toUpperCase()+'</span>';"""%json.dumps([a for a,b in RANKS],ensure_ascii=False))
rep("+'</b><em>'+tr('STUFE')+' '+ups[k]+'</em></button>'}","+'</b><em>'+tr('STUFE')+' '+ups[k]+'</em>'+lvRank(ups[k])+'</button>'}")
rep("'\"><i>'+(has(a.id)?'◆':'◇')+'</i><div>","'\">'+rk(g==='w'?ACH.filter(x=>x.g==='w').indexOf(a)+2:g==='d'?ACHD.indexOf(a)+5:9,has(a.id)?2:3)+'<div>")

# ---- Ton: Marschmusik (eigenes Thema: Marschtrommel, Pauken, tiefe Streicher, Hörner) statt Synthwave; Schuss klingt nach Geschütz
i=s.index(" // Fis-Moll, offene Voicings.");j=s.index(" function schedule(){")
s=s[:i]+open('/home/claude/tools/music.js').read()+s[j:]
rep("/* ---------- Audio · Night Drive ---------- */","/* ---------- Audio · Marsch ---------- */")
rep("const tick=60/106/4,","const tick=60/118/4,")
m=re.search(r" sample\('coil',\.24,.*?\n \}\);\n",s,re.S);assert m
s=s.replace(m.group(0)," // Geschützknall: tiefer Schlag, kurzer Knall, etwas Nachhall\n sample('coil',.3,(t,l,m,h,a)=>1.3*ring(t,72,.07,160,.012)+.5*ring(t,150,.03,300,.006)\n  +(.9*m+.8*h+.4*a)*exp(-38*t)+(.5*l+.3*m)*exp(-9*t));\n")
m=re.search(r" sample\('glass',\.47,.*?\n  \+\.22\*ring\(t-\.052,3213,\.062\)\+\.18\*ring\(t-\.081,2441,\.047\)\);\n",s,re.S);assert m
s=s.replace(m.group(0)," // Blech statt Glas: scheppernde Trümmer\n sample('glass',.47,t=>.5*ring(t,612,.05)+.35*ring(t,933,.035)+.3*ring(t-.02,1417,.06)\n  +.2*ring(t-.05,788,.05)+.16*ring(t-.08,1090,.04));\n")

# ---- Aufgenommene Marsch-Ebenen (Stems des Nutzers: "March of the Legions"); der erzeugte Marsch bleibt als Rückfall
rep(" function schedule(){",""" // Aufgenommene Ebenen: Rhythmus, Streicher, Blech. Sie laufen synchron in Schleife,
 // das Spiel mischt nur die Pegel. Fehlen die Dateien, spielt der erzeugte Marsch.
 const LOOP=86.5,stemNames=['rhythm','strings','brass'],stem={};
 const stemData=Promise.all(stemNames.map(n=>fetch('march_'+n+'.mp3').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}))).catch(()=>null);
 let stemsOn=false,stemKey='';
 function loadStems(){
  stemData.then(async bufs=>{
   if(!bufs)return;
   // Mit 32 kHz dekodieren spart ein Drittel Speicher.
   let d=ac;
   try{d=new (window.OfflineAudioContext||window.webkitOfflineAudioContext)(2,1,32000)}catch(e){}
   const dec=b=>new Promise((ok,no)=>{const p=d.decodeAudioData(b,ok,no);if(p&&p.catch)p.catch(no)});
   const out=[];for(const b of bufs)out.push(await dec(b));
   const t=ac.currentTime+.12;
   stemNames.forEach((n,i)=>{
    const src=ac.createBufferSource(),g=gain(score,0);
    src.buffer=out[i];src.loop=true;src.loopStart=.25;src.loopEnd=.25+LOOP;src.connect(g);src.start(t);
    stem[n]=g;
   });
   stemsOn=true;
  }).catch(()=>{});
 }
 // Zwischen den Wellen nur Streicher; im Kampf die Trommeln dazu; das Blech
 // wächst mit dem Druck und steht beim Boss ganz vorn.
 function stemMix(now,fight,boss,drive,pressure){
  if(!stemsOn)return;
  const r=!fight?0:boss?1.2:1, s=fight?.9:.8;
  const h=!fight?0:boss?1.35:drive?.85:pressure?.6:.3;
  const key=r+'|'+s+'|'+h;
  if(key===stemKey)return;
  stemKey=key;
  stem.rhythm.gain.setTargetAtTime(r,now,fight?.25:.5);
  stem.strings.gain.setTargetAtTime(s,now,.4);
  stem.brass.gain.setTargetAtTime(h,now,boss?.15:.6);
 }
 function schedule(){""")
rep("const playMusic=!prefs.muted&&prefs.music>0;","const playMusic=false; // nur die aufgenommene Musik, kein erzeugter Soundtrack\n  stemMix(now,fight,boss,drive,fight&&(en.length>=7||core.hp<P.maxhp*.32));")
rep("createGraph();mix();wake();","createGraph();mix();wake();loadStems();")
rep("return {start,snd,pulse,sync,refresh,toggle};","return {start,snd,pulse,sync,refresh,toggle,levels:()=>stemsOn&&stemNames.map(n=>+stem[n].gain.value.toFixed(2))};")
rep("Kenney","Musik: \"March of the Legions\" (Stems vom Nutzer) · Kenney",1) if False else None
rep('family=Orbitron:wght@500;700;900&display=swap','family=Saira+Semi+Condensed:wght@500;700&family=Black+Ops+One&display=swap')
s=s.replace("Orbitron,system-ui,sans-serif","'Saira Semi Condensed',system-ui,sans-serif")
rep(":'#ff9af0'}",":'#ffe2a0'}")
rep("<script>\n'use strict';","""<style>
/* Eigener Look für FLAK: Feldgrau, Oliv, Sand – kein Leuchten in der Oberfläche */
:root{--cy:#cfc8a8;--mg:#b9523f;--ye:#d9a441;--or:#8a6a2c;--vi:#a39f86;--gr:#8fa066}
*{text-shadow:none!important;box-shadow:none!important}
html,body{background:#3a3b2a;color:#ece6d0}
#fx{background:none}
.ov{background:rgba(26,25,18,.9)}
h1,h2,.neon,.btn,#wv,#ot{font-family:'Black Ops One','Saira Semi Condensed',sans-serif;font-weight:400!important}
.neon{color:#ece6d0;text-shadow:0 3px 0 rgba(10,10,6,.6)!important}
.btn,.btn.mg{background:#2c2b20;border-radius:3px;color:var(--ye);border-color:var(--ye)}
.btn.mg{color:var(--cy);border-color:var(--cy)}
#hud,#left,#right{text-shadow:0 1px 2px rgba(10,10,6,.95)!important}
#hud b,#left,#right{color:#ece6d0}
#hpw{background:rgba(16,15,10,.6);border-color:#cfc8a8}#hpb{background:linear-gradient(90deg,#8a6a2c,#8fa066)}
#hud button,.slot,#od{background:rgba(28,27,20,.78)}
.card,.meta,.pinfo,.sk,#toast{background:rgba(30,29,21,.96)}
#menu h1{background:none;-webkit-background-clip:border-box;background-clip:border-box;color:#ece6d0;filter:none;letter-spacing:.1em;font-size:clamp(64px,22vw,140px);text-shadow:0 6px 0 rgba(10,10,6,.6)!important}
#low{box-shadow:inset 0 0 70px 14px rgba(190,50,40,.5)!important}
.rk{display:inline-block;width:28px;height:28px;flex:0 0 28px;background:url(ranks.png) 0 0/336px 112px no-repeat;vertical-align:middle}
#rank{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:700;letter-spacing:.22em;color:var(--ye)}
.sk .rk{margin-top:2px}.ar .rk{margin-top:2px}
</style>
<script>
'use strict';""")
s=s.replace("</body>","<!-- Grafiken: Kenney (kenney.nl), CC0 – Vektor-Einheiten, Rauch-Partikel, Rangabzeichen -->\n</body>")
CSS4='\n/* Nacht-Oberfläche: Stahlplatten mit Kante und Nieten, Bernstein als Signalfarbe */\n:root{--cy:#c9d2cf;--ye:#e2a23a;--or:#9a6a1e;--vi:#9aa39c;--gr:#9fb06a;--mg:#c2573f}\nhtml,body{background:#090c0e;color:#e6e8e2}\n.ov{background:radial-gradient(ellipse at 50% 40%,rgba(22,28,32,.9),rgba(6,8,10,.96))}\n#hud{gap:6px;padding:8px 8px}#hpw{min-width:84px}#hud button{width:32px!important;height:32px!important;min-width:32px!important}\n#wv,#sc,#left,#right,#hud button,.slot,#od,.corner,.tools button,.btn,.mbtn{background:linear-gradient(180deg,#3d423d,#262a27 55%,#1b1e1c)!important;border:1px solid #0b0d0c!important;border-radius:4px;\n box-shadow:inset 0 1px 0 rgba(255,255,255,.16),inset 0 -1px 0 rgba(0,0,0,.6),inset 0 0 0 1px rgba(120,126,112,.35),0 2px 5px rgba(0,0,0,.6)!important}\n#wv{padding:5px 10px;letter-spacing:.06em;font-size:14px;color:#e9e6d6}\n#hpw{height:20px;border:1px solid #0b0d0c;border-radius:4px;background:#14171a;box-shadow:inset 0 2px 4px rgba(0,0,0,.8),0 0 0 1px rgba(120,126,112,.35)!important;overflow:hidden}\n#hpb{background:linear-gradient(180deg,rgba(255,255,255,.28),rgba(255,255,255,0) 45%,rgba(0,0,0,.25)),linear-gradient(90deg,#d9982f,#b9a53a 55%,#7f9a4a)}\n#hpw::before{content:"";position:absolute;left:0;top:0;bottom:0;width:14px;z-index:1;background:repeating-linear-gradient(-55deg,#e2a23a 0 4px,#1b1e1c 4px 8px)}\n#hpt{line-height:19px;font-size:11px;font-weight:700;z-index:2;letter-spacing:.06em}\n#sc{padding:5px 9px;min-width:0;color:var(--ye);font-weight:700}\n#sc::before{content:"\\2605\\00a0";opacity:.8}\n#left,#right{top:48px;padding:4px 8px;opacity:1;font-size:10px;font-weight:700;color:#d9dcd3}\n#left:empty,#right:empty{display:none}\n#left::before{content:"\\2708\\00a0";color:var(--ye)}\n#hud button,.corner,.tools button{width:36px;height:36px;min-width:36px;color:#d9dcd3!important;display:grid;place-items:center;padding:0}\n.tools button.lang{width:auto;padding:0 12px}\n.slot{width:50px;height:50px;opacity:.75}\n.slot.full{opacity:1;box-shadow:inset 0 0 0 2px var(--c),inset 0 0 12px rgba(0,0,0,.6),0 0 10px -2px var(--c)!important}\n#od{opacity:.7;height:50px;width:138px;font-size:13px;letter-spacing:.14em;font-family:\'Black Ops One\',\'Saira Semi Condensed\',sans-serif;font-weight:400;\n background:radial-gradient(circle at 7px 7px,#9a9e8c 0 1.4px,transparent 2px),radial-gradient(circle at calc(100% - 7px) 7px,#9a9e8c 0 1.4px,transparent 2px),radial-gradient(circle at 7px calc(100% - 7px),#9a9e8c 0 1.4px,transparent 2px),radial-gradient(circle at calc(100% - 7px) calc(100% - 7px),#9a9e8c 0 1.4px,transparent 2px),linear-gradient(180deg,#3d423d,#262a27 55%,#1b1e1c)!important}\n#od span::after{content:"\\00a0\\00bb"}\n#od.rdy{opacity:1;box-shadow:inset 0 0 0 2px var(--ye),0 0 16px -2px var(--ye)!important}\n#odf{background:linear-gradient(90deg,rgba(154,106,30,.75),rgba(226,162,58,.85))}\n.btn,.btn.mg{color:var(--ye)!important;padding:13px 26px}\n.card,.meta,.pinfo,.sk,#toast{background:linear-gradient(180deg,#2c312f,#191c1b)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.12),inset 0 0 0 1px rgba(120,126,112,.25),0 6px 18px rgba(0,0,0,.6)!important;border-radius:5px}\n.card{border-width:1px;background:radial-gradient(circle at 9px 9px,#9a9e8c 0 1.5px,transparent 2.2px),radial-gradient(circle at calc(100% - 9px) 9px,#9a9e8c 0 1.5px,transparent 2.2px),radial-gradient(circle at 9px calc(100% - 9px),#9a9e8c 0 1.5px,transparent 2.2px),radial-gradient(circle at calc(100% - 9px) calc(100% - 9px),#9a9e8c 0 1.5px,transparent 2.2px),linear-gradient(180deg,#2c312f,#191c1b)!important}\n.sk.on{background:var(--c)!important}\n.mix{border-color:rgba(120,126,112,.4)}\n[data-mute] svg{width:18px;height:18px;display:block}\n[data-mute][aria-pressed=true]{opacity:1;color:#6f756f!important}\n.corner.c2{right:98px}\n'

# ---- Nacht-GUI
rep("</style>\n<script>\n'use strict';",CSS4+"</style>\n<script>\n'use strict';") if False else None
i=s.index("/* Eigener Look für FLAK");j=s.index("</style>",i);s=s[:j]+CSS4+s[j:]
# ---- Musik und Effekte getrennt schalten
def two(m):
    a=m.group(1);b=a.replace('id="bs"','id="bs2"');a=a.replace('class="corner"','class="corner c2"')
    return '<button%s data-mute="music"></button><button%s data-mute="effects"></button>'%(a,b)
s,n=re.subn(r'<button([^>]*) data-mute aria-label="Ton an/aus">♪</button>',two,s);assert n==5,n
rep("const prefs={music:75,effects:75,muted:false};","const prefs={music:75,effects:75,offM:false,offE:false};")
rep("prefs.muted=v.muted===true;","prefs.offM=v.offM===true||v.muted===true;prefs.offE=v.offE===true||v.muted===true;")
rep("master.gain.setTargetAtTime(prefs.muted||paused||document.hidden?0:.427,t,.018);","master.gain.setTargetAtTime(paused||document.hidden?0:.427,t,.018);")
rep("music.gain.setTargetAtTime((prefs.music/75)**1.6,t,.03);","music.gain.setTargetAtTime(prefs.offM?0:(prefs.music/75)**1.6,t,.03);")
rep("effects.gain.setTargetAtTime((prefs.effects/75)**1.6,t,.03);","effects.gain.setTargetAtTime(prefs.offE?0:(prefs.effects/75)**1.6,t,.03);")
rep("if(!ac||prefs.muted||!prefs.effects||paused||document.hidden)return;","if(!ac||prefs.offE||!prefs.effects||paused||document.hidden)return;")
i=s.index("  for(const b of document.querySelectorAll('[data-mute]')){\n   b.textContent=");j=s.index("  for(const k of ['music','effects']){\n   const slider")
s=s[:i]+"""  for(const b of document.querySelectorAll('[data-mute]')){
   const fx=b.dataset.mute==='effects',off=fx?prefs.offE:prefs.offM,name=tr(fx?'EFFEKTE':'MUSIK');
   b.innerHTML='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
    +(fx?'<path d="M3 8h3l4-3.5v11L6 12H3z" fill="currentColor"/><path d="M13 7.5a4 4 0 0 1 0 5M15.3 5.3a7 7 0 0 1 0 9.4"/>':'<path d="M7.5 15V5l8-1.8v9.6"/><ellipse cx="5.6" cy="15" rx="2.2" ry="1.7" fill="currentColor"/><ellipse cx="13.6" cy="12.8" rx="2.2" ry="1.7" fill="currentColor"/>')
    +(off?'<path d="M3 17L17 3" stroke-width="2.2"/>':'')+'</svg>';
   b.setAttribute('aria-pressed',String(off));b.setAttribute('aria-label',name);b.title=name;
  }
"""+s[j:]
i=s.index(" function toggle(){");j=s.index(" for(const b of document.querySelectorAll('[data-mute]'))b.onclick=toggle;")
s=s[:i]+""" function toggle(kind){
  const keys=kind==='effects'?['offE']:kind==='music'?['offM']:['offM','offE'],to=!prefs[keys[0]];
  for(const k of keys)prefs[k]=to;
  if(!to&&!paused)start();
  save();
 }
"""+s[j:]
rep(" for(const b of document.querySelectorAll('[data-mute]'))b.onclick=toggle;"," for(const b of document.querySelectorAll('[data-mute]'))b.onclick=()=>toggle(b.dataset.mute);")

# ---- Vier Bosse statt einem: Luftschiff rammt, Bomber kreist und wirft, Kampfhubschrauber feuert Salven, Trägerluftschiff setzt Jäger aus
rep(" boss:{s:10,r:46,hp:380,v:22,d:18,c:'#b0705f',pt:500,boss:1}",""" boss:{s:10,r:46,hp:380,v:22,d:18,c:'#b0705f',pt:500,boss:1,n:'Luftschiff'},
 bossB:{s:6,r:40,hp:300,v:62,d:16,c:'#8f9a7c',pt:500,boss:1,n:'Schwerer Bomber',orbit:215,fire:1.5,salvo:1,bv:120,tan:1},
 bossH:{s:8,r:34,hp:270,v:48,d:14,c:'#a39c7a',pt:500,boss:1,n:'Kampfhubschrauber',orbit:175,fire:2.8,salvo:3,bv:165,rotor:1},
 bossC:{s:10,r:46,hp:340,v:16,d:18,c:'#8a94a6',pt:500,boss:1,n:'Trägerluftschiff',carrier:2.3}""")
rep("for(let i=0;i<nb;i++)q.push({k:'boss',t:2+i*4,a:base+i*TAU/nb})","for(let i=0;i<nb;i++)q.push({k:BOSSES[((w/5|0)-1+i)%4],t:2+i*4,a:base+i*TAU/nb})")
rep("/* ---------- Gegner ---------- */","/* ---------- Gegner ---------- */\nconst BOSSES=['boss','bossB','bossH','bossC']; // wechseln sich von Bosswelle zu Bosswelle ab")
rep("return {boss,mod};","return {boss,mod,bn:boss?ET[BOSSES[((w/5|0)-1)%4]].n:''};")
rep("info.mod?tr(info.mod.n):'');snd(info.boss?'boss':'wave');","info.boss?tr(info.bn):info.mod?tr(info.mod.n):'');snd(info.boss?'boss':'wave');")
rep("  if(T.shoot&&dist<250){ // umkreisen und feuern","""  if(T.carrier){e.sc-=dt*tm;if(e.sc<=0&&e.frz<=0&&en.length<46){e.sc=T.carrier;snd('enemy',e.x);spawn('mini',0,e.x+(R()-.5)*50,e.y+(R()-.5)*50)}}
  if(T.orbit&&dist<T.orbit){ // Boss kreist, kommt langsam näher und feuert
   e.x+=(-ny+nx*.07)*v*dt;e.y+=(nx+ny*.07)*v*dt;e.sc-=dt*tm;
   if(e.sc<=0&&e.frz<=0){e.sc=T.fire;snd('enemy',e.x);const b0=Math.atan2(ny,nx);for(let i=0;i<T.salvo;i++){const ba=b0+(i-(T.salvo-1)/2)*.17;eb.push({x:e.x,y:e.y,vx:Math.cos(ba)*T.bv,vy:Math.sin(ba)*T.bv,d:T.d*(T.salvo>1?.55:1)})}}
  }else if(T.shoot&&dist<250){ // umkreisen und feuern""")
rep("burst(t.x,t.y,'#fff23d',5,160);if(SY.plasma)","burst(t.x,t.y,'#8fe9ff',5,160);if(SY.plasma)")
rep("const EN={","const EN={'Luftschiff':'Airship','Schwerer Bomber':'Heavy bomber','Kampfhubschrauber':'Gunship','Trägerluftschiff':'Carrier airship',")
CSS5='\n/* Karten als Ausrüstungskarten: Symbolplatte, Farbband der Seltenheit, Sterne, hervorgehobene Werte, Aufdecken */\n.card{position:relative;overflow:hidden;animation:flip .5s cubic-bezier(.2,.8,.3,1) both}\n@keyframes flip{from{transform:perspective(700px) rotateY(86deg) scale(.92);opacity:0}55%{opacity:1}to{transform:none;opacity:1}}\n.card:nth-child(2){animation-delay:.12s}.card:nth-child(3){animation-delay:.24s}\n.card::before{content:"";position:absolute;left:0;right:0;top:0;height:5px;background:linear-gradient(90deg,transparent,var(--c) 18%,var(--c) 82%,transparent)}\n.card .ic{transform:none;width:66px;height:66px;margin:12px 0 8px;border:1px solid var(--c);border-radius:6px;color:var(--c);background:radial-gradient(circle at 50% 40%,rgba(255,255,255,.1),rgba(0,0,0,.4));box-shadow:inset 0 0 0 1px rgba(0,0,0,.6),0 0 14px -6px var(--c)!important}\n.card .ic svg{width:42px;height:42px}\n.card .rar{font-weight:700}\n.card .nm{font-size:16px}\n.card .ds b{color:var(--ye);font-weight:700}\n.card .lv{opacity:1;display:flex;align-items:center;gap:8px;justify-content:center;color:#b9beb4}\n.card .lv .st{color:var(--ye);letter-spacing:.14em;font-size:13px}\n.card .lv .nw{color:#14161a;background:var(--ye);padding:1px 6px;border-radius:2px;font-weight:700;letter-spacing:.14em}\n.card .ex{opacity:.8}\n.card .ex.hot{background:rgba(226,162,58,.13);border:1px solid rgba(226,162,58,.5);border-radius:3px;padding:3px 7px}\n@media (max-width:560px){.card .ic{width:54px;height:54px;margin:8px 4px}.card .ic svg{width:34px;height:34px}.card .lv{justify-content:flex-start}}\n.sk i svg{width:22px;height:22px;display:block;margin:auto}\n.slot svg{width:28px;height:28px;color:var(--c);display:block;margin:auto}\n/* Anzeigen: Ton nur noch im Pausenmenü, Lebensbalken größer, Turbo mit Prozent */\n#hud [data-mute]{display:none!important}\n#hpw{height:24px}#hpt{line-height:23px;font-size:12px}\n#od span::after{content:none}\n#od span,#od em{position:relative;text-shadow:0 1px 2px rgba(0,0,0,.9)!important}#od{color:#efeadb!important}#od #odp{color:#fff!important}\n#od em{font-style:normal;margin-left:7px;font-family:\'Saira Semi Condensed\',sans-serif;font-weight:700;letter-spacing:.04em;color:var(--ye)}\n'

# ---- Karten, Symbole, Anzeigen (Auswertung Punkt 2 und 5)
i=s.index("/* Nacht-Oberfläche");j=s.index("</style>",i);s=s[:j]+CSS5+s[j:]
rep("const CBY=Object.fromEntries(CARDS.map(c=>[c.id,c]));","""const CBY=Object.fromEntries(CARDS.map(c=>[c.id,c]));
// Symbole statt Kürzel: je Karte und Gegenstand eine kleine Strichzeichnung
const ICO={
 dmg:'<path d="M12 3c3 3 4 6 4 10v7H8v-7c0-4 1-7 4-10zM8 16h8"/>',
 rate:'<path d="M5 20v-8c0-2 .7-4 2-5 1.3 1 2 3 2 5v8zM10 20V9c0-2 .7-4 2-5 1.3 1 2 3 2 5v11zM15 20v-8c0-2 .7-4 2-5 1.3 1 2 3 2 5v8z"/>',
 pspd:'<path d="M3 8h7M2 12h9M3 16h7M13 6l8 6-8 6z"/>',
 hp:'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM12 8v8M8 12h8"/>',
 regen:'<path d="M14.5 4.5a5 5 0 0 0-4.3 6.7L4 17.5 6.5 20l6.3-6.2A5 5 0 0 0 19.5 9.5l-3 3-2.5-.5-.5-2.5 3-3a5 5 0 0 0-2-2z"/>',
 crit:'<circle cx="12" cy="12" r="6"/><path d="M12 2v6M12 16v6M2 12h6M16 12h6"/>',
 multi:'<path d="M12 21L4 5M12 21V3M12 21l8-16M2.5 7.5L4 5l2.6 1.3M10 5l2-2 2 2M17.4 6.3L20 5l1.5 2.5"/>',
 pierce:'<path d="M2 12h19M17 8l4 4-4 4M8 5v14M12.5 5v14"/>',
 bounce:'<path d="M3 7l6 10 6-10 5 8M16.5 15.5H20V12"/>',
 critd:'<path d="M12 2l2.6 7.4H22l-6 4.6 2.4 7.5L12 17l-6.4 4.5L8 14 2 9.4h7.4z"/>',
 burn:'<path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 2-7 2 1 3 2 3 4 1-2 1-5 1-9z"/>',
 cryo:'<path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7M9.5 3.5L12 6l2.5-2.5M9.5 20.5L12 18l2.5 2.5"/>',
 vamp:'<path d="M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.6A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11zM12 10v5M9.5 12.5h5"/>',
 shield:'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM12 3v18"/>',
 luck:'<rect x="4.5" y="4.5" width="15" height="15" rx="2.5"/><path d="M8.5 8.5h.01M15.5 15.5h.01M12 12h.01M15.5 8.5h.01M8.5 15.5h.01" stroke-width="2.6"/>',
 shock:'<path d="M13 2L5 13h6l-1 9 9-12h-6z"/>',
 acid:'<path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11zM9.5 14a2.5 2.5 0 0 0 2.5 2.5"/>',
 boom:'<path d="M12 2l2 6 5-4-2 6 6 1-5 3 4 5-6-1-1 6-3-5-4 4v-6l-6-1 5-4-4-5 6 1z"/>',
 orb:'<path d="M12 2l1.5 7L22 13v2l-8.5-2-.5 6 3 2v1H8v-1l3-2-.5-6L2 15v-2l8.5-4z"/>',
 nova:'<circle cx="12" cy="12" r="2.5"/><circle cx="12" cy="12" r="6.5"/><circle cx="12" cy="12" r="10"/>',
 homing:'<path d="M3 20c0-9 5-14 14-14M13.5 2.5L18 6l-3.5 4"/><circle cx="19" cy="17" r="3"/>',
 rear:'<path d="M12 2v20M7 7l5-5 5 5M7 17l5 5 5-5"/>',
 chain:'<path d="M9.5 12a3 3 0 0 1 3-3H16a3 3 0 0 1 0 6h-1M14.5 12a3 3 0 0 1-3 3H8a3 3 0 0 1 0-6h1"/>',
 glass:'<path d="M12 2l8 8-8 12-8-12zM4 10h16M12 2l-2 8 2 12M12 2l2 8"/>',
 twin:'<path d="M7 3v12M17 3v12M4 15h16v6H4zM5.5 3h3M15.5 3h3"/>',
 i_heal:'<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
 i_bomb:'<circle cx="11" cy="14" r="7"/><path d="M11 7V4.5h4M15 4.5l2.5-2M17 5l3 .5M16.5 3V1"/>',
 i_boost:'<path d="M5 12l7-7 7 7M5 19l7-7 7 7"/>',
 i_ice:'<path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7M9.5 3.5L12 6l2.5-2.5M9.5 20.5L12 18l2.5 2.5"/>'
};
const ico=id=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(ICO[id]||'')+'</svg>';
const hi=s=>s.replace(/([+−–-]?\\d+(?:[.,]\\d+)?(?:\\s?%|×)?)/g,'<b>$1</b>');           // Zahlenwerte hervorheben
const lvStars=n=>'★'.repeat(Math.min(n,5))+'☆'.repeat(5-Math.min(n,5));
// Flieger im Scheinwerferlicht: wie viele Kegel treffen sie gerade
function lit(e){let n=0;for(const s of SL)if((e.x-s.tx)**2+(e.y-s.ty)**2<(s.sr||70)**2)n++;return n}""")
rep("""b.innerHTML='<div class="ic"><span>'+c.ic+'</span></div><div class="rar">'+tr(c.t||RAR[c.r].n)+'</div><div class="nm">'+tr(c.n)+'</div><div class="ds">'+tr(c.d)+'</div>'+extra(c)+'<div class="lv">'+tr('STUFE')+' '+u(c.id)+' → '+(u(c.id)+1)+'</div>';""",
"""b.innerHTML='<div class="ic">'+ico(c.id)+'</div><div class="rar">'+tr(c.t||RAR[c.r].n)+'</div><div class="nm">'+tr(c.n)+'</div><div class="ds">'+hi(tr(c.d))+'</div>'+extra(c)+'<div class="lv"><span class="st">'+lvStars(u(c.id)+1)+'</span>'+(u(c.id)?tr('STUFE')+' '+u(c.id)+' → '+(u(c.id)+1):'<span class="nw">'+tr('NEU')+'</span>')+'</div>';""")
rep("""<i>'+c.ic+'</i><b>'+tr(e?c.ev.n:c.n)""","""<i>'+ico(k)+'</i><b>'+tr(e?c.ev.n:c.n)""")
rep("b.textContent=k?ITEMS[k].ic:'';","b.innerHTML=k?ico('i_'+k):'';")
rep("""<span data-t>TURBO</span></button>""","""<span data-t>TURBO</span><em id="odp"></em></button>""")
rep("$('od').classList.toggle('rdy',S.odc>=100&&S.od<=0);","$('od').classList.toggle('rdy',S.odc>=100&&S.od<=0);$('odp').textContent=S.od>0?'':S.odc>=100?'»':Math.floor(S.odc)+' %';")
# ---- Scheinwerfer als Mechanik: ein Kegel +25 % Schaden, zwei Kegel zusätzlich +35 % Krit-Chance
rep(" if(e.dead)return;if(e.vulnT>0)d*=1+e.vuln;"," if(e.dead)return;if(lit(e))d*=1.25;if(e.vulnT>0)d*=1+e.vuln;")
rep(" let d=p.d;const crit=R()<P.crit;"," let d=p.d;const crit=R()<P.crit+(lit(e)>1?.35:0);")
rep("Gegenstände und Turbo zündest du selbst.","Gegenstände und Turbo zündest du selbst.<br>Im Scheinwerferlicht nehmen Flieger mehr Schaden.",2)
rep("You trigger items and Overdrive yourself.","You trigger items and Overdrive yourself.<br>Aircraft caught in a searchlight take more damage.")
rep("const EN={","const EN={'NEU':'NEW',")
# ---- Leuchtspur je Schadensart klar unterscheidbar
rep("if(u('cryo'))a.push('#8fe9ff');if(u('shock'))a.push('#fff23d');if(u('acid'))a.push('#3dff9a');","if(u('cryo'))a.push('#e6f4ff');if(u('shock'))a.push('#35c8ff');if(u('acid'))a.push('#6dff6a');")
open('/home/claude/flak/index.html','w').write(s)
print(len(s))
