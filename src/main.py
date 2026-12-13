import flet as ft, random, datetime, time, threading, math
MATS=[('Скальный грунт',0.20),('Полускальный грунт',0.25),('Крупнообломочный',0.27),('Пески, супеси',0.30),('Суглинки',0.35),('Глина',0.42),('Дисперсный грунт',0.32),('Глинистый грунт',0.38),('Заторфованный грунт',0.45),('Набухающий грунт',0.40),('Просадочный грунт',0.35),('Пучинистый грунт',0.35),('Ил',0.48),('Торф',0.50),('Почва',0.35),('Грунт',0.30)]
GRADS=[{'code':'Б1','name':'Скальный грунт','mu':0.20,'ed':False},{'code':'Б2','name':'Крупнообломочный','mu':0.27,'ed':False},{'code':'Б3','name':'Пески, супеси','mu':0.30,'ed':False},{'code':'Б4','name':'Суглинки','mu':0.35,'ed':False},{'code':'Б5','name':'Глина','mu':0.42,'ed':False}]+[{'code':f'И{i}','name':'Грунт','mu':0.30,'ed':True} for i in range(1,9)]
class State:
 def __init__(s):
  s.pwr,s.scr,s.grads,s.gi=False,'BOOT',[dict(g) for g in GRADS],2
  s.is01,s.strikes,s.cur,s.cpos=False,list(),False,11
  s.arch,s.ai,s.asub,s.cyes=list(),0,0,False
  s.mi,s.si,s.csi,s.bl,s.spr,s.dly,s.tz,s.lts=0,0,0,1,True,1,5,0.0
  s.sec,s.emin,s.emax=True,85.0,98.0
 @property
 def cg(s): return s.grads[s.gi]
 def strike(s):
  if time.time()-s.lts<0.3: return
  s.lts=time.time()
  if len(s.strikes)>=3: s.strikes=list()
  dm,fb=(0.20,4200.0) if s.is01 else (0.30,7150.0)
  fn=int(round(fb*random.uniform(0.95,1.05)))
  ev=(random.uniform(s.emin,s.emax) if s.sec else random.uniform(60,120))*(1+len(s.strikes)*random.uniform(0.015,0.03))
  em=max(5,min(300 if s.is01 else 370,int(round(ev))))
  lm=(fn*(1-s.cg['mu']**2))/(dm*em*1_000_000.0)
  lu=max(50,min(9999,int(round(lm*1_000_000))))
  wf=[max(0,int(round(fn*(math.sin((i/19.5)*math.pi) if i<=19 else -0.12*math.sin(((i-19)/11.0)*math.pi))))) for i in range(31)]
  wl=[max(0,int(round(lu*(math.sin((i/22.5)*math.pi) if i<=22 else 0.15*math.exp(-0.5*(i-22)))))) for i in range(31)]
  s.strikes.append({'E':em,'L':lu,'F':fn,'wf':wf,'wl':wl}); s.cur,s.cpos=False,11
  if len(s.strikes)==3:
   el=[x['E'] for x in s.strikes]; ea=sum(el)/3.0
   sd=math.sqrt(sum((x-ea)**2 for x in el)/2.0); q=(0.1*ea)/sd if sd>0.001 else 9.99
   s.scr='SPREAD_WARN' if (s.spr and q<0.88) else 'AVG_CONFIRM'
