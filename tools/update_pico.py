#!/usr/bin/env python3
"""Sección #pico: por qué el pico de lluvias en Zorritos (febrero y marzo) no coincide con el máximo de El Niño (diciembre).

Genera entre <!-- PICO:START --> y <!-- PICO:END -->:
  1. Gráfico de 1997-98 en tres filas (exceso sobre lo normal, temperatura real del mar, lluvia en Zorritos).
  2. Escalera de lluvia según la temperatura real del mar.
  3. Gráfico de la temperatura real del mar de este año (semanal, NOAA OISST) frente a 1982-83 y 1997-98.
  4. Tablas plegadas: los diez Niños desde 1957 y otros lugares del mundo.
Lee la lluvia del JSON seg-lluvia de la página (lo escribe update_proyeccion.py) y descarga de NOAA solo la serie semanal.
Si NOAA no responde, deja el bloque como estaba. Solo biblioteca estándar."""
import os, re, sys, json, datetime, subprocess, urllib.request

root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE=os.path.join(root,'zorritos-nino-mapa-peligro.html')
WEEKLY='https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for'
MES10=['Set','Oct','Nov','Dic','Ene','Feb','Mar','Abr','May','Jun']
M12=['ene','feb','mar','abr','may','jun','jul','ago','set','oct','nov','dic']
# Niño 1+2, NOAA OISST v2.1 mensual, de setiembre a junio (valores históricos, no cambian)
REAL98=[24.21,24.44,25.36,26.57,27.40,28.01,28.51,28.07,27.46,25.09]
ANOM98=[3.63,3.57,3.73,3.73,2.88,1.91,1.91,2.34,2.84,1.92]
REAL83=[21.91,22.67,24.40,25.73,26.82,27.65,28.34,28.10,27.87,27.20]
# Mediana de lluvia mensual en Zorritos (ERA5) según la temperatura real del mar (OISST), 1982–2026. Calculado el 28 nov 2026.
ESCALERA=[('Menos de 25 °C',5,381),('25 a 26 °C',53,71),('26 a 27 °C',91,58),('27 a 28 °C',213,20),('Más de 28 °C',540,8)]
# Los diez Niños desde 1957: máximo del exceso en el Pacífico central (Niño 3.4, ERSST v5, ventana set–mar) y mes más lluvioso
# en Zorritos (ERA5). Calculado el 28 nov 2026.
EVENTOS=[('1957‑58','enero de 1958','marzo',292),('1965‑66','octubre de 1965','marzo',118),('1972‑73','diciembre de 1972','febrero',262),
         ('1982‑83','enero de 1983','marzo',606),('1986‑87','enero de 1987','marzo',274),('1991‑92','enero de 1992','marzo',600),
         ('1997‑98','noviembre de 1997','febrero',674),('2015‑16','noviembre de 2015','febrero',224),
         ('2016‑17','no hubo: fue un Niño solo costero','marzo',477),('2023‑24','diciembre de 2023','febrero',127)]
# Estación de Tumbes (aeropuerto, a unos 35 km de Zorritos), NOAA GHCN-Monthly v4, PEM00084370: lluvia de diciembre a mayo (mm)
ESTACION=[('1982‑83',[370,354,345,515,515,889]),('1997‑98',[617,457,836,330,372,184])]
MUNDO=[('Tumbes, estación del aeropuerto','Febrero en 1998; mayo en 1983','Diciembre ya había dejado 617 y 370 mm.'),
       ('Piura','Enero en 1998; marzo y abril en 1983','Mismo mecanismo, con un calendario más irregular.'),
       ('Guayaquil, Ecuador','Abril en 1998; marzo en 1983','Llovió fuerte de diciembre a mayo.'),
       ('Galápagos, San Cristóbal','Abril en 1998; junio en 1983','Llovió desde diciembre, mientras el mar siguió caliente.'),
       ('California','Fines del invierno, de enero a marzo','El efecto crece aunque El Niño ya esté bajando.'),
       ('Kiritimati, Pacífico central','Durante todo el evento','Allí el mar pasa de 28 °C todo el año.')]

