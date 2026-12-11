"""Delta-RSI Oscillator Strategy – tbiktag, TradingView
(PUB;z4Yj46FVTXEYeBkRBgRimLzQ0rwZgg3O, ca. 9.100 Likes),
tradingview.com/script/oIHW2xG2 (Pine-Code über pine-facade)

Regeln aus dem Pine-Code (Standardwerte):
  D-RSI = erste Ableitung eines Polynoms 2. Grades, das per kleinste Quadrate an die letzten
  21 Werte des RSI(21) angepasst wird, ausgewertet am letzten Punkt (z = 20).
  Kauf: D-RSI kreuzt die Null nach oben; Verkauf/Short: D-RSI kreuzt nach unten
  (Einstieg, Gegen-Einstieg und Ausstieg jeweils "Zero-Crossing"). RMSE-Filter aus.
Annahmen: Das Skript ist ein Indikator mit Signalen (study), Ausführung hier wie ein
Wendesystem: Signal zum Schluss, Order zur nächsten Eröffnung. KEIN Stop-Loss, kein Ziel.
"1 R" = 1 ATR(14). Tageskerzen seit 2005.
Vergleich: gleiche Regeln mit Polynom 1. Grades (lineare Steigung des RSI über 21 Tage),
also ohne die Krümmung – zeigt, ob die Polynom-Ableitung etwas bringt.
"""

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from .. import data
from ..engine import atr, rsi
from ._reversal import run_reversal


def drsi(close, n_rsi=21, window=21, degree=2):
    r = rsi(close, n_rsi).to_numpy()
    z = np.arange(window, dtype=float)
    J = np.vander(z, degree + 1, increasing=True)
    C = np.linalg.pinv(J)                          # Koeffizienten = C @ y
    d = np.array([i * (window - 1) ** (i - 1) if i > 0 else 0.0 for i in range(degree + 1)])
    w = d @ C                                       # Ableitungsgewichte am letzten Punkt
    out = np.full(len(r), np.nan)
    if len(r) >= window:
        out[window - 1:] = sliding_window_view(r, window) @ w
    return out


def run(symbols, start="2005-01-01", baseline=False, shorts=True):
    suffix = "" if shorts else ", nur Long"
    name = (f"Vergleich: lineare RSI-Steigung (1d{suffix})" if baseline
            else f"tbiktag Delta-RSI (1d{suffix})")
    trades = []
    for sym in symbols:
        df = data.load(sym, "1d", "max")
        if len(df) < 80:
            continue
        d = drsi(df.Close, degree=1 if baseline else 2)
        prev = np.roll(d, 1)
        prev[0] = np.nan
        up = (d > 0) & (prev <= 0)
        dn = (d < 0) & (prev >= 0)
        first = max(int(np.searchsorted(df.index, pd.Timestamp(start))), 60)
        trades += run_reversal(df, sym, name, up, dn, first, longs=True, shorts=shorts,
                               atr=atr(df).to_numpy())
    return trades
