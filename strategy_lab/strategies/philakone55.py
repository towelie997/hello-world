"""Philakone 55 EMA Swing Trading Strategy – prosum_solutions, TradingView
(PUB;MnuNAKzl8CM98whU9yxBM0utz322GoxC, ca. 4.200 Likes),
tradingview.com/script/tOKp5kg4-Philakone-55-EMA-Swing-Trading-Strategy/ (Pine-Code über pine-facade)

Regeln aus dem Pine-Code (EMA-Modus, Standard):
  Kauf:    EMA21 kreuzt EMA55 nach oben (ta.cross UND EMA21 > EMA55) UND EMA8 > EMA13
  Verkauf: EMA21 kreuzt EMA55 nach unten UND EMA8 < EMA13
Annahmen: Das Skript ist ein Indikator (nur Buy/Sell-Markierungen). Ausführung als
Wendesystem: Signal zum Schluss, Order zur nächsten Eröffnung; ein Kreuz, bei dem der
8/13-Filter nicht passt, wird ausgelassen (Position bleibt). KEIN Stop-Loss, kein Ziel;
"1 R" = 1 ATR(14). Tageskerzen seit 2005.
Vergleich: jedes EMA21/55-Kreuz ohne den EMA8/13-Filter.
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr
from ._reversal import run_reversal


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    suffix = "" if shorts else ", nur Long"
    name = (f"Vergleich: jedes EMA21/55-Kreuz (1d{suffix})" if baseline
            else f"Philakone 55 EMA (1d{suffix})")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 120:
            continue
        e = {n: df.Close.ewm(span=n, adjust=False).mean().to_numpy() for n in (8, 13, 21, 55)}
        d = e[21] - e[55]
        prev = np.roll(d, 1)
        prev[0] = np.nan
        up = (d > 0) & (prev <= 0)
        dn = (d < 0) & (prev >= 0)
        if not baseline:
            up &= e[8] > e[13]
            dn &= e[8] < e[13]
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 60)
        trades += run_reversal(df, sym, name, up, dn, first, longs=True, shorts=shorts,
                               atr=atr(df).to_numpy())
    return trades
