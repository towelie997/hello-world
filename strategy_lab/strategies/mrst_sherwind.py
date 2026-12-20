"""Mean-Reversion Swing Trading Strategy v1 – sherwind, TradingView
(PUB;gIYNkYReJ2ydAoXrRAaFeGXaz4GcNPpD, ca. 500 Likes),
tradingview.com/script/LIcdcfU8 (Pine-Code über pine-facade)

Regeln aus dem Pine-Code (Standardwerte):
  Kanal: upper = höchstes Hoch, lower = tiefstes Tief der letzten 20 Kerzen (inkl. aktueller),
  Trend = SMA50(Schluss).
  Neues 20-Tage-Hoch (high == upper): high_ref = Hoch, Long "scharf" (long_ok), Short aus.
  Neues 20-Tage-Tief (low == lower): low_ref = Tief, Short "scharf", Long aus.
  Auslöser = 50 % Rücksetzer: nach einem Hoch high_ref − 0,5·(high_ref − low_ref),
  sonst low_ref + 0,5·(high_ref − low_ref).
  Long: long_ok (gestern und heute) UND Schluss kreuzt den Auslöser nach oben UND Schluss >
  SMA50 UND gestern kein Long -> Kauf-Stop-Order auf den Schluss für die nächste Kerze
  (sonst gestrichen). Danach long_ok = aus. Short spiegelbildlich.
  Ausstieg: Limit am oberen Kanal, Stop am unteren Kanal (Short umgekehrt), jeweils mit den
  Kanalwerten der Vorkerze, also mitlaufend.
Annahmen: Kauf-Stop füllt zu max(Eröffnung, Stop), wenn das Hoch der Folgekerze ihn erreicht.
Ausstiege gelten ab der Kerze nach dem Einstieg; Lücken füllen zur Eröffnung; Stop vor Limit
in derselben Kerze. Ein Gegensignal dreht die Position (wie strategy.entry). 1 R = Abstand
Einstieg zum Kanal-Stop beim Signal. Tageskerzen seit 2005.
Vergleich: gleiche Ausstiege, Einstieg bei jedem Kreuz des Schlusses über (unter) die
Kanalmitte mit SMA50-Filter – ohne die Reihenfolge "erst neues Hoch, dann Rücksetzer".
"""

import numpy as np
import pandas as pd

from .. import data
from ..engine import make_trade


def signals(df, baseline=False):
    h, l, c = df.High.to_numpy(), df.Low.to_numpy(), df.Close.to_numpy()
    up = df.High.rolling(20).max().to_numpy()
    lo = df.Low.rolling(20).min().to_numpy()
    trend = df.Close.rolling(50).mean().to_numpy()
    n = len(df)
    el, es = np.zeros(n, bool), np.zeros(n, bool)
    if baseline:
        trig = (up + lo) / 2
        for t in range(1, n):
            el[t] = c[t] > trig[t] and c[t - 1] <= trig[t - 1] and c[t] > trend[t]
            es[t] = c[t] < trig[t] and c[t - 1] >= trig[t - 1] and c[t] < trend[t]
        return el, es, up, lo
    low_ref = high_ref = 0.0
    long_ok = short_ok = long_ok2 = False
    trig = np.full(n, np.nan)
    for t in range(n):
        prev_long, prev_short = long_ok, short_ok
        if l[t] == lo[t]:
            low_ref, long_ok, short_ok, long_ok2 = l[t], False, True, False
        if h[t] == up[t]:
            high_ref, long_ok, short_ok, long_ok2 = h[t], True, False, True
        rng = high_ref - low_ref
        trig[t] = high_ref - 0.5 * rng if long_ok2 else low_ref + 0.5 * rng
        if t == 0 or np.isnan(trend[t]):
            continue
        cu = c[t] > trig[t] and c[t - 1] <= trig[t - 1]
        cd = c[t] < trig[t] and c[t - 1] >= trig[t - 1]
        if prev_long and long_ok and cu and c[t] > trend[t]:
            el[t], long_ok = True, False
        if prev_short and short_ok and cd and c[t] < trend[t]:
            es[t], short_ok = True, False
    return el, es, up, lo


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    suffix = "" if shorts else ", nur Long"
    name = (f"Vergleich: Kreuz Kanalmitte + SMA50 (1d{suffix})" if baseline
            else f"sherwind Mean-Reversion Swing (1d{suffix})")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 120:
            continue
        o, h, l, c = (df[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
        el, es, up, lo = signals(df, baseline)
        if not shorts:
            es[:] = False
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 60)
        pos, entry, stop0, t_in = 0, 0.0, 0.0, None

        def close(t, px, why):
            trades.append(make_trade(name, sym, "long" if pos == 1 else "short", df.index[t_in],
                                     entry, stop0, None, df.index[t], px, why))

        for t in range(first, len(df)):
            # Ausstiege (ab der Kerze nach dem Einstieg), Kanal der Vorkerze
            if pos != 0 and t > t_in:
                stp, lim = (lo[t - 1], up[t - 1]) if pos == 1 else (up[t - 1], lo[t - 1])
                if pos == 1:
                    if l[t] <= stp:
                        close(t, min(o[t], stp), "stop"); pos = 0
                    elif h[t] >= lim:
                        close(t, max(o[t], lim), "target"); pos = 0
                else:
                    if h[t] >= stp:
                        close(t, max(o[t], stp), "stop"); pos = 0
                    elif l[t] <= lim:
                        close(t, min(o[t], lim), "target"); pos = 0
            # Stop-Order aus dem Signal der Vorkerze
            s = t - 1
            if el[s] and pos != 1 and h[t] >= c[s]:
                px = max(o[t], c[s])
                if pos == -1:
                    close(t, px, "signal")
                pos, entry, stop0, t_in = 1, px, lo[s], t
            elif es[s] and pos != -1 and l[t] <= c[s]:
                px = min(o[t], c[s])
                if pos == 1:
                    close(t, px, "signal")
                pos, entry, stop0, t_in = -1, px, up[s], t
        if pos != 0:
            close(len(df) - 1, c[-1], "end")
    return [tr for tr in trades if np.isfinite(tr.r)]
