"""Keltner Channel – Trend Based Strategy – WunderTrading, TradingView
(PUB;dc020f713d6849ad823c1abede024175, ca. 2.500 Likes),
tradingview.com/script/ezSBm5MS-Keltner-Channel-Trend-Based-Strategy/ (Pine-Code über pine-facade)

Regeln aus dem Pine-Code (Standardwerte, nur Long):
  Trend: EMA(46) > SMA(46) des Schlusskurses.
  Keltner: Mitte = SMA(81) des Schlusses, Bänder = Mitte ± 2,5 × SMA(81) der True Range.
  DMI: +DI/−DI mit Länge 19 (RMA wie ta.rma).
  Einstieg: Eröffnung innerhalb des Kanals, Schluss über dem oberen Band, +DI > −DI und
  +DI > 27, Trend aufwärts. Order zur Eröffnung der Folgekerze, keine Aufstockung.
  Gewinnmitnahme 1: 15 % der Position bei +4,5 % (Limit), Gewinnmitnahme 2: Rest bei +20 %.
  Ausstieg: Schluss unter dem unteren Band ODER Tief unter (Signal-Schluss × 0,96)
  -> strategy.close, also Verkauf zur Eröffnung der Folgekerze (kein Stop-Auftrag!).
Annahmen: Original für ETH/USDT 1h; hier Tageskerzen seit 2005, das Datumsfenster (ab 2019)
entfällt. Teilverkauf als gewichteter Ausstiegskurs (15 % / 85 %) in einem Trade. Limits
greifen ab der Einstiegskerze; Kurslücke über das Limit = Eröffnungskurs. "1 R" = Abstand
Einstieg – (Signal-Schluss × 0,96), also rund 4 %. Der "Stop" wird erst zum Schluss geprüft
und zur nächsten Eröffnung ausgeführt, Verluste können daher größer als 1 R sein.
Vergleich: gleiche Ausstiege, Einstieg nur über den Keltner-Ausbruch (ohne DMI und Trend).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import make_trade


def _rma(s, n):
    return s.ewm(alpha=1 / n, adjust=False).mean()


def signals(df, baseline=False):
    o, h, l, c = df.Open, df.High, df.Low, df.Close
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    mid = c.rolling(81).mean()
    rng = tr.rolling(81).mean()
    upper, lower = mid + 2.5 * rng, mid - 2.5 * rng
    entry = (o > lower) & (o < upper) & (c > upper)
    if not baseline:
        up, down = h.diff(), -l.diff()
        trr = _rma(tr, 19)
        plus = (100 * _rma(up.where((up > down) & (up > 0), 0.0), 19) / trr).ffill()
        minus = (100 * _rma(down.where((down > up) & (down > 0), 0.0), 19) / trr).ffill()
        ut = c.ewm(span=46, adjust=False).mean() > c.rolling(46).mean()
        entry = entry & (plus > minus) & (plus > 27) & ut
    return entry.fillna(False).to_numpy(), lower.to_numpy()


def run(symbols, start="2005-01-01", baseline=False):
    name = ("Vergleich: nur Keltner-Ausbruch (1d)" if baseline
            else "WunderTrading Keltner + DMI (1d)")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 120:
            continue
        ent, lower = signals(df, baseline)
        o, h, l, c = (df[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 90)
        t = first
        n = len(df)
        while t < n - 1:
            if not ent[t]:
                t += 1
                continue
            e_i = t + 1
            E = o[e_i]
            sl = c[t] * 0.96                       # valuewhen(entry_long, close) * (1 - 4 %)
            tp1, tp2 = E * 1.045, E * 1.20
            p1 = None
            exit_i, px, why = n - 1, c[-1], "end"
            for k in range(e_i, n):
                if p1 is None and h[k] >= tp1:
                    p1 = max(tp1, o[k]) if k > e_i else tp1
                if h[k] >= tp2:
                    exit_i, px, why = k, (max(tp2, o[k]) if k > e_i else tp2), "target"
                    break
                if k > t and ent[k]:
                    sl = c[k] * 0.96                 # valuewhen aktualisiert sich weiter
                if (c[k] < lower[k] or l[k] < sl) and k + 1 < n:
                    exit_i, px, why = k + 1, o[k + 1], "signal"
                    break
            blended = 0.15 * p1 + 0.85 * px if p1 is not None else px
            stop = c[t] * 0.96
            if E > stop:
                trades.append(make_trade(name, sym, "long", df.index[e_i], E, stop, tp2,
                                         df.index[exit_i], blended, why))
            t = exit_i if why != "end" else n
    return [tr for tr in trades if np.isfinite(tr.r)]