def fetch(url):
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        return urllib.request.urlopen(req,timeout=60).read().decode('latin-1')
    except Exception:
        return subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0',url],capture_output=True,text=True,check=True).stdout
def dec(v,nd=1): return f'{v:.{nd}f}'.replace('.',',')
def sig(v): return ('+' if v>=0 else '−')+dec(abs(v))
def n0(v): return f'{v:,.0f}'.replace(',',' ')
def fd(d): return f'{d.day} {M12[d.month-1]}'

s=open(PAGE,encoding='utf-8').read()
a=s.index('<!-- PICO:START -->'); b=s.index('<!-- PICO:END -->')+len('<!-- PICO:END -->')
old=s[a:b]
LL=json.loads(re.search(r'<script type="application/json" id="seg-lluvia">(.*?)</script>',s,re.S).group(1))
def mensual(arr,y0):
    out=[0.0]*10; d0=datetime.date(y0,9,1)
    for i,v in enumerate(arr):
        d=d0+datetime.timedelta(days=i); k=(d.month-9)%12
        if k<10 and v: out[k]+=v
    return out
RAIN98=mensual(LL['a98'],1997)
cur_y0=int(LL['inicio'][:4])

# ---------- serie semanal de NOAA (temperatura real y exceso, región Niño 1+2)
try:
    weeks=[]
    for line in fetch(WEEKLY).splitlines():
        m=re.match(r'^\s*(\d{2})([A-Z]{3})(\d{4})\s+(\d+\.\d)\s*(-?\d+\.\d)',line)
        if m:
            d=datetime.date(int(m.group(3)),['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'].index(m.group(2))+1,int(m.group(1)))
            weeks.append((d,float(m.group(4)),float(m.group(5))))
    S0=datetime.date(cur_y0,9,1); S1=datetime.date(cur_y0+1,6,30)
    cur=[w for w in weeks if S0<=w[0]<=S1]
    assert cur, 'sin semanas de la temporada'
except Exception as e:
    print('update_pico: NOAA no respondió, se conserva el bloque anterior:',e); sys.exit(0)

# ---------- gráfico 1: 1997-98 en tres filas
W=960; L=56; R=24; pw=W-L-R
def X(i): return L+(i+0.5)*pw/10
g=[f'<svg viewBox="0 0 {W} 420" width="100%" role="img" aria-labelledby="pico1-title" style="max-width:100%;height:auto;font-family:var(--body);font-size:13px">',
   '<title id="pico1-title">El Niño 1997-98 mes a mes: exceso de temperatura del mar, temperatura real del mar y lluvia en Zorritos</title>']
ia=max(range(10),key=lambda i:(ANOM98[i],i)); ir=max(range(10),key=lambda i:RAIN98[i])
cw=pw/10
g.append(f'<rect x="{X(ia)-cw/2:.1f}" y="30" width="{cw:.1f}" height="356" fill="var(--haz-m)" opacity=".22"/>')
g.append(f'<rect x="{X(ir)-cw/2:.1f}" y="30" width="{cw:.1f}" height="356" fill="var(--haz-vh)" opacity=".13"/>')
g.append(f'<text x="{X(ia):.1f}" y="22" text-anchor="middle" fill="var(--fg)" style="font-size:12px;font-weight:600">máximo del exceso</text>')
g.append(f'<text x="{X(ir):.1f}" y="22" text-anchor="middle" fill="var(--fg)" style="font-size:12px;font-weight:600">máximo de lluvia</text>')
def panel(y0,h,title,vals,lo,hi,col,fmt,bars=False,ref=None):
    Y=lambda v:y0+h-(v-lo)*h/(hi-lo)
    g.append(f'<text x="{L}" y="{y0-8}" fill="var(--muted)" style="font-family:var(--mono);font-size:11px;letter-spacing:.06em;text-transform:uppercase">{title}</text>')
    g.append(f'<line x1="{L}" x2="{L+pw}" y1="{y0+h}" y2="{y0+h}" stroke="var(--line)" stroke-width="1"/>')
    if ref:
        g.append(f'<line x1="{L}" x2="{L+pw}" y1="{Y(ref[0]):.1f}" y2="{Y(ref[0]):.1f}" stroke="var(--fg)" stroke-width="1" stroke-dasharray="4 3" opacity=".6"/>')
        g.append(f'<text x="{L+pw-4}" y="{Y(ref[0])-4:.1f}" text-anchor="end" fill="var(--fg)" style="font-size:11px">{ref[1]}</text>')
    if bars:
        for i,v in enumerate(vals):
            g.append(f'<rect x="{X(i)-22:.1f}" y="{Y(v):.1f}" width="44" height="{max(1,y0+h-Y(v)):.1f}" fill="{col}" rx="2"><title>{MES10[i]}: {fmt(v)}</title></rect>')
    else:
        g.append('<path d="M'+' L'.join(f'{X(i):.1f},{Y(v):.1f}' for i,v in enumerate(vals))+f'" fill="none" stroke="{col}" stroke-width="2.5" stroke-linejoin="round"/>')
        for i,v in enumerate(vals): g.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="3.5" fill="{col}" stroke="var(--panel)" stroke-width="1.5"><title>{MES10[i]}: {fmt(v)}</title></circle>')
    im=max(range(10),key=lambda i:(vals[i],i))
    for i,v in enumerate(vals):
        g.append(f'<text x="{X(i):.1f}" y="{Y(v)-8:.1f}" text-anchor="middle" fill="var(--fg)" style="font-family:var(--mono);font-size:11.5px;font-weight:{700 if i==im else 400}">{fmt(v)}</text>')
