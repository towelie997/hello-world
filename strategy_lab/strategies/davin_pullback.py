"""Davin's 10/200MA Pullback on SPY Strategy v2.0 – Gold_D_Roger, TradingView
(PUB;c1d7dddd1c9d495c9a719fd1c0fe50ef, ca. 1.200 Likes),
tradingview.com/script/Gkib6KgL-Davin-s-10-200MA-Pullback-on-SPY-Strategy-v2-0/ (Pine-Code)

Regeln aus dem Pine-Code (Standardwerte, nur Long, eine Position):
  Kauf (flach):  (Schluss > SMA200 UND Schluss < SMA10)            – Rücksetzer im Trend
                 ODER (Abstand Schluss zum höchsten Hoch der letzten 52 Kerzen > 14 %)
                                                                     – "Buy the dip"
  Verkauf:       Schluss > SMA10 UND Schluss < Tief der Vorkerze ("Exit on lower close")
  Stop:          (Einstieg − Schluss) / Schluss > 15 % (Pine-Standard 0,15; der Tooltip sagt
                 10 %) – geprüft nur zum Schlusskurs.
  Der MA50/200-Ausstieg ist standardmäßig aus und bleibt aus.
Annahmen: Signal zum Schluss, Ausführung zur nächsten Eröffnung (auch Ausstieg und Stop,
wie Pine ohne process_orders_on_close). Original für SPY ab 2013; getestet auf allen Werten
mit Tageskerzen seit 2005. 1 R = 15 % des Einstiegs (Abstand zum Stop). Kein Ziel.
Vergleich: ohne den "Buy the dip"-Einstieg (nur SMA200/SMA10-Rücksetzer).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import make_trade

STOP = 0.15


def run(symbols, start="2005-01-01", baseline=False):
    name = ("Vergleich: 10/200-Rücksetzer ohne Dip-Kauf (1d)" if baseline
            else "Davin 10/200 Pullback + Dip (1d)")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 260:
            continue
        c, o, lo = df.Close.to_numpy(), df.Open.to_numpy(), df.Low.to_numpy()
        s200 = df.Close.rolling(200).mean().to_numpy()
        s10 = df.Close.rolling(10).mean().to_numpy()
        h52 = df.High.rolling(52).max().to_numpy()
        buy = (c > s200) & (c < s10)
        if not baseline:
            buy |= (h52 - c) / h52 * 100 > 14
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 200)
        pos, entry, t_in = False, 0.0, None
        for t in range(first, len(df) - 1):
            if not pos:
                if buy[t]:
                    pos, entry, t_in = True, o[t + 1], t + 1
                continue
            if t < t_in:
                continue
            sell = c[t] > s10[t] and c[t] < lo[t - 1]
            stop = (entry - c[t]) / c[t] > STOP
            if sell or stop:
                trades.append(make_trade(name, sym, "long", df.index[t_in], entry,
                                         entry * (1 - STOP), None, df.index[t + 1], o[t + 1],
                                         "stop" if stop else "signal"))
                pos = False
        if pos:
            trades.append(make_trade(name, sym, "long", df.index[t_in], entry, entry * (1 - STOP),
                                     None, df.index[-1], c[-1], "end"))
    return [tr for tr in trades if np.isfinite(tr.r)]
