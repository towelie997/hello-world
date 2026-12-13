"""Trend Quantification and Asset Allocation – StockCharts ChartSchool:
chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/trend-quantification-and-asset-allocation

Regeln aus dem Artikel (nur Long, Tageskerzen):
  Vier PPO(50, k, 1) mit k = 125, 150, 175, 200: PPO > 0, wenn EMA50 über EMA k liegt.
  "Asset Allocation": Jeder PPO steht für ein Viertel des Kapitals. Dreht ein PPO ins Plus,
  wird ein Viertel investiert; dreht er ins Minus, wird dieses Viertel verkauft. 100 % bei
  vier positiven PPOs, 0 % bei vier negativen.
Annahmen: Jedes Viertel ist ein eigener Trade (gleich gewichtet, in R gemessen); Signal zum
Schluss, Ausführung zur nächsten Eröffnung. KEIN Stop-Loss (Ausstieg nur, wenn der PPO
negativ wird); "1 R" = 1 ATR(14). Getestet auf allen Werten, nicht nur SPY/DIA wie im Artikel.
Vergleich: nur ein Signal, EMA50 über/unter EMA200 (100 % rein/raus, ohne Staffelung).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr
from ._reversal import run_reversal


def run(symbols, start="2005-01-01", baseline=False):
    name = ("Vergleich: nur EMA50 über EMA200 (1d)" if baseline
            else "ChartSchool Trend-Quantifizierung 4×PPO (1d)")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 260:
            continue
        a = atr(df).to_numpy()
        e50 = df.Close.ewm(span=50, adjust=False).mean().to_numpy()
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 200)
        for k in ((200,) if baseline else (125, 150, 175, 200)):
            ek = df.Close.ewm(span=k, adjust=False).mean().to_numpy()
            trades += run_reversal(df, sym, name, e50 > ek, e50 < ek, first, longs=True,
                                   shorts=False, atr=a)
    return trades
