"""Faber's Sector Rotation Trading Strategy – StockCharts ChartSchool (nach Mebane Faber,
"Relative Strength Strategies for Investing"):
chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/fabers-sector-rotation-trading-strategy

Regeln aus dem Artikel (Monatsdaten, nur Long):
  Markt-Filter: S&P 500 (SPY) über seinem 10-Monats-SMA (Monatsschluss), sonst alles verkaufen.
  Kauf: die 3 Sektoren mit dem höchsten 3-Monats-Rate-of-Change, gleich gewichtet.
  Monatlich neu gewichten: Sektoren, die aus den Top 3 fallen, verkaufen, neue kaufen.
Annahmen: Sektoren = die 9 ursprünglichen Sector SPDRs (XLB, XLE, XLF, XLI, XLK, XLP, XLU,
XLV, XLY), da Faber Sektordaten nutzte und der Artikel die SPDRs nennt. Handel zum letzten
Schlusskurs des Monats (wie Slope Performance). KEIN Stop-Loss. "1 R" = 1 ATR(14) beim
Einstieg (nur Rechengröße). Jeder Haltezeitraum eines Sektors ist ein Trade.
Eigenes Universum (Sektor-ETFs) – nicht im großen Test mit 200 Einzelwerten.
Vergleich: alle 9 Sektoren halten, solange der SPY-Filter positiv ist (ohne Ranking).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr, make_trade

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def month_end(idx):
    g = idx.to_period("M")
    return idx[~g.duplicated(keep="last")]


def run(symbols=SECTORS, start="2005-01-01", baseline=False, top=3):
    name = ("Vergleich: alle Sektoren mit SPY-Filter (1M)" if baseline
            else "Faber Sektor-Rotation Top 3 (1M)")
    spy = data.load("SPY", "1d", "max")
    me = month_end(spy.index)
    if me[-1].to_period("M") == pd.Timestamp.today().to_period("M"):
        me = me[:-1]
    spm = spy.Close.loc[me]
    ok = spm > spm.rolling(10).mean()
    dfs = {s: data.load(s, "1d", "max") for s in symbols}
    closes = pd.DataFrame({s: d.Close.reindex(me, method="ffill") for s, d in dfs.items()})
    roc = closes / closes.shift(3) - 1
    held, trades = {}, []
    for t in me[me >= pd.Timestamp(start)]:
        if ok.loc[t] and roc.loc[t].notna().sum() >= top:
            want = set(roc.loc[t].dropna().index) if baseline else set(
                roc.loc[t].dropna().sort_values(ascending=False).index[:top])
        else:
            want = set()
        for s in list(held):
            if s not in want:
                t_in = held.pop(s)
                e = closes.at[t_in, s]
                a = float(atr(dfs[s]).reindex([t_in], method="ffill").iloc[0])
                trades.append(make_trade(name, s, "long", t_in, e, e - a, None, t,
                                         closes.at[t, s], "signal"))
        for s in want:
            held.setdefault(s, t)
    t = me[-1]
    for s, t_in in held.items():
        e = closes.at[t_in, s]
        a = float(atr(dfs[s]).reindex([t_in], method="ffill").iloc[0])
        trades.append(make_trade(name, s, "long", t_in, e, e - a, None, t, closes.at[t, s], "end"))
    return [tr for tr in trades if np.isfinite(tr.r)]
