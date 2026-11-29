"""Bollinger Bands Breakout Strategy ("Bollinger Bands Filter") – TradeChartist, TradingView
(PUB;M8AKuon90neWZ3QxSDNAIuC5LtpkKd5M, ca. 4.300 Likes), tradingview.com/script/GKgxKjlC
(Pine-Code über pine-facade geladen)

Regeln aus dem Pine-Code (Standardwerte, "Both"):
  Basis = SMA(55), Bänder = Basis ± 1,0 Standardabweichung (55).
  long-Zustand: Schluss über dem oberen Band; short-Zustand: Schluss unter dem unteren Band.
  Kaufsignal, wenn das letzte Ereignis "über oberem Band" jünger ist als "unter unterem Band"
  und es eine Kerze vorher noch nicht war (Wechsel); Verkaufssignal spiegelbildlich.
  Long bei Kaufsignal, Short bei Verkaufssignal; das Gegensignal schließt bzw. dreht.
  Orders zur Eröffnung der Folgekerze. KEIN Stop-Loss, kein Kursziel.
Das Datumsfenster im Code (ab 2018) wird nicht übernommen: Tageskerzen seit 2005.
"1 R" = 1 ATR(14). Vergleich: Kurs kreuzt die SMA(55) (ohne Bänder).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr
from ._reversal import run_reversal


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    trades = []
    suffix = "" if shorts else ", nur Long"
    name = f"Vergleich: Kurs kreuzt SMA55 (1d{suffix})" if baseline else (
        f"TradeChartist BB Breakout (1d{suffix})")
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 80:
            continue
        c = df.Close
        basis = c.rolling(55).mean()
        if baseline:
            up = ((c > basis) & (c.shift() <= basis.shift())).to_numpy()
            dn = ((c < basis) & (c.shift() >= basis.shift())).to_numpy()
        else:
            dev = c.rolling(55).std(ddof=0)
            above, below = (c > basis + dev).to_numpy(), (c < basis - dev).to_numpy()
            state = np.zeros(len(df), dtype=int)        # +1 letztes Ereignis oben, -1 unten
            for t in range(1, len(df)):
                state[t] = 1 if above[t] else (-1 if below[t] else state[t - 1])
            prev = np.roll(state, 1)
            prev[0] = 0
            up, dn = (state == 1) & (prev != 1), (state == -1) & (prev != -1)
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 60)
        trades += run_reversal(df, sym, name, up, dn, first, longs=True, shorts=shorts,
                               atr=atr(df).to_numpy())
    return trades