def main(page: ft.Page):
 page.title='ПДУ-МГ4 «УДАР»'; page.bgcolor='#16191E'; page.padding=8
 page.horizontal_alignment=ft.CrossAxisAlignment.CENTER; page.vertical_alignment=ft.MainAxisAlignment.CENTER
 st=State(); ON,DIM,OFF,INK='#A8BF9E','#889E80','#495146','#0C140B'
 ie1=ft.TextField(label='Мин E',value=str(st.emin),width=110,dense=True)
 ie2=ft.TextField(label='Макс E',value=str(st.emax),width=110,dense=True)
 sw1=ft.Switch(label='Фикс E',value=st.sec); sw2=ft.Switch(label='4.01 (200мм)',value=st.is01)
 def sv_sec(e):
  try: st.emin,st.emax,st.sec,st.is01=float(ie1.value.replace(',','.')),float(ie2.value.replace(',','.')),sw1.value,sw2.value
  except: pass
  sp.visible=False; rnd()
 sp=ft.Container(visible=False,bgcolor='#232832',padding=8,border_radius=8,content=ft.Column([ft.Text('ПЛОЩАДКА (СКРЫТО)',size=11,weight=ft.FontWeight.BOLD,color='#FFB74D'),ft.Row([ie1,ie2],alignment=ft.MainAxisAlignment.CENTER),ft.Row([sw1,sw2],alignment=ft.MainAxisAlignment.CENTER),ft.Button('Применить',on_click=sv_sec)],horizontal_alignment=ft.CrossAxisAlignment.CENTER,spacing=4))
 body=ft.Column(expand=True,spacing=2); sline=ft.Text('',size=11,weight=ft.FontWeight.BOLD,color=INK,font_family='monospace')
 def wave(d,ci=None):
  wf,wl=d['wf'],d['wl']; mf,ml=max(wf) or 1,max(wl) or 1; cs=list()
  for i in range(0,31,2):
   hf,hl=max(2,int((wf[i]/mf)*38)),max(2,int((wl[i]/ml)*34))
   bc='#B71C1C' if (ci is not None and abs(i-ci)<=1) else INK
   cs.append(ft.Column([ft.Container(width=3,height=40-hf),ft.Container(width=3,height=hf,bgcolor=bc),ft.Container(width=3,height=2),ft.Container(width=3,height=36-hl),ft.Container(width=3,height=hl,bgcolor=bc)],spacing=0))
  return ft.Container(width=125,height=96,border=ft.Border.all(1,INK),padding=2,content=ft.Row(cs,spacing=1,alignment=ft.MainAxisAlignment.CENTER))
 def tap(e=None):
  if st.pwr and st.scr=='MEASURE' and not st.cur: st.strike(); rnd()
 lcd=ft.GestureDetector(on_tap=tap,content=ft.Container(width=316,height=196,bgcolor=ON,border=ft.Border.all(3,'#1A1E24'),border_radius=4,padding=7,content=ft.Column([body,ft.Container(bgcolor=INK,padding=ft.Padding.symmetric(horizontal=4,vertical=1),content=sline)],spacing=2)))
 def tx(v,sz=12,b=True,inv=False,al=ft.TextAlign.LEFT):
  t=ft.Text(v,size=sz,weight=ft.FontWeight.BOLD if b else ft.FontWeight.NORMAL,color=ON if inv else INK,font_family='monospace',text_align=al)
  return ft.Container(bgcolor=INK,padding=ft.Padding.symmetric(horizontal=3,vertical=0),content=t) if inv else t