panel(52,70,'Exceso sobre lo normal (°C)',ANOM98,0,4.4,'var(--accent)',sig)
panel(176,70,'Temperatura real del mar (°C)',REAL98,23.5,29.2,'#c1272d',dec,ref=(27,'27 °C'))
panel(300,82,'Lluvia en Zorritos (mm al mes)',RAIN98,0,760,'var(--queb)',n0,bars=True)
for i,m in enumerate(MES10):
    g.append(f'<text x="{X(i):.1f}" y="404" text-anchor="middle" fill="var(--muted)" style="font-family:var(--mono);font-size:11.5px">{m} {"97" if i<4 else "98"}</text>')
g.append('</svg>'); svg1='\n'.join(g)

# ---------- escalera
mx=max(v for _,v,_ in ESCALERA)
esc=''.join(f'<div class="bar" tabindex="0" title="{lab}: mediana de {v} mm al mes en {n} meses"><span class="lab" style="min-width:110px">{lab}</span><span class="trk"><span class="fill" style="width:{max(1.5,v*100/mx):.1f}%;background:{"var(--haz-vh)" if v>=500 else "var(--haz-h)" if v>=200 else "var(--haz-m)" if v>=50 else "var(--muted)"}"></span></span><span class="val">{v} mm</span></div>' for lab,v,n in ESCALERA)

# ---------- gráfico 2: temperatura real del mar, este año frente a los dos Niños extraordinarios
H2=380; T2=26; B2=42; R2=96; ph2=H2-T2-B2; pw2=W-L-R2; DAYS=(S1-S0).days+1
lo,hi=20.0,30.0
def Xd(d): return L+((d-S0).days+0.5)*pw2/DAYS
def Y2(v): return T2+ph2-(v-lo)*ph2/(hi-lo)
g=[f'<svg viewBox="0 0 {W} {H2}" width="100%" role="img" aria-labelledby="pico2-title" style="max-width:100%;height:auto;font-family:var(--body);font-size:13px">',
   f'<title id="pico2-title">Temperatura real del mar frente a Tumbes y Piura: temporada {cur_y0}-{str(cur_y0+1)[2:]} frente a 1982-83 y 1997-98</title>']
