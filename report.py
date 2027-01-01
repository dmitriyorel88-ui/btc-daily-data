"""Ранковий пост «Аналітика сили натовпу» (9:00 Київ, 1г ТФ) — українською, без правил стратегії.
Висновок по натовпу — з урахуванням денного тренду кожної монети (SMA50):
нижче SMA50: натовп у лонгах = ведмежий фон, у шортах = нейтрально;
вище SMA50: натовп у шортах = бичачий фон, у лонгах = нейтрально.
Події: вичищення натовпу (z за 72г з ≥ +0.8 до ≤ +0.1), капітуляція лонгів (новий нижчий лоу, натовп на ньому нижчий на 0.25+)."""
import numpy as np
import pandas as pd

import texts as X
from strategy import COINS, nearest_liquidity

ZONE = lambda y: ('перевантаження шортами' if y < -0.25 else 'перевантаження лонгами' if y > 0.25 else 'норма') if y == y else 'немає даних'
FL_HI, FL_LO, FL_H = 0.8, 0.1, 72      # вичищення: z за 72г з ≥ +0.8 до ≤ +0.1
CAP_DZ, CAP_H = 0.25, 72               # капітуляція: натовп на новому лоу нижчий на 0.25+, лоу не старший за 72г


def price_oi(dp, doi):
    if doi is None: return "OI: немає даних за 24г"
    if dp >= 0 and doi >= 0: v = "відкривають нові лонги"
    elif dp >= 0 > doi: v = "шортисти закриваються (шорт-сквіз)"
    elif dp < 0 <= doi: v = "відкривають нові шорти"
    else: v = "лонги закриваються / ліквідуються"
    return f"OI {X.pct(doi)} → {v}"


def at(series, t):
    try: return float(series.asof(t))
    except Exception: return float('nan')


def wave_ua(S, i):
    P = [p for p in S.piv if p[3] <= i]
    if len(P) < 3: return 'немає даних'
    last = [w for w in S.waves if w['i'] <= i]
    if last and i - last[-1]['i'] <= 72:
        w = last[-1]; return f"третя хвиля {'вгору' if w['s'] == 1 else 'вниз'} (пробій {X.n(w['p1'])})"
    p2 = P[-1]
    return f"після розвороту {'вниз' if p2[2] == 1 else 'вгору'} від {X.n(p2[1])}"


def sma50(d):
    """(сторона, SMA50): останнє закрите денне закриття (UTC) проти SMA50 денних закриттів. None, якщо історії мало."""
    try:
        dl = pd.Series(d.c.values, index=pd.DatetimeIndex(d.t)).resample('1D').last().dropna().iloc[:-1]
        sm = dl.rolling(50).mean()
        if len(dl) < 50 or sm.iloc[-1] != sm.iloc[-1]: return None, None
        return (1 if dl.iloc[-1] > sm.iloc[-1] else -1), float(sm.iloc[-1])
    except Exception:
        return None, None


def side_of(d, i):
    s, v = sma50(d)
    if s is None:
        tr = d.TR.values[i]; s = 1 if tr > 0 else -1 if tr < 0 else 0
    return s, v


def verdict(z, s):
    if z != z: return 'немає даних'
    if s < 0: return 'ведмежий фон' if z > 0.25 else 'нейтрально'
    if s > 0: return 'бичачий фон' if z < -0.25 else 'нейтрально'
    return 'нейтрально'


def sg(z):
    return f"{z:+.2f}" if z == z else '—'


def who(z):
    return 'лонги' if z > 0.25 else 'шорти' if z < -0.25 else 'баланс'


def arrow(Y, i):
    if Y is None or i < 24 or Y[i] != Y[i] or Y[i - 24] != Y[i - 24]: return ''
    dz = Y[i] - Y[i - 24]
    return '↗' if dz > 0.1 else '↘' if dz < -0.1 else '→'


def flush(Y, i):
    """'done' — вичищення відбулось, 'run' — у процесі, None — немає."""
    if Y is None or i < 8: return None
    w = Y[max(0, i - FL_H):i + 1]; w = w[w == w]
    if not len(w) or np.max(w) < FL_HI or Y[i] != Y[i]: return None
    if Y[i] <= FL_LO: return 'done'
    if Y[i] < FL_HI and Y[i] < np.max(w) - 0.3 and Y[i] < Y[i - 8]: return 'run'
    return None


