# Daily BTC Wyckoff chart. Usage: python3 draw_daily.py <data_dir> <out.png>
# Scenario points / levels below are edited by the daily analysis when structure changes.
import sys, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
from datetime import datetime as D, timedelta as T
d=pd.read_csv(sys.argv[1]+'/btc_1h_binance_futures.csv.gz',parse_dates=['time_utc']).set_index('time_utc')
h=d.resample('4h').agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()['2026-11-26':]
bg='#111418'; fg='#d0d4da'
fig,(ax,av,ac)=plt.subplots(3,1,figsize=(16,11),gridspec_kw={'height_ratios':[4,1,1.3]},sharex=True,facecolor=bg)
for a in (ax,av,ac):
    a.set_facecolor(bg); a.tick_params(colors=fg); [s.set_color('#333') for s in a.spines.values()]; a.grid(color='#222',lw=.6)
w=T(hours=3)
for t,r in h.iterrows():
    c='#26a69a' if r.close>=r.open else '#ef5350'
    ax.vlines(t,r.low,r.high,color=c,lw=.8)
    ax.bar(t,abs(r.close-r.open) or 15,bottom=min(r.open,r.close),width=w,color=c,align='center')
    av.bar(t,r.volume,width=w,color=c,alpha=.7)
# range
x0,x1=D(2026,12,5),D(2027,2,5)
ax.fill_between([x0,D(2027,1,30)],40797,51104,color='#3a6ea5',alpha=.07)
ax.hlines([40797,51104],x0,D(2027,1,30),color='#5b8bd0',lw=1.2,ls='-')
ax.hlines(45950,x0,D(2027,1,30),color='#888',lw=.8,ls=':')
ax.text(D(2027,1,30),45650,'середина ~45.95k',color='#aaa',va='center',fontsize=8)
# user levels
for lv,col in [(48294,'#4f7cff'),(46443,'#ef5350'),(45879,'#ffffff'),(44338,'#4f7cff'),(42440,'#4f7cff')]:
    ax.hlines(lv,D(2026,12,6),D(2027,1,30),color=col,lw=.7,alpha=.55)
    ax.text(D(2027,1,30),lv,f' {lv:,}'.replace(',',' '),color=col,va='center',fontsize=8)
# events
ev=[(D(2026,12,5,12),40797,'SC\n40 797\n(объём max)','b'),
    (D(2026,12,9,16),51104,'AR\n51 104','t'),
    (D(2026,12,13,4),48723,'ST в зоне AR\n48 723','t'),
    (D(2026,12,16,16),42489,'ST\n42 489\n(объём в 3.3× ниже SC)','b'),
    (D(2026,12,19,16),47800,'19.12 ~47.8k\nS + X2+ (OKX)','t')]
for t,p,s,pos in ev:
    ax.annotate(s,(t,p),xytext=(0,-42 if pos=='b' else 30),textcoords='offset points',ha='center',color='#ffd54f',fontsize=9,
                arrowprops=dict(arrowstyle='-',color='#ffd54f',lw=.8))
# scenario: test of range top
st=D(2026,12,18,20),45716
top=[st,(D(2026,12,19,16),47800),(D(2026,12,21,8),46100),(D(2026,12,23,12),48600),(D(2026,12,24,16),47600),(D(2026,12,26,12),50600),
     (D(2026,12,30),46800),(D(2027,1,3),48200),(D(2027,1,8),44300),(D(2027,1,12),46500),(D(2027,1,16),43400)]
sos=[(D(2026,12,26,12),50600),(D(2026,12,28),49300),(D(2026,12,31),52300),(D(2027,1,3),50700),(D(2027,1,9),56000)]
main=[st,(D(2026,12,19,16),47800),(D(2026,12,22),45000),(D(2026,12,26),47500),(D(2026,12,31),43900),
      (D(2027,1,4),46800),(D(2027,1,8),40600),(D(2027,1,11),44500),(D(2027,1,15),43200),(D(2027,1,22),51500),(D(2027,1,26),49000),(D(2027,2,3),55500)]
ax.plot(*zip(*main),ls='-',color='#ffeb3b',lw=3.2,label='ОСНОВНОЙ: откат к 45k → фаза B → Spring ~40.6k → SOS (~50%)',zorder=5)
for t,p,lab,va in [(D(2027,1,8),40600,'Spring','top'),(D(2027,1,15),43200,'LPS','top'),(D(2027,1,22),51500,'SOS','bottom'),(D(2027,1,26),49000,'BU','top')]:
    ax.text(t,p+(-250 if va=='top' else 250),lab,color='#ffeb3b',fontsize=10,fontweight='bold',ha='center',va=va)
fail=[(D(2026,12,31),43900),(D(2027,1,8),40000),(D(2027,1,14),38000)]
ax.plot(*zip(*fail),ls=':',color='#ef5350',lw=1.2,label='Слом: закрытия ниже 40.8k → 38k')
ax.plot(*zip(*top),ls='--',color='#ffa726',lw=1.2,alpha=.8,label='Тест верха 49.5–51k и продажа (~50% после закрепа выше 48.3k)')
ax.plot(*zip(*sos),ls='--',color='#66bb6a',lw=1.1,alpha=.8,label='Тест переходит в SOS: закрытия выше 51.1k')
ax.fill_between([D(2026,12,24),D(2026,12,29)],49500,51104,color='#ef5350',alpha=.15)
ax.text(D(2026,12,26,12),51450,'зона шорта 49.5–51.1k\n(S / X2+, толпа в лонгах)',color='#ef9a9a',fontsize=8,ha='center')
ax.text(D(2026,12,23,12),48900,'триггер:\n4h выше 48.3k',color='#ffcc80',fontsize=8,ha='center')
ax.text(D(2026,12,25),37200,'25.12 экспирация опционов',color='#999',fontsize=8,ha='center'); ax.axvline(D(2026,12,25),color='#555',lw=.6,ls=':')
ax.text(D(2027,1,9),56300,'SOS → BU',color='#a5d6a7',fontsize=8,ha='center')


