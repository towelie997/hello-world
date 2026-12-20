"""TK Cross > EMA200 Crypto Strategy – dukeofdolma, TradingView
(PUB;0eYx3wNGkZ7gY4LUPeo8tWbA7ecMYm8t, ca. 3.600 Likes),
tradingview.com/script/88TwdvFZ (Pine-Code über pine-facade)

Regeln aus dem Pine-Code (Standardwerte, nur Long):
  conversionLine = Mitte aus höchstem Hoch/tiefstem Tief über 20 Kerzen (Tenkan, Krypto-Werte
  20 statt 9), baseLine = dasselbe über 60 Kerzen (Kijun, 60 statt 26).
  Kauf:    conversionLine > baseLine UND Schluss > EMA200 (Zustand, nicht nur das Kreuz:
           ist man flach und beides gilt, wird gekauft)
  Verkauf: conversionLine < baseLine
  Die Wolke (Lead 1/2) wird nur gezeichnet und geht nicht in die Signale ein.
Annahmen: Signal zum Schluss, Order zur nächsten Eröffnung (Pine-Standard). KEIN Stop-Loss,
kein Ziel; "1 R" = 1 ATR(14). Für Krypto gedacht, hier Tageskerzen der Aktien seit 2005.
Vergleich: dasselbe ohne den EMA200-Filter (nur Tenkan(20)/Kijun(60)).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr
from ._reversal import run_reversal


def mid(df, n):
    return (df.High.rolling(n).max() + df.Low.rolling(n).min()) / 2


def run(symbols, start="2005-01-01", baseline=False):
    name = ("Vergleich: TK-Kreuz 20/60 ohne EMA200 (1d)" if baseline
            else "dukeofdolma TK-Kreuz > EMA200 (1d)")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 260:
            continue
        conv, base = mid(df, 20).to_numpy(), mid(df, 60).to_numpy()
        ema200 = df.Close.ewm(span=200, adjust=False).mean().to_numpy()
        buy = conv > base
        if not baseline:
            buy &= df.Close.to_numpy() > ema200
        sell = conv < base
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 200)
        trades += run_reversal(df, sym, name, buy, sell, first, longs=True, shorts=False,
                               atr=atr(df).to_numpy())
    return trades
