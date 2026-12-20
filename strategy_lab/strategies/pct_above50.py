"""Percent Above 50-day SMA – StockCharts ChartSchool:
chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/percent-above-50-day-sma

Regeln aus dem Artikel (Breite $SPXA50R = Anteil der S&P-500-Werte über ihrer SMA50):
  Grundton: EMA150 der Breite kreuzt über 52,5 -> bullisch (bis sie unter 47,5 fällt);
            kreuzt unter 47,5 -> bärisch (bis sie über 52,5 steigt).
  Bullisches Signal: Ton bullisch, EMA5 der Breite fällt unter 40 (Rücksetzer) und steigt
            danach wieder über 50.
  Bärisches Signal: Ton bärisch, EMA5 steigt über 60 (Erholung) und fällt danach unter 50.
Annahmen:
  - Breite selbst berechnet aus den 160 S&P-500-Werten der großen Liste (universe.py,
    heutige Mitglieder -> Survivorship-Bias; nur Werte mit Daten am jeweiligen Tag).
  - Gehandelt werden SPY, QQQ, IWM und DIA: Long beim bullischen, Short beim bärischen
    Signal, Ausführung zur nächsten Eröffnung. Der Artikel nennt keinen Ausstieg: gehalten
    bis zum Gegensignal oder bis der Grundton wechselt. KEIN Stop-Loss; 1 R = 1 ATR(14).
Vergleich: nur der Grundton (Long bei bullisch, Short bei bärisch), ohne Rücksetzer-Timing.
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr, make_trade
from ..universe import SP500_160

INDEX = ["SPY", "QQQ", "IWM", "DIA"]
_breadth = None


def breadth():
    global _breadth
    if _breadth is None:
        above, valid = [], []
        for sym in SP500_160:
            try:
                df = data.load(sym, "1d", "max")
            except Exception:
                continue
            if len(df) < 60:
                continue
            c = df.Close.copy()
            c.index = c.index.tz_localize(None).normalize() if c.index.tz else c.index.normalize()
            sma = c.rolling(50).mean()
            above.append((c > sma).astype(float).where(sma.notna()).rename(sym))
        a = pd.concat(above, axis=1).sort_index()
        cnt = a.notna().sum(axis=1)
        _breadth = (a.sum(axis=1) / cnt.where(cnt >= 30) * 100)
    return _breadth


def states(b):
    long_ema = b.ewm(span=150, adjust=False).mean().to_numpy()
    short_ema = b.ewm(span=5, adjust=False).mean().to_numpy()
    n = len(b)
    tone = np.zeros(n, int)
    bull_sig, bear_sig = np.zeros(n, bool), np.zeros(n, bool)
    cur, armed_l, armed_s = 0, False, False
    for i in range(150, n):                       # EMA150 erst nach 150 Tagen aussagekräftig
        new = 1 if long_ema[i] > 52.5 else -1 if long_ema[i] < 47.5 else cur
        if new != cur:
            armed_l = armed_s = False
        cur = tone[i] = new
        if cur == 1:
            if short_ema[i] < 40:
                armed_l = True
            elif armed_l and short_ema[i] > 50:
                bull_sig[i], armed_l = True, False
        elif cur == -1:
            if short_ema[i] > 60:
                armed_s = True
            elif armed_s and short_ema[i] < 50:
                bear_sig[i], armed_s = True, False
    return tone, bull_sig, bear_sig


def run(symbols=INDEX, start="2005-01-01", baseline=False):
    name = ("Vergleich: nur Breiten-Grundton (1d)" if baseline
            else "ChartSchool % über SMA50 – Rücksetzer (1d)")
    b = breadth().dropna()
    tone, bs, ss = states(b)
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        idx = df.index.tz_localize(None).normalize() if df.index.tz else df.index.normalize()
        al = lambda x: pd.Series(x, b.index).reindex(idx)
        tn = al(tone).ffill().fillna(0).to_numpy()
        bsig = al(bs).fillna(False).to_numpy(bool)
        ssig = al(ss).fillna(False).to_numpy(bool)
        o, c, a = df.Open.to_numpy(), df.Close.to_numpy(), atr(df).to_numpy()
        first = max(int(np.searchsorted(idx, pd.Timestamp(start))), 20)
        pos, entry, risk, t_in = 0, 0.0, 0.0, None

        def close(t, px, why):
            trades.append(make_trade(name, sym, "long" if pos == 1 else "short", df.index[t_in],
                                     entry, entry - pos * risk, None, df.index[t], px, why))

        for t in range(first, len(df) - 1):
            want = int(tn[t]) if baseline else (1 if bsig[t] else -1 if ssig[t] else None)
            if pos != 0 and (tn[t] == -pos or (want is not None and want != pos)):
                close(t + 1, o[t + 1], "signal")
                pos = 0
            if want in (1, -1) and pos == 0 and np.isfinite(a[t]):
                pos, entry, risk, t_in = want, o[t + 1], float(a[t]), t + 1
        if pos != 0:
            close(len(df) - 1, c[-1], "end")
    return [tr for tr in trades if np.isfinite(tr.r)]