def main(page: ft.Page):
 page.title='ПДУ-МГ4 «УДАР»'; page.bgcolor='#16191E'; page.padding=8
 page.horizontal_alignment=ft.CrossAxisAlignment.CENTER; page.vertical_alignment=ft.MainAxisAlignment.CENTER
 st=State(); ON,DIM,OFF,INK='#A8BF9E','#889E80','#495146','#0C140B'
 ie1=ft.TextField(label='Мин E',value=str(st.emin),width=110,dense=True)
 ie2=ft.TextField(label='Макс E',value=str(st.emax),width=110,dense=True)
 sw1=ft.Switch(label='Фикс E',value=st.sec); sw2=ft.Switch(label='4.01 (200мм)',value=st.is01)
 def sv_sec(e):
  try: st.emin,st.emax,st.sec,st.is01=float(ie1.value.replace(',','.')),float(ie2.value.replace(',','.')),sw1.value,sw2.value
  except: pass
  sp.visible=False; rnd()
 sp=ft.Container(visible=False,bgcolor='#232832',padding=8,border_radius=8,content=ft.Column([ft.Text('ПЛОЩАДКА (СКРЫТО)',size=11,weight=ft.FontWeight.BOLD,color='#FFB74D'),ft.Row([ie1,ie2],alignment=ft.MainAxisAlignment.CENTER),ft.Row([sw1,sw2],alignment=ft.MainAxisAlignment.CENTER),ft.Button('Применить',on_click=sv_sec)],horizontal_alignment=ft.CrossAxisAlignment.CENTER,spacing=4))
 body=ft.Column(expand=True,spacing=2); sline=ft.Text('',size=11,weight=ft.FontWeight.BOLD,color=INK,font_family='monospace')
 def wave(d,ci=None):
  wf,wl=d['wf'],d['wl']; mf,ml=max(wf) or 1,max(wl) or 1; cs=list()
  for i in range(0,31,2):
   hf,hl=max(2,int((wf[i]/mf)*38)),max(2,int((wl[i]/ml)*34))
   bc='#B71C1C' if (ci is not None and abs(i-ci)<=1) else INK
   cs.append(ft.Column([ft.Container(width=3,height=40-hf),ft.Container(width=3,height=hf,bgcolor=bc),ft.Container(width=3,height=2),ft.Container(width=3,height=36-hl),ft.Container(width=3,height=hl,bgcolor=bc)],spacing=0))
  return ft.Container(width=125,height=96,border=ft.Border.all(1,INK),padding=2,content=ft.Row(cs,spacing=1,alignment=ft.MainAxisAlignment.CENTER))
 def tap(e=None):
  if st.pwr and st.scr=='MEASURE' and not st.cur: st.strike(); rnd()
 lcd=ft.GestureDetector(on_tap=tap,content=ft.Container(width=316,height=196,bgcolor=ON,border=ft.Border.all(3,'#1A1E24'),border_radius=4,padding=7,content=ft.Column([body,ft.Container(bgcolor=INK,padding=ft.Padding.symmetric(horizontal=4,vertical=1),content=sline)],spacing=2)))
 def tx(v,sz=12,b=True,inv=False,al=ft.TextAlign.LEFT):
  t=ft.Text(v,size=sz,weight=ft.FontWeight.BOLD if b else ft.FontWeight.NORMAL,color=ON if inv else INK,font_family='monospace',text_align=al)
  return ft.Container(bgcolor=INK,padding=ft.Padding.symmetric(horizontal=3,vertical=0),content=t) if inv else t
 def rnd():
  if not st.pwr: lcd.content.bgcolor=OFF; body.controls.clear(); sline.value=''; page.update(); return
  lcd.content.bgcolor=DIM if st.bl==2 else ON; body.controls.clear()
  nw=datetime.datetime.now()+datetime.timedelta(hours=st.tz-5)
  sline.value=f'N{len(st.arch)+1:03d} {nw.strftime("%d.%m.%Y %H:%M:%S")} [■■■]'
  g=st.cg
  if st.scr=='BOOT': sline.value=''; body.controls.append(ft.Container(expand=True,alignment=ft.Alignment.CENTER,content=ft.Column([tx('ПДУ-МГ4',26,al=ft.TextAlign.CENTER),tx('«УДАР»',22,al=ft.TextAlign.CENTER)],horizontal_alignment=ft.CrossAxisAlignment.CENTER)))
  elif st.scr=='IDENT': body.controls.extend([tx('ИДЕНТИФИКАЦИЯ ПО',13,inv=True),tx('ПО: PDU-MG4 V1.02'),tx('Цифр.идент: 0x2E17'),tx('Зав.№ 596 СКБ Стройприбор')])
  elif st.scr=='AUTOTUNE':
   l=ft.Container(width=145,height=135,border=ft.Border.all(1,INK),padding=6,content=ft.Column([tx('Автоподстройка!',13),ft.Container(height=12),tx('Выполняется...',13)],alignment=ft.MainAxisAlignment.CENTER))
   r=ft.Column([tx(g['name'][:14],11),ft.Row([tx(g['code'],11,inv=True),tx(f'μ={g["mu"]:.2f}',11)],spacing=4),tx('Модуль упругости:',10,False),tx('E= --- МН/м²'),tx('Перемещение:',10,False),tx('L= ---- мкм'),tx('Сила удара:',10,False),tx('Fmax= ---- Н')],spacing=1)
   body.controls.append(ft.Row([l,r],spacing=6))
  elif st.scr=='MEASURE':
   if not st.strikes:
    l=ft.Container(width=145,height=138,border=ft.Border.all(1,INK),padding=4,content=ft.Column([tx('↓ Выполнить изм.:',10),tx('1.Установить штамп',9,False),tx('2.Поднять груз',9,False),tx('3.По вертикали',9,False),tx('4.СБРОСИТЬ ГРУЗ',10)],spacing=2))
    r=ft.Column([tx(g['name'][:14],11),ft.Row([tx(g['code'],11,inv=True),tx(f'μ={g["mu"]:.2f}',11)],spacing=4),tx('Модуль упругости:',10,False),tx('E₁= --- МН/м²'),tx('Перемещение:',10,False),tx('L₁= ---- мкм'),tx('Сила удара:',10,False),tx('Fmax₁= ---- Н')],spacing=1)
    body.controls.append(ft.Row([l,r],spacing=6))
   else:
    ls=st.strikes[-1]; k=len(st.strikes)
    lf=ft.Column([tx('F [КУРСОР]' if st.cur else 'F',10),wave(ls,st.cpos if st.cur else None),tx('L',10)],spacing=0)
    if st.cur: rt=ft.Column([tx(g['name'][:14],11),ft.Row([tx(g['code'],11,inv=True),tx(f'μ={g["mu"]:.2f}',11)],spacing=4),tx('Время:',10,False),tx(f'T={st.cpos*1200:05d} мкс'),tx('Перемещение:',10,False),tx(f'L={ls["wl"][st.cpos]:04d} мкм'),tx('Сила удара:',10,False),tx(f'F={ls["wf"][st.cpos]:05d} Н')],spacing=1)
    else: rt=ft.Column([tx(g['name'][:14],11),ft.Row([tx(g['code'],11,inv=True),tx(f'μ={g["mu"]:.2f}',11)],spacing=4),tx('Модуль упругости:',10,False),tx(f'E{k}={ls["E"]} МН/м²'),tx('Перемещение:',10,False),tx(f'L{k}={ls["L"]:04d} мкм'),tx('Сила удара:',10,False),tx(f'Fmax{k}={ls["F"]:05d} Н')],spacing=1)
    body.controls.append(ft.Row([lf,rt],spacing=6))
  elif st.scr=='AVG_CONFIRM':
   ea,la,fa=int(round(sum(x['E'] for x in st.strikes)/3)),int(round(sum(x['L'] for x in st.strikes)/3)),int(round(sum(x['F'] for x in st.strikes)/3))
   l=ft.Container(width=145,height=138,border=ft.Border.all(1,INK),padding=4,content=ft.Column([tx('Сохранение рез.',10,False),tx('В АРХИВ - ВВОД',10),ft.Divider(height=4,color=INK),tx('Без сохранения',10,False),tx('нажать РЕЖИМ',10)],spacing=2))
   r=ft.Column([tx(g['name'][:14],11),ft.Row([tx(g['code'],11,inv=True),tx(f'μ={g["mu"]:.2f}',11)],spacing=4),tx('Модуль упругости:',10,False),tx(f'E = {ea} МН/м²'),tx('Перемещение:',10,False),tx(f'L = {la:04d} мкм'),tx('Сила удара:',10,False),tx(f'F = {fa:05d} Н')],spacing=1)
   body.controls.append(ft.Row([l,r],spacing=6))
  elif st.scr=='SPREAD_WARN':
   ev=[x['E'] for x in st.strikes]; me=max(ev) or 1
   bs=[ft.Column([tx(str(v),10),ft.Container(width=24,height=max(10,int((v/me)*45)),bgcolor=INK)],horizontal_alignment=ft.CrossAxisAlignment.CENTER,spacing=1) for v in ev]
   body.controls.extend([tx('БОЛЬШОЙ РАЗМАХ',14,inv=True),ft.Row(bs,alignment=ft.MainAxisAlignment.CENTER,spacing=16),tx('Нажать РЕЖИМ - повтор',11)])
  elif st.scr=='MENU':
   its=['Измерение МОДУЛЯ УПРУГОСТИ','Архив','Градуировка','Настройки','Связь с ПК','Контакты']
   body.controls.append(tx('РЕЖИМ РАБОТЫ',12,inv=True))
   for i,it in enumerate(its): body.controls.append(tx(f'{"►" if i==st.mi else " "}{it}',12,i==st.mi))
  elif st.scr=='ARCHIVE':
   if not st.arch: body.controls.append(ft.Container(expand=True,alignment=ft.Alignment.CENTER,content=tx('ЗАПИСЕЙ НЕТ',18)))
   else:
    rc=st.arch[st.ai]; sline.value=f'M{rc["id"]:03d} {rc["time"]} [■■■]'
    tl='Среднее (3 уд.):' if st.asub==0 else f'Удар №{st.asub} из 3:'
    d=rc if st.asub==0 else rc['strikes'][st.asub-1]
    l=ft.Container(width=142,height=138,border=ft.Border.all(1,INK),padding=3,content=ft.Column([tx('Листать: ▲/▼',9,False),tx('Удары: ВВОД',9),tx('Очистка: F',9),tx('Выход: РЕЖИМ',9)],spacing=3))
    r=ft.Column([tx(rc['mat'][:14],11),ft.Row([tx(rc['code'],11,inv=True),tx(f'μ={rc["mu"]:.2f}',11)],spacing=4),tx(tl,10),tx(f'E = {d["E"]} МН/м²'),tx(f'L = {d["L"]:04d} мкм',11),tx(f'F = {d["F"]:05d} Н',11)],spacing=1)
    body.controls.append(ft.Row([l,r],spacing=6))
  elif st.scr=='ARCH_CLEAR': body.controls.extend([tx('Очистка архива',13,inv=True),tx('Очистить архив?',14),tx(f'{"►" if st.cyes else " "} ДА',13),tx(f'{"►" if not st.cyes else " "} НЕТ',13)])
  elif st.scr=='GRAD':
   body.controls.append(tx('Градуировка (▲/▼, ВВОД)',11,inv=True))
   si=max(0,min(st.gi-3,len(st.grads)-6))
   for ix in range(si,si+6): gr=st.grads[ix]; body.controls.append(tx(f'{"►" if ix==st.gi else " "}{gr["code"]} {gr["name"]:<16} {gr["mu"]:.2f}',11,ix==st.gi))
  elif st.scr=='GRAD_MAT': body.controls.extend([tx(f'ГРАДУИРОВКА {g["code"]}: МАТЕРИАЛ',11,inv=True),tx(f'► {g["name"]}',15),tx('▲/▼: Список | ВВОД: К коэф.μ',11,False)])
  elif st.scr=='GRAD_MU': body.controls.extend([tx(f'ГРАДУИРОВКА {g["code"]}: КОЭФ. μ',11,inv=True),tx(f'Коэф. Пуассона μ = {g["mu"]:.2f}',15),tx('▲/▼: 0.10..0.70 | ВВОД: Ок',11,False)])
  elif st.scr=='SETTINGS':
   si=['Установка часов','Подсветка','Поверка/калибровка',f'Проверка РАЗБРОСОВ: {"ВКЛ" if st.spr else "ВЫКЛ"}',f'Задержка {st.dly} сек.']
   body.controls.append(tx('Настройки',12,inv=True))
   for i,it in enumerate(si): body.controls.append(tx(f'{"►" if i==st.si else " "}{it}',11,i==st.si))
  elif st.scr=='SET_CLOCK': body.controls.extend([tx('Установка часов',12,inv=True),tx(f'Время: {nw.strftime("%d.%m.%Y %H:%M")}'),tx(f'Пояс: +{st.tz:02d} ч (▲/▼, ВВОД)')])
  elif st.scr=='SET_LIGHT':
   body.controls.append(tx('Подсветка',12,inv=True))
   for i,m in enumerate(['По оконч. изм.','Всегда вкл.','Всегда выкл.']): body.controls.append(tx(f'{"►" if i==st.bl else " "}{m}',12,i==st.bl))
  elif st.scr=='SET_CAL': body.controls.extend([tx('Поверка/калибровка',12,inv=True),tx(f'{"►" if st.csi==0 else " "} Датчик силы'),tx(f'{"►" if st.csi==1 else " "} Датчик перемещения'),tx('Только при поверке!',10)])
  elif st.scr=='SET_CAL_F': body.controls.extend([tx('Поверка датчика силы',12,inv=True),tx('F=00000 Н  U=0019.2 мВ'),tx('1: 0571.0мВ -> 05130 Н',10,False),tx('ВВОД: Сброс | РЕЖИМ: Выход',10)])
  elif st.scr=='SET_CAL_L': body.controls.extend([tx('Поверка датчика перемещ.',12,inv=True),tx('S=00000 мкм (26.0 Гц)'),tx('01: 00144 -> 00050 мкм',10,False),tx('ВВОД: Сброс | РЕЖИМ: Выход',10)])
  elif st.scr=='SET_DELAY': body.controls.extend([tx('Задержка измерения',12,inv=True),tx(f'Задержка: {st.dly} сек.',16),tx('▲/▼: 1..5 сек | ВВОД: Ок',11,False)])
  elif st.scr=='PC_LINK': body.controls.extend([tx('СВЯЗЬ С ПК (USB)',12,inv=True),tx('Подключите кабель USB'),tx('РЕЖИМ: Выход в меню',11)])
  elif st.scr=='CONTACTS': body.controls.extend([tx('ООО «СКБ СТРОЙПРИБОР»',12,inv=True),tx('454084 г. Челябинск,',11,False),tx('ул. Калинина, 11 «Г»',11,False),tx('Тел: (351) 277-8-555',11)])
  page.update()
 def boot():
  time.sleep(2.5)
  if st.pwr and st.scr=='BOOT': st.scr='AUTOTUNE'; rnd()
  time.sleep(2.5)
  if st.pwr and st.scr=='AUTOTUNE': st.scr='MEASURE'; rnd()
 def b_pwr(e):
  st.pwr=not st.pwr
  if st.pwr: st.strikes,st.cur,st.scr=list(),False,'BOOT'; rnd(); threading.Thread(target=boot,daemon=True).start()
  else: rnd()
 def b_mod(e):
  if not st.pwr: st.pwr,st.scr=True,'IDENT'; rnd(); return
  if st.scr=='MEASURE' and st.cur: st.cur=False
  elif st.scr in ('AVG_CONFIRM','SPREAD_WARN'): st.strikes,st.scr=list(),'MEASURE'
  elif st.scr in ('SET_CLOCK','SET_LIGHT','SET_CAL','SET_DELAY'): st.scr='SETTINGS'
  elif st.scr in ('SET_CAL_F','SET_CAL_L'): st.scr='SET_CAL'
  elif st.scr=='ARCH_CLEAR': st.scr='ARCHIVE'
  else: st.scr='MENU' if st.scr!='MENU' else 'MEASURE'
  rnd()
 def b_f(e):
  if not st.pwr: return
  if st.scr=='MEASURE' and st.strikes: st.cur=not st.cur
  elif st.scr=='MEASURE': st.scr='GRAD'
  elif st.scr=='ARCHIVE' and st.arch: st.cyes,st.scr=False,'ARCH_CLEAR'
  rnd()
 def b_up(e):
  if not st.pwr: return
  if st.scr=='MEASURE':
   if st.cur: st.cpos=min(30,st.cpos+1)
   elif st.strikes: st.strikes.pop()
  elif st.scr=='MENU': st.mi=(st.mi-1)%6
  elif st.scr=='ARCHIVE' and st.arch: st.ai,st.asub=(st.ai-1)%len(st.arch),0
  elif st.scr=='ARCH_CLEAR': st.cyes=not st.cyes
  elif st.scr=='GRAD': st.gi=(st.gi-1)%len(st.grads)
  elif st.scr=='GRAD_MAT':
   ns=[m[0] for m in MATS]; ci=ns.index(st.cg['name']) if st.cg['name'] in ns else 0
   st.cg['name'],st.cg['mu']=MATS[(ci-1)%len(MATS)]
  elif st.scr=='GRAD_MU': st.cg['mu']=min(0.70,round(st.cg['mu']+0.01,2))
  elif st.scr=='SETTINGS': st.si=(st.si-1)%5
  elif st.scr=='SET_CLOCK': st.tz=st.tz+1 if st.tz<12 else -12
  elif st.scr=='SET_LIGHT': st.bl=(st.bl-1)%3
  elif st.scr=='SET_CAL': st.csi=1-st.csi
  elif st.scr=='SET_DELAY': st.dly=1 if st.dly>=5 else st.dly+1
  rnd()
 def b_dn(e):
  if not st.pwr: return
  if st.scr=='MEASURE' and st.cur: st.cpos=max(0,st.cpos-1)
  elif st.scr=='MENU': st.mi=(st.mi+1)%6
  elif st.scr=='ARCHIVE' and st.arch: st.ai,st.asub=(st.ai+1)%len(st.arch),0
  elif st.scr=='ARCH_CLEAR': st.cyes=not st.cyes
  elif st.scr=='GRAD': st.gi=(st.gi+1)%len(st.grads)
  elif st.scr=='GRAD_MAT':
   ns=[m[0] for m in MATS]; ci=ns.index(st.cg['name']) if st.cg['name'] in ns else 0
   st.cg['name'],st.cg['mu']=MATS[(ci+1)%len(MATS)]
  elif st.scr=='GRAD_MU': st.cg['mu']=max(0.10,round(st.cg['mu']-0.01,2))
  elif st.scr=='SETTINGS': st.si=(st.si+1)%5
  elif st.scr=='SET_CLOCK': st.tz=st.tz-1 if st.tz>-12 else 12
  elif st.scr=='SET_LIGHT': st.bl=(st.bl+1)%3
  elif st.scr=='SET_CAL': st.csi=1-st.csi
  elif st.scr=='SET_DELAY': st.dly=5 if st.dly<=1 else st.dly-1
  rnd()
 def b_ent(e):
  if not st.pwr: return
  if st.scr=='AUTOTUNE': st.scr='MEASURE'
  elif st.scr=='MEASURE' and not st.strikes: st.scr='GRAD'
  elif st.scr=='AVG_CONFIRM':
   nw=datetime.datetime.now()+datetime.timedelta(hours=st.tz-5)
   st.arch.insert(0,{'id':len(st.arch)+1,'time':nw.strftime('%d.%m.%Y %H:%M:%S'),'code':st.cg['code'],'mat':st.cg['name'],'mu':st.cg['mu'],'E':int(round(sum(x['E'] for x in st.strikes)/3)),'L':int(round(sum(x['L'] for x in st.strikes)/3)),'F':int(round(sum(x['F'] for x in st.strikes)/3)),'strikes':list(st.strikes)})
   st.strikes,st.scr=list(),'MEASURE'
  elif st.scr=='MENU': st.scr=['MEASURE','ARCHIVE','GRAD','SETTINGS','PC_LINK','CONTACTS'][st.mi]; st.ai=st.asub=0
  elif st.scr=='ARCHIVE' and st.arch: st.asub=(st.asub+1)%4
  elif st.scr=='ARCH_CLEAR':
   if st.cyes: st.arch.clear()
   st.scr='ARCHIVE'
  elif st.scr=='GRAD': st.scr='GRAD_MAT' if st.cg['ed'] else 'MEASURE'; st.strikes=list() if not st.cg['ed'] else st.strikes
  elif st.scr=='GRAD_MAT': st.scr='GRAD_MU'
  elif st.scr=='GRAD_MU': st.strikes,st.scr=list(),'MEASURE'
  elif st.scr=='SETTINGS': st.scr=['SET_CLOCK','SET_LIGHT','SET_CAL','SETTINGS','SET_DELAY'][st.si]; st.spr=(not st.spr) if st.si==3 else st.spr
  elif st.scr in ('SET_CLOCK','SET_LIGHT','SET_DELAY'): st.scr='SETTINGS'
  elif st.scr=='SET_CAL': st.scr='SET_CAL_F' if st.csi==0 else 'SET_CAL_L'
  elif st.scr in ('SET_CAL_F','SET_CAL_L'): st.scr='SET_CAL'
  rnd()
 page.on_keyboard_event=lambda e: tap() if e.key==' ' else None
 def hk(l,fn,bg='#3E4C5E'): return ft.Button(content=ft.Text(l,size=13,weight=ft.FontWeight.BOLD),on_click=fn,width=88,height=46,style=ft.ButtonStyle(bgcolor=bg,color='white',shape=ft.RoundedRectangleBorder(radius=6),side=ft.BorderSide(1.5,'#1C242E')))
 hdr=ft.GestureDetector(on_long_press=lambda e:(setattr(sp,'visible',not sp.visible),page.update()),content=ft.Container(bgcolor='#1E3A5F',border_radius=8,padding=8,content=ft.Row([ft.Text('ПДУ-МГ4',size=20,weight=ft.FontWeight.BOLD,color='white'),ft.Container(bgcolor='#1565C0',padding=ft.Padding.symmetric(horizontal=8,vertical=3),border_radius=5,content=ft.Text('МГ4',size=14,weight=ft.FontWeight.BOLD,color='white'))],alignment=ft.MainAxisAlignment.SPACE_BETWEEN)))
 kp=ft.Container(bgcolor='#B0B8C4',padding=10,border_radius=10,border=ft.Border.all(2,'#6E7785'),content=ft.Column([ft.Row([hk('F',b_f,'#37474F'),hk('ВКЛ',b_pwr,'#C62828'),hk('▲',b_up,'#37474F')],alignment=ft.MainAxisAlignment.SPACE_BETWEEN),ft.Row([hk('РЕЖИМ',b_mod,'#1565C0'),hk('ВВОД',b_ent,'#2E7D32'),hk('▼',b_dn,'#37474F')],alignment=ft.MainAxisAlignment.SPACE_BETWEEN)],spacing=10))
 page.add(ft.Container(width=352,bgcolor='#CED4DC',border_radius=20,border=ft.Border.all(4,'#7B8490'),padding=12,content=ft.Column([hdr,ft.Container(bgcolor='#252B33',padding=6,border_radius=8,content=lcd),sp,kp,ft.Row([ft.Text('«УДАР»',size=13,weight=ft.FontWeight.BOLD,color='#1E3A5F'),ft.Text('СКБ СТРОЙПРИБОР ЧЕЛЯБИНСК',size=10,weight=ft.FontWeight.BOLD,color='#37474F')],alignment=ft.MainAxisAlignment.SPACE_BETWEEN)],horizontal_alignment=ft.CrossAxisAlignment.CENTER,spacing=8)))
 rnd()
ft.run(main)