# volume profile of the range (1h Binance, 05.12 12:00 - 18.12)
import numpy as np
r=d['2026-12-05 12:00':]
bins=np.arange(40500,51500,250); vp=np.zeros(len(bins)-1)
for _,q in r.iterrows():
    m=(bins[1:]>q.low)&(bins[:-1]<q.high); n=m.sum()
    if n: vp[m]+=q.volume/n
poc=int(np.argmax(vp)); order=np.argsort(vp)[::-1]; acc=0; va=[]
for i in order:
    va.append(i); acc+=vp[i]
    if acc>=0.7*vp.sum(): break
vah=bins[max(va)+1]; val=bins[min(va)]
x0p=md.date2num(D(2026,11,26)); span=md.date2num(D(2026,12,4,12))-x0p
for i,v in enumerate(vp):
    c='#ffb74d' if i==poc else ('#5c8fd6' if i in va else '#3d4a5c')
    ax.barh(bins[i]+125,v/vp.max()*span,height=230,left=x0p,color=c,alpha=.75,zorder=1)
pm=bins[poc]+125
ax.hlines(pm,D(2026,11,26),D(2027,1,30),color='#ffb74d',lw=1,ls='-.',alpha=.8)
ax.text(D(2027,1,30),pm,f' POC ~{int(pm):,}'.replace(',',' '),color='#ffb74d',va='center',fontsize=8)
ax.hlines([vah,val],D(2026,11,26),D(2026,12,5),color='#5c8fd6',lw=.8,ls=':')
ax.text(D(2026,11,26,6),vah+150,f'VAH {int(vah):,}'.replace(',',' '),color='#90b4e8',fontsize=8)
ax.text(D(2026,11,26,6),val-450,f'VAL {int(val):,}'.replace(',',' '),color='#90b4e8',fontsize=8)
ax.text(D(2026,11,26,6),51700,'Профиль объёма\nдиапазона 05–18.12',color='#ccc',fontsize=8)

# phases
for a_,b_,s in [(D(2026,12,3),D(2026,12,16,20),'Фаза A'),(D(2026,12,16,20),D(2027,1,7),'Фаза B'),(D(2027,1,7),D(2027,1,16),'C'),(D(2027,1,16),D(2027,1,27),'D'),(D(2027,1,27),D(2027,2,6),'E')]:
    ax.axvline(a_,color='#444',lw=.6,ls='--'); ax.text(a_+(b_-a_)/2,58500,s,color='#bbb',ha='center',fontsize=10)
ax.set_ylim(36500,60500); ax.set_xlim(D(2026,11,26),D(2027,2,6))
ax.legend(loc='upper left',bbox_to_anchor=(0.30,0.88),facecolor=bg,edgecolor='#333',labelcolor=fg,fontsize=9)
ax.set_title('BTCUSDT 4h (Binance futures, свечи до '+(d.index[-1]).strftime('%d.%m %H:%M')+' UTC) — Вайкофф: диапазон накопления, основной сценарий + альтернативы, даты приблизительные',color=fg,fontsize=11)
av.set_ylabel('объём, BTC',color=fg,fontsize=8)
c=pd.read_csv(sys.argv[1]+'/crowd_1h.csv',parse_dates=['time_utc']).set_index('time_utc')
c4=c.resample('4h').last().dropna()['2026-11-26':]
cols=['#e5484d' if v>0 else '#30a46c' for v in c4.btc_z]
ac.bar(c4.index+T(hours=2),c4.btc_z,width=T(hours=3.2),color=cols,alpha=.85,label='BTC (Bitfinex L/S, z 30д)')
ac.plot(c4.index+T(hours=2),c4.market_z,color='#f5d90a',lw=1.6,label='рынок, 12 монет')
ac.axhline(0,color='#888',lw=.8); [ac.axhline(y,color='#666',lw=.6,ls='--') for y in (.25,-.25)]
ac.set_ylim(-3,2.5); ac.set_ylabel('Сила толпы',color=fg,fontsize=8)
ac.text(D(2026,12,21),2.05,'выше 0 = толпа в лонгах → медвежий сигнал (шорт)',color='#e5484d',fontsize=9)
ac.text(D(2026,12,21),-2.7,'ниже 0 = толпа в шортах → бычий сигнал (лонг)',color='#30a46c',fontsize=9)
lt=c4.index[-1]; ac.annotate(f'сейчас BTC {c4.btc_z.iloc[-1]:+.2f} / рынок {c4.market_z.iloc[-1]:+.2f}',(lt+T(hours=2),c4.btc_z.iloc[-1]),xytext=(D(2026,12,27),1.1),color=fg,fontsize=9,arrowprops=dict(arrowstyle='->',color='#999'))
ac.legend(loc='lower left',facecolor=bg,edgecolor='#333',labelcolor=fg,fontsize=8)
ac.xaxis.set_major_formatter(md.DateFormatter('%d.%m'))
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=110,facecolor=bg)
