"""CVR3 VIX Market Timing – Larry Connors und Dave Landry, beschrieben in der StockCharts
ChartSchool: chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing

Regeln aus dem Artikel (alle Bedingungen am VIX, gehandelt wird der Index/Wert):
  Kauf:  VIX-Tagestief > SMA10(VIX), VIX-Schluss >= 10 % über SMA10, VIX-Kerze rot
         (Schluss < Eröffnung) -> Angst übertrieben.
  Short: VIX-Tageshoch < SMA10, VIX-Schluss >= 10 % unter SMA10, VIX-Kerze grün.
  Stop:  Long schließen, wenn der VIX untertägig unter die SMA10 des Vortags fällt; Short,
         wenn er darüber steigt. Alternativ: Ausstieg nach 2–4 Tagen.
Annahmen: Einstieg zum Schluss des Signaltags. Variante "VIX-Stop": Ausstieg zum Schluss
des Tages, an dem der VIX die SMA10 des Vortags berührt (der genaue Moment im Tagesverlauf
ist aus Tageskerzen nicht bekannt). Variante "3 Tage": Ausstieg zum Schluss nach 3
Handelstagen. Der Artikel handelt den S&P 500; hier wird jeder Wert der Liste mit dem
gleichen VIX-Signal gehandelt (Marktsignal). "1 R" = 1 ATR(14). Tageskerzen seit 2005.
Vergleich: nur "VIX-Schluss >= 10 % über/unter SMA10" (ohne Tagestief-/Kerzenfarbe-Regel).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr, make_trade


def vix_signals(baseline=False):
    v = data.load("^VIX", "1d", "max")
    sma = v.Close.rolling(10).mean()
    lg = v.Close >= 1.10 * sma
    sh = v.Close <= 0.90 * sma
    if not baseline:
        lg &= (v.Low > sma) & (v.Close < v.Open)
        sh &= (v.High < sma) & (v.Close > v.Open)
    stop_l = v.Low < sma.shift()          # VIX fällt unter SMA10 des Vortags
    stop_s = v.High > sma.shift()
    return lg, sh, stop_l, stop_s


def run(symbols, start="2005-01-01", baseline=False, shorts=True, exit_rule="vix"):
    trades = []
    ex = "VIX-Stop" if exit_rule == "vix" else "3 Tage"
    suffix = "" if shorts else ", nur Long"
    name = (f"Vergleich: VIX 10 % über/unter SMA10 ({ex}, 1d{suffix})" if baseline
            else f"Connors CVR3 VIX ({ex}, 1d{suffix})")
    lg, sh, stl, sts = vix_signals(baseline)
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 60:
            continue
        al = lambda s: s.reindex(df.index).fillna(False).astype(bool).to_numpy()
        LG, SH, STL, STS = al(lg), al(sh), al(stl), al(sts)
        C, A = df.Close.to_numpy(), atr(df).to_numpy()
        i = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 20)
        while i < len(df) - 1:
            side = "long" if LG[i] else ("short" if (SH[i] and shorts) else None)
            if side is None:
                i += 1
                continue
            j = len(df) - 1
            for k in range(i + 1, len(df)):
                if exit_rule == "vix" and ((side == "long" and STL[k]) or (side == "short" and STS[k])):
                    j = k
                    break
                if exit_rule != "vix" and k - i >= 3:
                    j = k
                    break
            sgn = 1 if side == "long" else -1
            trades.append(make_trade(name, sym, side, df.index[i], C[i], C[i] - sgn * A[i], None,
                                     df.index[j], C[j], "signal" if j < len(df) - 1 else "end"))
            i = j + 1
    return [x for x in trades if np.isfinite(x.r)]
