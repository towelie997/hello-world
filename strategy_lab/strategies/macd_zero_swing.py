"""MACD Zero Line Crosses With Swing Points – StockCharts ChartSchool:
chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/macd-zero-line-crosses-with-swing-points

Regeln aus dem Artikel: Ein Nullkreuz von MACD UND Signallinie zeigt einen Momentumwechsel,
erzeugt aber viele Fehlsignale. Darum erst handeln, wenn der Kurs das passende Swing-Hoch
(long) bzw. Swing-Tief (short) durchbricht. Gewinne mit einem Stop knapp unter jedem neuen
Swing-Tief nachziehen; nicht stur bis zum Gegenkreuz halten.
Umsetzung / Annahmen (der Artikel nennt keine festen Zahlen):
  MACD(12, 26, 9). Long-Phase: MACD > 0 und Signallinie > 0; Short-Phase spiegelbildlich.
  Swing-Hoch/-Tief = Hoch/Tief mit je 2 niedrigeren/höheren Kerzen links und rechts,
  bekannt erst 2 Kerzen später (kein Blick in die Zukunft).
  Einstieg: erster Schluss über dem letzten bekannten Swing-Hoch in der Long-Phase
  (short: unter dem Swing-Tief), Order zur nächsten Eröffnung; ein Einstieg je Phase.
  Stop: letztes bekanntes Swing-Tief (short: -Hoch), nachgezogen bei jedem neuen, höheren
  Swing-Tief; Kurslücke über den Stop = Eröffnung. Ausstieg spätestens, wenn der MACD die
  Null in Gegenrichtung kreuzt (Schluss, Ausführung nächste Eröffnung). 1 R = Anfangsstop.
Vergleich: reines MACD-Nullkreuz als Wendesystem (ohne Swing-Filter und ohne Stop).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr, make_trade
from ._reversal import run_reversal


def _swings(h, l, k=2):
    n = len(h)
    sh = np.full(n, np.nan)   # zuletzt bekanntes Swing-Hoch zum Zeitpunkt t
    sl = np.full(n, np.nan)
    cur_h = cur_l = np.nan
    for t in range(2 * k, n):
        p = t - k
        win_h, win_l = h[p - k:p + k + 1], l[p - k:p + k + 1]
        if h[p] == win_h.max() and (win_h == h[p]).sum() == 1:
            cur_h = h[p]
        if l[p] == win_l.min() and (win_l == l[p]).sum() == 1:
            cur_l = l[p]
        sh[t], sl[t] = cur_h, cur_l
    return sh, sl


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    suffix = "" if shorts else ", nur Long"
    name = (f"Vergleich: reines MACD-Nullkreuz (1d{suffix})" if baseline
            else f"ChartSchool MACD-Nullkreuz + Swing (1d{suffix})")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 80:
            continue
        c = df.Close
        macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
        sig = macd.ewm(span=9, adjust=False).mean()
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 60)
        if baseline:
            m = macd.to_numpy()
            pm = np.roll(m, 1)
            pm[0] = np.nan
            trades += run_reversal(df, sym, name, (m > 0) & (pm <= 0), (m < 0) & (pm >= 0),
                                   first, longs=True, shorts=shorts, atr=atr(df).to_numpy())
            continue
        o, h, l, cc = (df[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
        m, s = macd.to_numpy(), sig.to_numpy()
        bull, bear = (m > 0) & (s > 0), (m < 0) & (s < 0)
        sh, sl = _swings(h, l)
        n = len(df)
        phase, used = 0, False
        t = first
        while t < n - 1:
            ph = 1 if bull[t] else (-1 if bear[t] else 0)
            if ph != phase:
                phase, used = ph, False
            side = 0
            if not used and phase == 1 and np.isfinite(sh[t]) and cc[t] > sh[t] and np.isfinite(sl[t]) and sl[t] < cc[t]:
                side = 1
            elif shorts and not used and phase == -1 and np.isfinite(sl[t]) and cc[t] < sl[t] and np.isfinite(sh[t]) and sh[t] > cc[t]:
                side = -1
            if side == 0:
                t += 1
                continue
            used = True
            e_i = t + 1
            E = o[e_i]
            stop0 = sl[t] if side == 1 else sh[t]
            if side * (E - stop0) <= 0:              # Eröffnung schon jenseits des Stops
                t += 1
                continue
            stop = stop0
            exit_i, px, why = n - 1, cc[-1], "end"
            for k in range(e_i, n):
                if side == 1 and l[k] <= stop:
                    exit_i, px, why = k, min(stop, o[k]), "stop"
                    break
                if side == -1 and h[k] >= stop:
                    exit_i, px, why = k, max(stop, o[k]), "stop"
                    break
                # Stop zum Schluss nachziehen (neues bestätigtes Swing-Tief/-Hoch)
                if side == 1 and np.isfinite(sl[k]) and sl[k] > stop:
                    stop = sl[k]
                if side == -1 and np.isfinite(sh[k]) and sh[k] < stop:
                    stop = sh[k]
                if k + 1 < n and ((side == 1 and m[k] < 0) or (side == -1 and m[k] > 0)):
                    exit_i, px, why = k + 1, o[k + 1], "signal"
                    break
            trades.append(make_trade(name, sym, "long" if side == 1 else "short",
                                     df.index[e_i], E, stop0, None, df.index[exit_i], px, why))
            t = exit_i if why != "end" else n
    return [tr for tr in trades if np.isfinite(tr.r)]
