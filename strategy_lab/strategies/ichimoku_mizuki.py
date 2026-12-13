"""Ichimoku Kinko Hyo: Basic Strategy – Mizuki32, TradingView
(PUB;mjtrpkHRaDRSrqc8bJqlqNrLVGT5EIYw, ca. 3.400 Likes),
tradingview.com/script/XZcsLIEW-Ichimoku-Kinko-Hyo-Basic-Strategy/ (Pine-Code über pine-facade)

Regeln aus dem Pine-Code (Standardwerte 9/26/52, Verschiebung 26):
  tenkan/kijun/senkouB = Mitte aus höchstem Hoch und tiefstem Tief über 9/26/52 Kerzen,
  senkouA = (tenkan + kijun) / 2. Wolke an der aktuellen Kerze = Werte von vor 25 Kerzen
  (Pine: senkouA[ss_offset-1]).
  bullish = tenkan > kijun UND close > close[25] (Chikou, mom(close, 25) > 0)
            UND close > Wolkenoberkante
  bearish = spiegelbildlich.
  strategy.entry Long bei bullish, Short bei bearish (dreht die Position);
  mit "Short Entry" aus wird der Long bei bearish geschlossen.
Annahmen: Signal zum Kerzenschluss, Order zur nächsten Eröffnung (Pine-Standard). Das Skript
hat KEINEN Stop-Loss und kein Ziel; "1 R" = 1 ATR(14). Tageskerzen seit 2005.
Unterschied zu Trade Pro Ichimoku (ichimoku_tradepro.py): dort Einstieg nur beim ersten
Erfüllen, mit Stop an der Wolke und Ziel 2 R; hier Wendesystem ohne Stop.
Vergleich: nur Tenkan/Kijun-Kreuz (tenkan > kijun = Long, < = Short), ohne Wolke und Chikou.
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr
from ._reversal import run_reversal


def mid(df, n):
    return (df.High.rolling(n).max() + df.Low.rolling(n).min()) / 2


def signals(df, baseline=False):
    tenkan, kijun, sb = mid(df, 9), mid(df, 26), mid(df, 52)
    sa = (tenkan + kijun) / 2
    if baseline:
        return (tenkan > kijun).to_numpy(), (tenkan < kijun).to_numpy()
    top = np.maximum(sa.shift(25), sb.shift(25))
    bot = np.minimum(sa.shift(25), sb.shift(25))
    mom = df.Close - df.Close.shift(25)
    bull = (tenkan > kijun) & (mom > 0) & (df.Close > top)
    bear = (tenkan < kijun) & (mom < 0) & (df.Close < bot)
    return bull.to_numpy(), bear.to_numpy()


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    suffix = "" if shorts else ", nur Long"
    name = (f"Vergleich: nur Tenkan/Kijun-Kreuz (1d{suffix})" if baseline
            else f"Mizuki32 Ichimoku Basic (1d{suffix})")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 120:
            continue
        bull, bear = signals(df, baseline)
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 80)
        trades += run_reversal(df, sym, name, bull, bear, first, longs=True, shorts=shorts,
                               atr=atr(df).to_numpy())
    return trades