def capitulation(S, Y, i):
    """'cap' — капітуляція лонгів (бичачий), 'add' — лонги добирають на падінні (ведмежий тиск ~3 дні), None."""
    if Y is None: return None
    lows = [p for p in S.piv if p[2] == -1 and p[3] <= i]
    if len(lows) < 2: return None
    a, b = lows[-2], lows[-1]
    if b[1] >= a[1] or i - b[0] > CAP_H: return None
    za, zb = Y[a[0]], Y[b[0]]
    if za != za or zb != zb: return None
    if zb <= za - CAP_DZ: return 'cap'
    if zb > za: return 'add'
    return None


def yser(d):
    return d['Y'].values.astype(float) if 'Y' in d else None


EV_UA = {'done': '🧹 вичищення натовпу', 'run': '🧹 вичищення в процесі',
         'cap': '💥 капітуляція лонгів', 'add': '⚠️ лонги добирають на падінні'}


def morning_post(bot):
    now = pd.Timestamp.now(tz="UTC"); yl = bot.yellow.dropna(); t0 = yl.index[-1]
    y0, y8, y24 = at(yl, t0), at(yl, t0 - pd.Timedelta(hours=8)), at(yl, t0 - pd.Timedelta(hours=24))
    trend = 'зростає (натовп добирає лонги)' if y0 - y24 > 0.1 else 'падає (натовп добирає шорти)' if y0 - y24 < -0.1 else 'майже без змін'
    b = bot.S['BTC'].d; bi = len(b) - 1
    bs, bsma = side_of(b, bi)
    reg = (f"BTC {'вище' if bs > 0 else 'нижче'} денної SMA50" + (f" ~{X.n(bsma)}" if bsma else "")) if bs else "тренд BTC не визначений"
    out = [f"🧭 <b>Аналітика сили натовпу · {X.kt(now, '%d.%m.%Y')}</b> (1г)", ""]

    # по монетах — рахуємо заздалегідь, щоб винести події в «Головне»
    rows, events = [], []
    for c in COINS:
        S = bot.S[c]; d = S.d; i = len(d) - 1; i24 = max(0, i - 24)
        dp = d.c.values[i] / d.c.values[i24] - 1
        Y = yser(d)
        z = bot.Z[c] if c in bot.Z else None
        zb = at(z, t0) if z is not None else (Y[i] if Y is not None else float('nan'))
        oi = bot.st['oi'].get(c, {}); oik = sorted(oi)
        doi = None
        if len(oik) >= 2:
            old = [k for k in oik if pd.Timestamp(k) <= pd.Timestamp(oik[-1]) - pd.Timedelta(hours=23)]
            if old and oi[old[-1]] > 0: doi = oi[oik[-1]] / oi[old[-1]] - 1
        s, _ = side_of(d, i); er = d.ER.values[i]
        dn, up = nearest_liquidity(d, S.pl, S.ph, i)
        ev = [e for e in (flush(Y, i), capitulation(S, Y, i)) if e]
        events += [(c, e) for e in ev]
        r = [f"<b>{c}</b> {X.n(d.c.values[i])} ({X.pct(dp)} за 24г)"]
        if zb == zb:
            r.append(f"• Натовп {sg(zb)} {arrow(Y, i)} {who(zb)} · {'вище' if s > 0 else 'нижче' if s < 0 else '—'} SMA50 → <b>{verdict(zb, s)}</b>"
                     + (" · " + ", ".join(EV_UA[e] for e in ev) if ev else ""))
        else:
            r.append("• Натовп: немає даних")
        r.append(f"• {price_oi(dp, doi)}")
        r.append(f"• Ринок: {'боковик' if er <= 0.13 else 'спрямований'}; хвилі 1г: {wave_ua(S, i)}")
        r.append(f"• Ліквідність: знизу {X.n(dn) if dn else '—'}, зверху {X.n(up) if up else '—'}")
        rows.append(r)

    # головне — за правилом тренду
    if bs < 0 and y0 > 0.25:
        main = f"Натовп у лонгах ({sg(y0)}), {reg} — ведмежий фон: лонги — паливо для проливу."
    elif bs < 0 and y0 < -0.25:
        main = f"Натовп у шортах ({sg(y0)}), але {reg} — у низхідному тренді це не бичачий сигнал, фон нейтральний."
    elif bs > 0 and y0 < -0.25:
        main = f"Натовп у шортах ({sg(y0)}), {reg} — бичачий фон: шорти — паливо для росту."
    elif bs > 0 and y0 > 0.25:
        main = f"Натовп у лонгах ({sg(y0)}), але {reg} — у висхідному тренді це не ведмежий сигнал, фон нейтральний."
    else:
        main = f"Перекіс натовпу в нормі ({sg(y0)}), {reg} — явного перевантаження немає."
    out += ["<b>Головне за 24 години:</b> " + main + f" За добу лінія {trend}.", ""]
    out += ["<b>Сила натовпу</b> (перекіс маржинальних позицій, вище 0 — лонги, нижче 0 — шорти)",
            f"• ринок зараз {sg(y0)} · 8г тому {sg(y8)} · 24г тому {sg(y24)} — зона: {ZONE(y0)}"]
    if events:
        out.append("• Події: " + "; ".join(f"{c} — {EV_UA[e]}" for c, e in events))
    else:
        out.append("• Вичищень натовпу і капітуляцій лонгів немає")
    out += ["", "<b>По монетах:</b>"]
    for r in rows: out += r

    bdn, bup = nearest_liquidity(b, bot.S['BTC'].pl, bot.S['BTC'].ph, bi)
    none = '(рівнів поруч немає)'
    out += ["", "<b>Що це означає — сценарії на день (BTC):</b>"]
    if bs > 0:
        out.append(f"• Основний: тренд вгору зберігається{'; натовп у шортах — паливо для росту' if y0 < -0.25 else ''}. Ціль — зняття ліквідності зверху {X.n(bup) if bup else none}.")
        out.append(f"• Альтернативний: відкат до ліквідності знизу {X.n(bdn) if bdn else none}.")
    else:
        out.append(f"• Основний: тренд вниз зберігається{'; натовп у лонгах — паливо для проливу' if y0 > 0.25 else ''}. Ціль — зняття ліквідності знизу {X.n(bdn) if bdn else none}.")
        out.append(f"• Альтернативний: відскок до ліквідності зверху {X.n(bup) if bup else none}.")
    out.append("• Картина зламається: закриття дня BTC по інший бік SMA50 або розворот перекосу натовпу.")

    eq, _ = bot.equity(); peak = bot.st['peak'] or eq
    out += ["", "<b>Бот:</b>"]
    if bot.E.pos:
        for p in bot.E.pos.values():
            last = bot.S[p['coin']].d.c.values[-1]
            out.append(f"• {X.tag(p['id'])} {p['coin']} {X.DIR_UA[p['s']]} від {X.n(p['av'])}: {X.pct(p['s'] * (last / p['av'] - 1))}, стоп {X.n(p['stop'])}" +
                       ("" if p['took'] else f", ціль 1 {X.n(p['tp_px'])}"))
        out.append(f"• Відкритий ризик: {X.pct(bot.open_risk() / max(eq, 1e-9), 1, False)} балансу")
    else:
        out.append("• Відкритих позицій немає")
    for w in bot.E.waiters:
        out.append(f"• Стежимо за повторним входом за {X.tag(w['parent'])}")
    cl = pd.DataFrame(bot.st['closed'])
    def res(h):
        if cl.empty: return 0.0
        g = cl[pd.to_datetime(cl.t, utc=True) >= now - pd.Timedelta(hours=h)]; return g.usdt.sum()
    out.append(f"• Баланс {X.n(eq, 2)} USDT · доба {X.n(res(24), 2)} · тиждень {X.n(res(168), 2)} · місяць {X.n(res(720), 2)} USDT · просідання від піку {X.pct(max(0.0, 1 - eq / peak) if peak else 0, 1, False)}")
    d0, st0, pr = bot.start_line(eq)
    out.append(f"• Від старту ({d0}): <b>{X.pct(pr, 1)}</b>")
    if now.tz_convert(X.KYIV).weekday() == 0 and not cl.empty:
        g = cl[pd.to_datetime(cl.t, utc=True) >= now - pd.Timedelta(days=7)]
        if len(g):
            out += ["", "<b>Тиждень:</b>"] + [f"• {X.tag(r.id)} {X.WHY_UA.get(r.w, '🔄 сигнал на вихід')}: {X.pct(r.pct / 100, 2)} балансу ({X.n(r.R, 2)}R)" for r in g.itertuples()]
    out += ["", "<i>Не є інвестиційною рекомендацією.</i>"]
    return "\n".join(out)
