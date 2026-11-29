"""The 'Last' Stochastic Technique – StockCharts ChartSchool, nach "The Encyclopedia of
Technical Market Indicators":
chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/the-last-stochastic-technique

Regeln aus dem Artikel:
  Fast Stochastic %K(39) (ungeglättet).
  Kauf, wenn %K über 50 kreuzt UND der Schluss über dem höchsten Schluss der Vorwoche liegt.
  Verkauf, wenn %K unter 50 kreuzt UND der Schluss unter dem tiefsten Schluss der Vorwoche liegt.
Annahmen: "Vorwoche" = die 5 Handelstage vor heute. Kauf/Verkauf drehen die Position
(Long <-> Short), Ausführung zur Eröffnung der Folgekerze. Die OBV-Bestätigung ist eine
optionale Ergänzung und wird nicht genutzt. KEIN Stop-Loss. "1 R" = 1 ATR(14).
Tageskerzen seit 2005.
Vergleich: nur %K(39) kreuzt 50 (ohne Wochenhoch/-tief-Bedingung).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr
from ._reversal import run_reversal


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    trades = []
    suffix = "" if shorts else ", nur Long"
    name = f"Vergleich: Stochastik(39) kreuzt 50 (1d{suffix})" if baseline else (
        f"ChartSchool Last Stochastic (1d{suffix})")
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 60:
            continue
        c = df.Close
        k = 100 * (c - df.Low.rolling(39).min()) / (df.High.rolling(39).max() - df.Low.rolling(39).min())
        up = (k > 50) & (k.shift() <= 50)
        dn = (k < 50) & (k.shift() >= 50)
        if not baseline:
            up &= c > c.shift().rolling(5).max()
            dn &= c < c.shift().rolling(5).min()
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 45)
        trades += run_reversal(df, sym, name, up.to_numpy(), dn.to_numpy(), first,
                               longs=True, shorts=shorts, atr=atr(df).to_numpy())
    return trades
