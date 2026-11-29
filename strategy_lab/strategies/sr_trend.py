"""SR TREND STRATEGY ("Support-Resistance breakout") – pmk07, TradingView
(PUB;ZweLzjnNI36r7dIh7EZt9rnSbAGgrAy5, ca. 4.800 Likes), tradingview.com/script/hwHKYkE0
(Pine-Code über pine-facade geladen)

Regeln aus dem Pine-Code (Standard: Rückblick 21):
  Wendepunkt-Hoch h: high[3] höher als die zwei Kerzen davor und danach (5-Kerzen-Muster),
  Wendepunkt-Tief l spiegelbildlich. r = |Ø Wendepunkt-Hochs − Ø Wendepunkt-Tiefs| der
  letzten 21 Kerzen. Letztes Tief lvalc, lvalr = lvalc + r; letztes Hoch hvalc,
  hvalr = hvalc − r (nur aktualisiert, wenn r > 0).
  trend = +1, wenn Schluss über lvalr UND hvalr; −1, wenn unter beiden; sonst unverändert.
  Long schließen bei trend −1, Short schließen bei trend +1.
  Long eröffnen bei trend +1 und Schluss > hvalc; Short bei trend −1 und Schluss < lvalc.
  Orders zur Eröffnung der Folgekerze. KEIN Stop-Loss, kein Kursziel.
"1 R" = 1 ATR(14). Tageskerzen seit 2005.
Vergleich: gleiche Trendlogik, Einstieg sofort beim Trendwechsel (ohne Ausbruch über
hvalc / unter lvalc).
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import atr, make_trade


def run(symbols, start="2005-01-01", baseline=False, shorts=True, length=21):
    trades = []
    suffix = "" if shorts else ", nur Long"
    name = f"Vergleich: SR-Trendwechsel ohne Ausbruch (1d{suffix})" if baseline else (
        f"pmk07 SR Trend (1d{suffix})")
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 60:
            continue
        hi, lo = df.High, df.Low
        h = (hi.shift(5) < hi.shift(4)) & (hi.shift(4) < hi.shift(3)) & (hi.shift(3) > hi.shift(2)) \
            & (hi.shift(2) > hi.shift(1))
        l = (lo.shift(5) > lo.shift(4)) & (lo.shift(4) > lo.shift(3)) & (lo.shift(3) < lo.shift(2)) \
            & (lo.shift(2) < lo.shift(1))
        hval, lval = hi.shift(3).where(h, 0.0), lo.shift(3).where(l, 0.0)
        hn, ln = h.astype(int).rolling(length).sum(), l.astype(int).rolling(length).sum()
        hs, ls = hval.rolling(length).sum(), lval.rolling(length).sum()
        r = ((hs / hn) - (ls / ln)).abs().where((hn > 0) & (ln > 0), 0.0).fillna(0.0)
        C, O, A = df.Close.to_numpy(), df.Open.to_numpy(), atr(df).to_numpy()
        H, L, R = hval.to_numpy(), lval.to_numpy(), r.to_numpy()
        n = len(df)
        lc = lr = hc = hr = np.nan
        trend, pos, t_in, ent = 0, 0, None, 0.0
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 30)

        def close_pos(t):
            trades.append(make_trade(name, sym, "long" if pos == 1 else "short", df.index[t_in],
                                     ent, ent - pos * A[t_in - 1], None, df.index[t], O[t], "signal"))

        for t in range(6, n - 1):
            if L[t] and R[t] > 0:
                lc, lr = L[t], L[t] + R[t]
            if H[t] and R[t] > 0:
                hc, hr = H[t], H[t] - R[t]
            if C[t] > lr and C[t] > hr:
                new = 1
            elif C[t] < lr and C[t] < hr:
                new = -1
            else:
                new = trend
            changed, trend = new != trend, new
            if t < first:
                continue
            if pos == 1 and trend == -1:
                close_pos(t + 1)
                pos = 0
            elif pos == -1 and trend == 1:
                close_pos(t + 1)
                pos = 0
            if pos == 0:
                go_long = trend == 1 and (changed if baseline else C[t] > hc)
                go_short = shorts and trend == -1 and (changed if baseline else C[t] < lc)
                if go_long or go_short:
                    pos, t_in, ent = (1 if go_long else -1), t + 1, O[t + 1]
        if pos != 0:
            trades.append(make_trade(name, sym, "long" if pos == 1 else "short", df.index[t_in],
                                     ent, ent - pos * A[t_in - 1], None, df.index[-1], C[-1], "end"))
    return [x for x in trades if np.isfinite(x.r)]