g.append(f'<rect x="{L}" y="{Y2(hi):.1f}" width="{pw2}" height="{Y2(28)-Y2(hi):.1f}" fill="var(--haz-vh)" opacity=".13"/>')
g.append(f'<rect x="{L}" y="{Y2(28):.1f}" width="{pw2}" height="{Y2(27)-Y2(28):.1f}" fill="var(--haz-h)" opacity=".15"/>')
g.append(f'<text x="{L+8}" y="{Y2(hi)+15:.1f}" fill="var(--fg)" style="font-size:11.5px;font-weight:600">más de 28 °C: lluvias extremas</text>')
g.append(f'<text x="{L+8}" y="{Y2(28)+15:.1f}" fill="var(--fg)" style="font-size:11.5px;font-weight:600">27 a 28 °C: lluvias fuertes</text>')
for v in range(20,31,2):
    g.append(f'<line x1="{L}" x2="{L+pw2}" y1="{Y2(v):.1f}" y2="{Y2(v):.1f}" stroke="var(--line)" stroke-width="1"/>')
    g.append(f'<text x="{L-8}" y="{Y2(v)+4:.1f}" text-anchor="end" fill="var(--muted)" style="font-family:var(--mono);font-size:12px">{v}</text>')
g.append(f'<text x="{L-44}" y="{T2-10}" fill="var(--muted)" style="font-size:12px">°C</text>')
mid=[]
for k in range(10):
    m=(8+k)%12+1; y=cur_y0+(1 if k>=4 else 0); d0=datetime.date(y,m,1); mid.append(datetime.date(y,m,15))
    g.append(f'<line x1="{Xd(d0)-pw2/DAYS/2:.1f}" x2="{Xd(d0)-pw2/DAYS/2:.1f}" y1="{T2}" y2="{T2+ph2}" stroke="var(--line)" stroke-width="1"/>')
    g.append(f'<text x="{Xd(mid[-1]):.1f}" y="{T2+ph2+18}" text-anchor="middle" fill="var(--muted)" style="font-family:var(--mono);font-size:11.5px">{MES10[k]}</text>')
_xl=Xd(cur[-1][0]); g.append(f'<rect x="{_xl:.1f}" y="{T2}" width="{max(0,L+pw2-_xl):.1f}" height="{ph2}" fill="var(--panel2)" opacity=".4"/>')
def hist(vals,col,lab,dx,dy,anchor):
    pts=[(Xd(mid[i]),Y2(v)) for i,v in enumerate(vals)]
    g.append('<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+f'" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>')
    for i,v in enumerate(vals): g.append(f'<circle cx="{pts[i][0]:.1f}" cy="{pts[i][1]:.1f}" r="3" fill="{col}" stroke="var(--panel)" stroke-width="1.5"><title>{lab}, {MES10[i]}: {dec(v)} °C</title></circle>')
    i27=next((i for i,v in enumerate(vals) if v>=27),None)
    if i27 is not None:
        g.append(f'<circle cx="{pts[i27][0]:.1f}" cy="{pts[i27][1]:.1f}" r="7" fill="none" stroke="{col}" stroke-width="2"/>')
        g.append(f'<text x="{pts[i27][0]+dx:.1f}" y="{pts[i27][1]+dy:.1f}" text-anchor="{anchor}" fill="var(--fg)" style="font-size:11.5px;font-weight:600">27 °C en {MES10[i27].lower()}</text>')
    g.append(f'<text x="{pts[-1][0]+8:.1f}" y="{pts[-1][1]+4:.1f}" fill="var(--fg)" style="font-size:12px;font-weight:600"><tspan fill="{col}">■</tspan> {lab}</text>')
    return i27
i83=hist(REAL83,'#1f4e79','1982‑83',10,18,'start'); i98=hist(REAL98,'#2a9d8f','1997‑98',-10,-12,'end')
pts=[(Xd(d),Y2(t)) for d,t,_ in cur]
g.append('<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="none" stroke="#c1272d" stroke-width="3" stroke-linejoin="round"/>')
for (d,t,an),(x,y) in zip(cur,pts): g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#c1272d"><title>Semana del {fd(d)}: {dec(t)} °C ({sig(an)} °C sobre lo normal)</title></circle>')
c27=next((w for w in cur if w[1]>=27),None)
lastw=cur[-1]; xl,yl=pts[-1]
if c27:
    xc,yc=Xd(c27[0]),Y2(c27[1]); g.append(f'<circle cx="{xc:.1f}" cy="{yc:.1f}" r="7" fill="none" stroke="#c1272d" stroke-width="2"/>')
_ly=min(yl-30,Y2(28.45)); _right=xl<L+pw2*0.55
g.append(f'<line x1="{xl:.1f}" y1="{yl-6:.1f}" x2="{xl:.1f}" y2="{_ly+5:.1f}" stroke="#c1272d" stroke-width="1"/>')
g.append(f'<text x="{(xl-4) if _right else (xl+4):.1f}" y="{_ly:.1f}" text-anchor="{"start" if _right else "end"}" fill="var(--fg)" style="font-size:12.5px;font-weight:700"><tspan fill="#c1272d">■</tspan> {cur_y0}‑{str(cur_y0+1)[2:]}: {dec(lastw[1])} °C el {fd(lastw[0])}'+(f' (27 °C desde el {fd(c27[0])})' if c27 else '')+'</text>')
g.append('</svg>'); svg2='\n'.join(g)

# ---------- textos y tablas
def mes27(i): return ['setiembre','octubre','noviembre','diciembre','enero','febrero','marzo','abril','mayo','junio'][i]
if c27:
    k=(c27[0].month-9)%12; adel=(i98-k) if i98 is not None else None
    h3b=f'Este año el mar llegó a 27 °C en {mes27(k)}'+(f', {["","un mes","dos meses","tres meses","cuatro meses"][adel]} antes que en 1997‑98' if adel and 0<adel<5 else '')
    p2=(f'El mar frente a Tumbes está a {dec(lastw[1])} °C (semana del {fd(lastw[0])}). En 1997‑98 llegó a 27 °C recién en {mes27(i98)}, y en 1982‑83, en {mes27(i83)}. '
        'Por eso las lluvias fuertes se adelantaron, y diciembre y enero ya serán meses muy lluviosos. Lo más probable es que el máximo llegue entre febrero y abril, cuando el agua esté más caliente. En un Niño largo puede alargarse hasta mayo, como en 1983.')
else:
    h3b='Este año: cuánto falta para que el mar llegue a 27 °C'
    p2=f'El mar frente a Tumbes está a {dec(lastw[1])} °C (semana del {fd(lastw[0])}). En 1997‑98 llegó a 27 °C en {mes27(i98)}, y en 1982‑83, en {mes27(i83)}.'
tb0=''.join('<tr><td>'+e+'</td>'+''.join(f'<td class="num">{"<b>" if v==max(vals) else ""}{n0(v)}{"</b>" if v==max(vals) else ""}</td>' for v in vals)+'</tr>' for e,vals in ESTACION)
tb1=''.join(f'<tr><td>{e}</td><td>{p}</td><td>{m}</td><td class="num">{n0(mm)}</td></tr>' for e,p,m,mm in EVENTOS)
tb2=''.join(f'<tr><td>{l}</td><td>{m}</td><td>{q}</td></tr>' for l,m,q in MUNDO)
body=f'''<p style="max-width:75ch"><b>Las dos fechas son ciertas, pero miden cosas distintas.</b> Diciembre es cuando el Pacífico central se sale más de lo normal: ese es el "pico de El Niño" del que hablan las noticias. Las lluvias en Zorritos dependen de la temperatura real del agua frente a la costa, y esa sigue subiendo hasta marzo porque es verano.</p>
<h3 style="margin-top:14px">1997‑98: el exceso tocó techo en {mes27(ia)}; la lluvia, en {mes27(ir)}</h3>
<figure>
<div class="seg-wrap">{svg1}</div>
<figcaption>Entre diciembre y febrero el exceso bajó de {sig(ANOM98[3])} a {sig(ANOM98[5])} °C, pero el agua pasó de {dec(REAL98[3])} a {dec(REAL98[5])} °C y la lluvia casi se duplicó. Mar: región Niño 1+2 (NOAA OISST). Lluvia: reanálisis ERA5 en el punto de Zorritos.</figcaption>
</figure>
<h3 style="margin-top:18px">La regla: cuanto más caliente el agua, más llueve</h3>
<div class="chart" style="max-width:640px"><p class="note" style="margin:0">Mediana de lluvia mensual en Zorritos según la temperatura real del mar, 1982–2026.</p><div class="bars">{esc}</div></div>
<p class="note" style="max-width:75ch;margin-top:6px">Los estudios del Instituto Geofísico del Perú llegan a lo mismo: cuenta la temperatura real del agua, no el exceso, y bastan unos 26 °C frente a la costa para que llueva mucho (Woodman y Takahashi, 2014; Takahashi, 2004).</p>
<h3 style="margin-top:18px">Lo que midió la estación de Tumbes en los dos Niños extraordinarios</h3>
<div class="tablewrap"><table style="min-width:560px"><thead><tr><th>Temporada</th><th class="num">Dic</th><th class="num">Ene</th><th class="num">Feb</th><th class="num">Mar</th><th class="num">Abr</th><th class="num">May</th></tr></thead><tbody>{tb0}</tbody></table></div>
<p style="max-width:75ch;margin-top:8px">Milímetros de lluvia por mes. En los dos casos diciembre ya fue muy lluvioso, y el máximo llegó después: en febrero de 1998 y en mayo de 1983. SENAMHI espera esta temporada los mayores acumulados entre enero y marzo.</p>
<h3 style="margin-top:18px">{h3b}</h3>
<figure>
<div class="seg-wrap">{svg2}</div>
<figcaption>Temperatura real del mar en la región Niño 1+2. La línea roja es la medición semanal de NOAA de esta temporada; las otras dos, los valores mensuales de los Niños extraordinarios. El círculo marca cuándo cada temporada llegó a 27 °C.</figcaption>
</figure>
<p style="max-width:75ch;margin-top:10px">{p2}</p>
<details style="margin-top:12px"><summary style="cursor:pointer;color:var(--accent)">Ver los diez Niños desde 1957 y otros lugares del mundo</summary>
<div class="tablewrap" style="margin-top:10px"><table style="min-width:640px"><thead><tr><th>Niño</th><th>Máximo del exceso en el Pacífico central</th><th>Mes más lluvioso en Zorritos</th><th class="num">Lluvia de ese mes (mm)</th></tr></thead><tbody>{tb1}</tbody></table></div>
<p class="note" style="margin-top:6px">En ocho de los nueve Niños del Pacífico central el máximo del exceso cayó entre noviembre y enero. Según el reanálisis ERA5, el mes más lluvioso en Zorritos fue febrero o marzo en los diez; la estación de Tumbes coincide en 1992 y 1998, pero en 1983 midió su máximo en mayo. Exceso: región Niño 3.4, NOAA ERSST v5.</p>
<div class="tablewrap" style="margin-top:12px"><table style="min-width:640px"><thead><tr><th>Lugar</th><th>Cuándo llovió más</th><th>Lectura</th></tr></thead><tbody>{tb2}</tbody></table></div>
<p class="note" style="margin-top:6px">Estaciones de NOAA GHCN‑Monthly para Tumbes, Piura, Guayaquil y Galápagos en 1982‑83 y 1997‑98; Piura 1983, según León (IGP, 2015); California, según Jong y otros (2016). En Tumbes, abril de 1983 repite el valor de marzo y puede ser un dato rellenado.</p>
</details>'''

# ---------- sello y escritura
ms=re.search(r'<p class="stamp"[^\n]*\n',old)
old_body=old[len('<!-- PICO:START -->\n'):-len('\n<!-- PICO:END -->')]
if ms: old_body=old_body.replace(ms.group(0),'',1)
if ms and old_body==body:
    stamp=ms.group(0).rstrip('\n')
else:
    hoy=datetime.date.today()
    stamp=f'<p class="stamp" data-upd="{hoy.isoformat()}" data-rev="1">Gráficos regenerados el {hoy.day} {M12[hoy.month-1]} {hoy.year} con la temperatura semanal del mar de NOAA hasta el {fd(lastw[0])}.</p>'
s=s[:a]+'<!-- PICO:START -->\n'+stamp+'\n'+body+'\n<!-- PICO:END -->'+s[b:]
open(PAGE,'w',encoding='utf-8').write(s)
print('pico actualizado: mar a',lastw[1],'°C el',lastw[0],'| 27 °C desde',c27 and c27[0],'| lluvia 1997-98',[round(v) for v in RAIN98])
