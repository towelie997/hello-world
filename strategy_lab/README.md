# Strategy Lab – Trading-Strategien aus YouTube, TradingView & Büchern im Backtest

Beliebte Trading-Strategien von YouTube, TradingView und aus Fachbüchern, nach den Regeln
der jeweiligen Quelle programmiert und mit echten Kursdaten getestet. Alle Strategien laufen über dieselbe
Engine mit denselben Kosten, damit die Ergebnisse vergleichbar sind.

```bash
pip install -r sneaky_pivot/requirements.txt
python -m strategy_lab.run_all        # aus dem Repo-Hauptordner
```

Ergebnisse: `strategy_lab/results/ranking.csv` (Rangliste), `trades.csv.gz` (jeder Trade;
im großen Test als `big/trades-01.csv.gz`, `-02` … in Teilen unter 100 MB),
`per_symbol.csv` (je Strategie und Wert).

> **Verbindlich für jeden wöchentlichen Lauf:**
> 1. Nach `run_all` immer `python -m strategy_lab.robustness` ausführen.
> 2. Kriterien und Parameter in `robustness.py` (Trennjahre, Bärenmarkt-Regel, Schwellen,
>    Seed, Zahl der Simulationen) **nicht ändern**, um ein Ergebnis zu verbessern. Keinen
>    eigenen Testzeitraum wählen und keine Jahre oder Krisen ausschließen.
>    (Einzige Ausnahme bisher, auf Wunsch des Nutzers am 26.11.2026: Zufallsdurchläufe von
>    1.000 auf 10.000 erhöht, damit die Holm-Korrektur bei vielen Strategien überhaupt
>    noch ein „robust“ zulassen kann – siehe Erkenntnis 37.)
> 3. Den Abschnitt „Robustheits-Prüfung“ unten aktualisieren und in der Abschlussnachricht
>    für jede neue Strategie das Urteil (robust bzw. x/4 Kriterien) nennen.
> 4. **Großer Test ist Pflicht** für jede neue Tages-/Wochenstrategie: in `big_test.py` in
>    `jobs` eintragen (mit Vergleichs-Variante) und `python -m strategy_lab.big_test --only
>    "<Name>"` ausführen (ersetzt nur deren Trades, rechnet Robustheit und Momentum-Filter
>    für alle neu). **Maßgeblich für Rangliste und Urteil „robust“ sind die 200 Werte**
>    (`results/big/`), die 26 Werte aus `run_all` sind nur der schnelle Vortest. Tabelle im
>    Abschnitt „Großer Test“ aktualisieren und in der Abschlussnachricht beide PF nennen.
>    Day-Trading/Forex bleiben bei den kleinen Listen (Yahoo liefert dafür zu kurze Historie).
>    Teil-Läufe nutzen die neuesten Kursdaten, ältere Strategien die vom letzten Volllauf –
>    darum etwa monatlich einmal den kompletten großen Test laufen lassen.
> 5. Vor dem Push `git pull --rebase origin claude/quirky-cannon-ke5yz8`, kein Force-Push.

## So liest man die Tabelle

- **R** = Vielfaches des Risikos pro Trade (Abstand Einstieg–Stop). −1 R = Stop ausgelöst.
  Strategien **ohne Stop-Loss im Original** (Connors RSI(2), Quantified Strategies und ihre
  Vergleiche) rechnen mit 1 R = 1 ATR(14) beim Einstieg – nur eine Rechengröße, Verluste
  können dort weit über −1 R gehen.
- **Profit-Faktor** = Summe der Gewinne ÷ Summe der Verluste. Unter 1 = Verlust,
  ab ca. 1,3 interessant, ab 2 stark.
- **Max. Drawdown** = größter Rückgang der aufsummierten Ergebnisse, in R.
- **Kosten**: 0,01 % je Seite bei Aktien/Futures, 1,5 Pips pro Trade bei Forex.
- **„Vergleich“-Zeilen** sind keine Video-Strategien, sondern Kontrollgruppen:
  dieselben Ein- und Ausstiegsregeln ohne das besondere Signal der Quelle. Ist die
  Strategie nicht besser als ihr Vergleich, bringt das Signal nichts.

## Rangliste (Stand 13.12.2026)

> Schneller Vortest mit 26 Werten (`run_all`). Für Tages-/Wochenstrategien zählt die
> Tabelle im Abschnitt **„Großer Test: 200 Werte aus S&P 500 und DAX“** weiter unten.

| Strategie | Quelle | Daten | Trades | Treffer | Ø je Trade | Profit-Faktor | Max. DD |
|---|---|---|---|---|---|---|---|
| ChartSchool Slope Performance Trend (1M) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/slope-performance-trend) | Monatsschlusskurse seit 2005 | 184 | 60,3 % | +21,30 R | **10,11** | −37 R |
| Vergleich: nur 12-Monats-Steigung des Kurses (1M) | – | Monatsschlusskurse seit 2005 | 244 | 53,3 % | +15,38 R | **6,49** | −60 R |
| ChartArt MACD + SMA200 (1d, nur Long) | [TV: ChartArt](https://www.tradingview.com/script/yMCa3XZD/) | Tageskerzen seit 2005 | 182 | 53,3 % | +20,05 R | **6,32** | −85 R |
| ChartArt Bollinger + RSI (1d, nur Long) | [TV: ChartArt](https://www.tradingview.com/script/uCV8I4xA/) | Tageskerzen seit 2005 | 147 | 76,2 % | +5,62 R | **5,08** | −85 R |
| Vergleich: alle Sektoren mit SPY-Filter (1M) | – | 9 Sektor-ETFs, Monatsschluss seit 2005 | 162 | 54,3 % | +6,16 R | **4,73** | −87 R |
| TradeDots Kurs + Volumen-Ausbruch (1d) | [TV: TradeDots](https://www.tradingview.com/script/jc2hs2qK/) | Tageskerzen seit 2005 | 233 | 49,4 % | +8,55 R | **4,56** | −51 R |
| ChartArt Golden Cross (1d) | [TV: ChartArt](https://www.tradingview.com/script/6ZReHYKn/) | Tageskerzen seit 2005 | 395 | 48,1 % | +8,37 R | **4,26** | −90 R |
| Vergleich: nur EMA50 über EMA200 (1d) | – | Tageskerzen seit 2005 | 412 | 39,1 % | +8,29 R | **4,21** | −83 R |
| Weinstein Stufe 2 (1w) | [Trade With Trend (Weinstein)](https://youtu.be/Ux_uuOj-gKs) | Wochenkerzen seit 2005 | 279 | 48,0 % | +0,95 R | **4,21** | −10 R |
| ChartSchool Trend-Quantifizierung 4×PPO (1d) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/trend-quantification-and-asset-allocation) | Tageskerzen seit 2005 | 1848 | 39,0 % | +7,28 R | **3,94** | −368 R |
| Vergleich: Stufe 2 ohne rel. Stärke (1w) | – | Wochenkerzen seit 2005 | 335 | 44,2 % | +0,85 R | **3,84** | −13 R |
| ChartArt Stochastik + RSI (1d, nur Long) | [TV: ChartArt](https://www.tradingview.com/script/IGJPEi7L/) | Tageskerzen seit 2005 | 286 | 75,5 % | +4,23 R | **3,72** | −153 R |
| Vergleich: 60-Tage-Ausbruch ohne Volumen (1d) | – | Tageskerzen seit 2005 | 575 | 38,8 % | +5,32 R | **3,56** | −99 R |
| ChartArt MACD + Stochastik (1d, nur Long) | [TV: ChartArt](https://www.tradingview.com/script/G5ro3y87/) | Tageskerzen seit 2005 | 87 | 73,6 % | +6,04 R | **3,55** | −39 R |
| Moving Momentum (1d, nur Long) | [StockCharts ChartSchool (A. Hill)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/moving-momentum) | Tageskerzen seit 2005 | 589 | 35,0 % | +1,15 R | **2,91** | −30 R |
| Sy Harding Six-Month Cycle MACD (1d) | [StockCharts ChartSchool (Sy Harding)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/six-month-cycle-macd) | Tageskerzen seit 2005 | 584 | 65,6 % | +3,58 R | **2,90** | −134 R |
| Vergleich: Saison 16.10.–20.04. ohne MACD (1d) | – | Tageskerzen seit 2005 | 584 | 65,6 % | +3,42 R | **2,79** | −126 R |
| Vergleich: Kurs kreuzt SMA200 (1d) | – | Tageskerzen seit 2005 | 2154 | 26,2 % | +1,30 R | **2,75** | −89 R |
| Vergleich: 6-Wochen-Hoch-Ausbruch (1w) | – | Wochenkerzen seit 2005 | 1158 | 35,5 % | +0,97 R | **2,66** | −61 R |
| Squeeze + EMA21/34 (1w) | [BrandonTrades](https://youtu.be/OKl208tuiIs) | Wochenkerzen seit 2005 | 581 | 33,9 % | +1,11 R | **2,42** | −31 R |
| Vergleich: EMA21/34 ohne Squeeze (1w) | – | Wochenkerzen seit 2005 | 1294 | 30,1 % | +1,19 R | **2,40** | −90 R |
| ChartArt MACD + SMA200 (1d) | [TV: ChartArt](https://www.tradingview.com/script/yMCa3XZD/) | Tageskerzen seit 2005 | 354 | 38,7 % | +7,60 R | **2,40** | −204 R |
| Philakone 55 EMA (1d, nur Long) | [TV: prosum_solutions](https://www.tradingview.com/script/tOKp5kg4-Philakone-55-EMA-Swing-Trading-Strategy/) | Tageskerzen seit 2005 | 1130 | 38,6 % | +2,06 R | **2,26** | −150 R |
| Vergleich: umgekehrte Saison 20.04.–16.10. (1d) | – | Tageskerzen seit 2005 | 560 | 60,2 % | +2,82 R | **2,26** | −263 R |
| Vergleich: RSI kreuzt 30/70 (1d, nur Long) | – | Tageskerzen seit 2005 | 525 | 71,8 % | +1,83 R | **2,26** | −171 R |
| Vergleich: jedes EMA21/55-Kreuz (1d, nur Long) | – | Tageskerzen seit 2005 | 1235 | 37,3 % | +1,93 R | **2,23** | −155 R |
| Faber Sektor-Rotation Top 3 (1M) | [StockCharts ChartSchool (Faber)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/fabers-sector-rotation-trading-strategy) | 9 Sektor-ETFs, Monatsschluss seit 2005 | 269 | 55,4 % | +1,41 R | **2,17** | −50 R |
| Mizuki32 Ichimoku Basic (1d, nur Long) | [TV: Mizuki32](https://www.tradingview.com/script/XZcsLIEW-Ichimoku-Kinko-Hyo-Basic-Strategy/) | Tageskerzen seit 2005 | 1296 | 41,5 % | +1,74 R | **2,16** | −162 R |
| TradeChartist BB Breakout (1d, nur Long) | [TV: TradeChartist](https://www.tradingview.com/script/GKgxKjlC/) | Tageskerzen seit 2005 | 1298 | 42,7 % | +1,72 R | **2,15** | −166 R |
| TradingLab Bollinger + RSI (1d, nur Long) | [TradingLab](https://youtu.be/pCmJ8wsAS_w) | Tageskerzen seit 2005 | 420 | 73,1 % | +0,79 R | **2,02** | −99 R |
| QS 3 Swing-Regeln (SPY, 1d) | [Quantified Strategies](https://youtu.be/lKzoUptU2io) | SPY Tageskerzen seit 2005 | 532 | 70,7 % | +0,32 R | **1,92** | −17 R |
| QS/Connors %b 3 Tage (1d) | [Quantified Strategies (Connors)](https://youtu.be/gX8FjjKR7ec) | Tageskerzen seit 2005 | 1121 | 73,0 % | +0,32 R | **1,89** | −25 R |
| Vergleich: reines MACD-Nullkreuz (1d, nur Long) | – | Tageskerzen seit 2005 | 2375 | 37,9 % | +0,96 R | **1,89** | −177 R |
| ChartSchool Last Stochastic (1d, nur Long) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/the-last-stochastic-technique) | Tageskerzen seit 2005 | 2272 | 38,6 % | +0,83 R | **1,89** | −138 R |
| Wochen-Ausbruch + MACD-Ausstieg (1w) | [Financial Wisdom](https://youtu.be/tPjz1esBQVc) | Wochenkerzen seit 2005 | 810 | 36,7 % | +0,48 R | **1,88** | −32 R |
| pmk07 SR Trend (1d, nur Long) | [TV: pmk07](https://www.tradingview.com/script/hwHKYkE0/) | Tageskerzen seit 2005 | 1760 | 44,8 % | +1,16 R | **1,87** | −153 R |
| Vergleich: SR-Trendwechsel ohne Ausbruch (1d, nur Long) | – | Tageskerzen seit 2005 | 2064 | 41,6 % | +1,07 R | **1,87** | −162 R |
| Vergleich: Moving Momentum ohne Stochastik (1d) | – | Tageskerzen seit 2005 | 1406 | 25,6 % | +0,56 R | **1,82** | −78 R |
| QS 5 Regeln (SPY, 1d) | [Quantified Strategies](https://youtu.be/KuXV0LRfJx8) | SPY Tageskerzen seit 2005 | 632 | 73,3 % | +0,26 R | **1,79** | −18 R |
| Connors RSI(2) (1d) | Connors & Alvarez (Buch 2008) | Tageskerzen seit 2005 | 2009 | 69,6 % | +0,28 R | **1,77** | −45 R |
| Trade Pro Ichimoku (1d, nur Long) | [Trade Pro](https://youtu.be/KE_SAzserLE) | Tageskerzen seit 2005 | 1086 | 47,4 % | +0,41 R | **1,75** | −40 R |
| KivancOzbilgic SuperTrend (1d, nur Long) | [TV: KivancOzbilgic](https://www.tradingview.com/script/P5Gu6F8k/) | Tageskerzen seit 2005 | 2110 | 44,0 % | +0,92 R | **1,73** | −174 R |
| Vergleich: nur Tenkan/Kijun-Kreuz (1d, nur Long) | – | Tageskerzen seit 2005 | 3066 | 43,8 % | +0,70 R | **1,68** | −166 R |
| Vergleich: Kurs kreuzt SMA55 (1d, nur Long) | – | Tageskerzen seit 2005 | 4697 | 30,0 % | +0,46 R | **1,68** | −174 R |
| Turtles tmr0 (1d, nur Long) | [TV: tmr0](https://www.tradingview.com/script/Q1O23zJP/) | Tageskerzen seit 2005 | 4767 | 44,1 % | +0,69 R | **1,67** | −208 R |
| Moving Momentum (1d) | [StockCharts ChartSchool (A. Hill)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/moving-momentum) | Tageskerzen seit 2005 | 1109 | 27,2 % | +0,43 R | **1,67** | −73 R |
| QS/Connors R3 (1d) | [Quantified Strategies (Connors)](https://youtu.be/gX8FjjKR7ec) | Tageskerzen seit 2005 | 3624 | 71,3 % | +0,27 R | **1,64** | −74 R |
| Vergleich: 10/200-Rücksetzer ohne Dip-Kauf (1d) | – | Tageskerzen seit 2005 | 3634 | 66,0 % | +0,09 R | **1,64** | −28 R |
| QS/Connors RSI(5) 30/50 (1d) | [Quantified Strategies (Connors)](https://youtu.be/gX8FjjKR7ec) | Tageskerzen seit 2005 | 2848 | 71,5 % | +0,30 R | **1,61** | −95 R |
| Vergleich: Stochastik(39) kreuzt 50 (1d, nur Long) | – | Tageskerzen seit 2005 | 5358 | 30,8 % | +0,40 R | **1,58** | −240 R |
| QS/Connors 4 von 5 Tagen runter (1d) | [Quantified Strategies (Connors)](https://youtu.be/gX8FjjKR7ec) | Tageskerzen seit 2005 | 4049 | 69,8 % | +0,21 R | **1,55** | −49 R |
| KivancOzbilgic MACD ReLoaded (1d, nur Long) | [TV: KivancOzbilgic](https://www.tradingview.com/script/VO6DY8s1/) | Tageskerzen seit 2005 | 2926 | 40,4 % | +0,61 R | **1,55** | −169 R |
| Davin 10/200 Pullback + Dip (1d) | [TV: Gold_D_Roger](https://www.tradingview.com/script/Gkib6KgL-Davin-s-10-200MA-Pullback-on-SPY-Strategy-v2-0/) | Tageskerzen seit 2005 | 4943 | 64,6 % | +0,09 R | **1,50** | −89 R |
| Vergleich: EMA21/34 ohne Squeeze (1d) | – | Tageskerzen seit 2005 | 6441 | 27,0 % | +0,47 R | **1,49** | −380 R |
| Vergleich: lineare RSI-Steigung (1d, nur Long) | – | Tageskerzen seit 2005 | 3942 | 45,7 % | +0,47 R | **1,48** | −153 R |
| Connors Double 7s (1d) | [StatOasis (Connors)](https://youtu.be/2CwM3u_8daY) | Tageskerzen seit 2005 | 4754 | 70,5 % | +0,29 R | **1,48** | −169 R |
| QS/Connors 3 Tage tiefere Hochs/Tiefs (1d) | [Quantified Strategies (Connors)](https://youtu.be/gX8FjjKR7ec) | Tageskerzen seit 2005 | 2655 | 70,5 % | +0,18 R | **1,46** | −51 R |
| Glow Ribbon Flip (1d, nur Long) | [TV: blitz_locked](https://www.tradingview.com/script/OUOx3rYT/) | Tageskerzen seit 2005 | 2447 | 40,4 % | +0,18 R | **1,45** | −44 R |
| ChartSchool MACD-Nullkreuz + Swing (1d, nur Long) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/macd-zero-line-crosses-with-swing-points) | Tageskerzen seit 2005 | 1703 | 42,1 % | +0,14 R | **1,45** | −36 R |
| QuantNomad Heikin-Ashi PSAR (1d, nur Long) | [TV: QuantNomad](https://www.tradingview.com/script/0iKy7lyG/) | Tageskerzen seit 2005 | 4846 | 46,6 % | +0,42 R | **1,44** | −208 R |
| EMA200 + RSI + Engulfing (1d) | [TradingLab](https://youtu.be/XBcMiYK7qYY) | Tageskerzen seit 2005 | 1611 | 42,3 % | +0,26 R | **1,43** | −25 R |
| Vergleich: MACD-Histogramm kreuzt 0 (1d, nur Long) | – | Tageskerzen seit 2005 | 5629 | 39,9 % | +0,33 R | **1,42** | −168 R |
| Squeeze + EMA21/34 (1d) | [BrandonTrades](https://youtu.be/OKl208tuiIs) | Tageskerzen seit 2005 | 2602 | 29,6 % | +0,36 R | **1,40** | −139 R |
| QS 3 Swing-Regeln (1d) | [Quantified Strategies](https://youtu.be/lKzoUptU2io) | Tageskerzen seit 2005 | 13620 | 67,1 % | +0,17 R | **1,39** | −125 R |
| Vergleich: Kurs kreuzt EMA20 (1d, nur Long) | – | Tageskerzen seit 2005 | 9141 | 33,5 % | +0,21 R | **1,38** | −247 R |
| QS/Connors Double 5 (1d) | [Quantified Strategies (Connors)](https://youtu.be/gX8FjjKR7ec) | Tageskerzen seit 2005 | 7027 | 69,6 % | +0,18 R | **1,36** | −144 R |
| Vergleich: PSAR auf normalen Kerzen (1d, nur Long) | – | Tageskerzen seit 2005 | 5243 | 45,1 % | +0,34 R | **1,36** | −248 R |
| Bollinger %B + MFI (1d, nur Long) | [StockCharts ChartSchool (Bollinger)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/percent-b-money-flow) | Tageskerzen seit 2005 | 1115 | 41,8 % | +0,14 R | **1,35** | −26 R |
| ChartSchool Stochastic Pop (1d, nur Long) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/stochastic-pop-and-drop) | Tageskerzen seit 2005 | 623 | 40,8 % | +0,10 R | **1,34** | −20 R |
| QS 5 Regeln (1d) | [Quantified Strategies](https://youtu.be/KuXV0LRfJx8) | Tageskerzen seit 2005 | 14742 | 67,9 % | +0,14 R | **1,33** | −166 R |
| Vergleich: grüne Kerze > EMA200 (1d) | – | Tageskerzen seit 2005 | 4283 | 40,5 % | +0,21 R | **1,33** | −69 R |
| Vergleich: 5-Tage-Tief ohne Zeitstopp (1d) | – | Tageskerzen seit 2005 | 12634 | 66,9 % | +0,14 R | **1,30** | −157 R |
| tbiktag Delta-RSI (1d, nur Long) | [TV: tbiktag](https://www.tradingview.com/script/oIHW2xG2/) | Tageskerzen seit 2005 | 6644 | 44,1 % | +0,23 R | **1,29** | −210 R |
| Vergleich: Fraktal-Ausbruch ohne Trendfilter (1d) | – | Tageskerzen seit 2005 | 12157 | 53,4 % | +0,18 R | **1,29** | −346 R |
| Vergleich: Kauf nach rotem Tag (1d) | – | Tageskerzen seit 2005 | 22856 | 67,4 % | +0,12 R | **1,27** | −214 R |
| Vergleich: jedes EMA21/55-Kreuz (1d) | – | Tageskerzen seit 2005 | 2480 | 29,9 % | +0,46 R | **1,26** | −344 R |
| Vergleich: roter Tag > SMA200 (1d) | – | Tageskerzen seit 2005 | 19568 | 67,2 % | +0,08 R | **1,25** | −121 R |
| Philakone 55 EMA (1d) | [TV: prosum_solutions](https://www.tradingview.com/script/tOKp5kg4-Philakone-55-EMA-Swing-Trading-Strategy/) | Tageskerzen seit 2005 | 2270 | 31,0 % | +0,46 R | **1,24** | −368 R |
| Vergleich: Umkehrtag im Aufwärtstrend (1d) | – | Tageskerzen seit 2005 | 5717 | 24,6 % | +0,18 R | **1,22** | −130 R |
| Mizuki32 Ichimoku Basic (1d) | [TV: Mizuki32](https://www.tradingview.com/script/XZcsLIEW-Ichimoku-Kinko-Hyo-Basic-Strategy/) | Tageskerzen seit 2005 | 2596 | 33,3 % | +0,38 R | **1,22** | −331 R |
| TradeChartist BB Breakout (1d) | [TV: TradeChartist](https://www.tradingview.com/script/GKgxKjlC/) | Tageskerzen seit 2005 | 2610 | 34,4 % | +0,33 R | **1,19** | −348 R |
| WunderTrading Keltner + DMI (1d) | [TV: WunderTrading](https://www.tradingview.com/script/ezSBm5MS-Keltner-Channel-Trend-Based-Strategy/) | Tageskerzen seit 2005 | 659 | 34,9 % | +0,16 R | **1,18** | −230 R |
| QS 5-Tage-Tief + Zeitstopp (1d) | [Quantified Strategies](https://youtu.be/UkoTdKV65yk) | Tageskerzen seit 2005 | 14669 | 63,6 % | +0,08 R | **1,18** | −170 R |
| Vergleich: reines MACD-Nullkreuz (1d) | – | Tageskerzen seit 2005 | 4762 | 31,7 % | +0,21 R | **1,17** | −318 R |
| Vergleich: nur Keltner-Ausbruch (1d) | – | Tageskerzen seit 2005 | 1350 | 36,4 % | +0,13 R | **1,17** | −238 R |
| Vergleich: SR-Trendwechsel ohne Ausbruch (1d) | – | Tageskerzen seit 2005 | 4134 | 34,6 % | +0,22 R | **1,16** | −409 R |
| EMA200 + RSI + Engulfing (1h) | [TradingLab](https://youtu.be/XBcMiYK7qYY) | 1 Std, 2 Jahre | 1954 | 37,7 % | +0,10 R | **1,14** | −55 R |
| Vergleich: Donchian 50 ohne MACD (1d) | – | Tageskerzen seit 2005 | 2143 | 38,0 % | +0,06 R | **1,14** | −70 R |
| Turtles tmr0 (1d) | [TV: tmr0](https://www.tradingview.com/script/Q1O23zJP/) | Tageskerzen seit 2005 | 8776 | 38,7 % | +0,16 R | **1,14** | −635 R |
| Donchian 50 + MACD (1d) | [TV: LordRobrecht](https://www.tradingview.com/script/bGjB7COd/) | Tageskerzen seit 2005 | 2082 | 37,2 % | +0,06 R | **1,14** | −66 R |
| pmk07 SR Trend (1d) | [TV: pmk07](https://www.tradingview.com/script/hwHKYkE0/) | Tageskerzen seit 2005 | 3496 | 36,7 % | +0,22 R | **1,14** | −444 R |
| ChartSchool Pre-Holiday (2 Tage vorher, 1d) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/the-pre-holiday-effect) | Tageskerzen seit 2005 | 5138 | 54,7 % | +0,04 R | **1,14** | −110 R |
| Trade Pro Ichimoku (1d) | [Trade Pro](https://youtu.be/KE_SAzserLE) | Tageskerzen seit 2005 | 1478 | 36,9 % | +0,08 R | **1,13** | −45 R |
| Pattern Scalp | [The Rumers](https://youtu.be/T0H_jpQXdVI) | 5 Min, 60 Tage | 721 | 44,5 % | +0,07 R | **1,13** | −44 R |
| EMA50 Pullback (1d) | [Data Trader](https://youtu.be/7Ds9djcEKB4) | Tageskerzen seit 2005 | 1667 | 36,6 % | +0,09 R | **1,13** | −49 R |
| Vergleich: grüne Kerze > EMA200 (1h) | – | 1 Std, 2 Jahre | 3215 | 38,1 % | +0,08 R | **1,11** | −106 R |
| Vergleich: nur Tenkan/Kijun-Kreuz (1d) | – | Tageskerzen seit 2005 | 6131 | 38,2 % | +0,13 R | **1,11** | −427 R |
| Vergleich: Kurs kreuzt SMA55 (1d) | – | Tageskerzen seit 2005 | 9407 | 26,6 % | +0,08 R | **1,11** | −345 R |
| ChartArt Fractal Breakout (1d) | [TV: ChartArt](https://www.tradingview.com/script/EjLwVtgp/) | Tageskerzen seit 2005 | 5951 | 53,5 % | +0,05 R | **1,10** | −128 R |
| Vergleich: Stochastik-Kreuz ohne ADX/Volumen (1d) | – | Tageskerzen seit 2005 | 4847 | 36,6 % | +0,03 R | **1,09** | −64 R |
| Sneaky Pivot | [The Rumers](https://youtu.be/zspMXJVbfAY) | 15 Min, 60 Tage | 296 | 45,3 % | +0,04 R | **1,09** | −30 R |
| Connors CVR3 VIX (VIX-Stop, 1d, nur Long) | [StockCharts ChartSchool (Connors/Landry)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing) | Tageskerzen seit 2005 | 3233 | 62,8 % | +0,06 R | **1,09** | −389 R |
| Vergleich: Stochastik(39) kreuzt 50 (1d) | – | Tageskerzen seit 2005 | 10729 | 28,1 % | +0,07 R | **1,09** | −305 R |
| Crabel NR7 (erster Gewinn-Schluss, 1d) | [StockCharts ChartSchool (Crabel)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/narrow-range-day-nr7) | Tageskerzen seit 2005 | 18919 | 62,3 % | +0,03 R | **1,07** | −142 R |
| Crabel NR7 (Schluss Einstiegstag, 1d) | [StockCharts ChartSchool (Crabel)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/narrow-range-day-nr7) | Tageskerzen seit 2005 | 21518 | 48,8 % | +0,02 R | **1,07** | −127 R |
| Glow Ribbon Flip (1d) | [TV: blitz_locked](https://www.tradingview.com/script/OUOx3rYT/) | Tageskerzen seit 2005 | 4616 | 34,7 % | +0,03 R | **1,07** | −80 R |
| ORB 15 Min + Trend | [The Moving Average](https://youtu.be/jlShztsY3oA) | 5 Min, 60 Tage | 386 | 47,7 % | +0,02 R | **1,06** | −51 R |
| KivancOzbilgic SuperTrend (1d) | [TV: KivancOzbilgic](https://www.tradingview.com/script/P5Gu6F8k/) | Tageskerzen seit 2005 | 4230 | 37,2 % | +0,09 R | **1,06** | −315 R |
| Vergleich: nur %B 0,8/0,2 + SAR (1d) | – | Tageskerzen seit 2005 | 8419 | 38,2 % | +0,02 R | **1,06** | −108 R |
| QuantNomad Heikin-Ashi PSAR (1d) | [TV: QuantNomad](https://www.tradingview.com/script/0iKy7lyG/) | Tageskerzen seit 2005 | 9701 | 41,1 % | +0,05 R | **1,05** | −323 R |
| ChartSchool Last Stochastic (1d) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/the-last-stochastic-technique) | Tageskerzen seit 2005 | 4556 | 34,7 % | +0,05 R | **1,04** | −557 R |
| Vergleich: Kurs kreuzt EMA20 (1d) | – | Tageskerzen seit 2005 | 18297 | 30,7 % | +0,01 R | **1,03** | −269 R |
| Vergleich: EMA21-Kreuz, fester Stop (1d) | – | Tageskerzen seit 2005 | 17824 | 30,8 % | +0,01 R | **1,03** | −92 R |
| Vergleich: normales Wochenende Fr→Mo (1d) | – | Tageskerzen seit 2005 | 25290 | 51,4 % | +0,00 R | **1,02** | −346 R |
| ORB 15 Min | [The Moving Average](https://youtu.be/jlShztsY3oA) | 5 Min, 60 Tage | 826 | 46,2 % | +0,00 R | **1,01** | −66 R |
| Vergleich: lineare RSI-Steigung (1d) | – | Tageskerzen seit 2005 | 7884 | 39,4 % | +0,02 R | **1,01** | −420 R |
| SerdarYILMAZ AO+Stoch+RSI+ATR (1d, nur Long) | [TV: SerdarYILMAZ](https://www.tradingview.com/script/RpYoQCVJ/) | Tageskerzen seit 2005 | 361 | 58,4 % | +0,01 R | **1,01** | −28 R |
| Vergleich: MACD-Histogramm kreuzt 0 (1d) | – | Tageskerzen seit 2005 | 11262 | 35,3 % | +0,01 R | **1,01** | −491 R |
| Vergleich: Ausbruch aus jedem Vortag (Schluss Einstiegstag, 1d) | – | Tageskerzen seit 2005 | 122513 | 48,8 % | +0,00 R | **1,01** | −348 R |
| Vergleich: Ausbruch aus jedem Vortag (erster Gewinn-Schluss, 1d) | – | Tageskerzen seit 2005 | 72083 | 69,3 % | +0,00 R | **1,01** | −190 R |
| Bollinger %B + MFI (1d) | [StockCharts ChartSchool (Bollinger)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/percent-b-money-flow) | Tageskerzen seit 2005 | 1834 | 36,1 % | −0,00 R | **1,00** | −61 R |
| Connors CVR3 VIX (VIX-Stop, 1d) | [StockCharts ChartSchool (Connors/Landry)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing) | Tageskerzen seit 2005 | 5169 | 59,0 % | +0,00 R | **1,00** | −558 R |
| KivancOzbilgic MACD ReLoaded (1d) | [TV: KivancOzbilgic](https://www.tradingview.com/script/VO6DY8s1/) | Tageskerzen seit 2005 | 5857 | 34,2 % | −0,01 R | **1,00** | −423 R |
| Vergleich: PSAR auf normalen Kerzen (1d) | – | Tageskerzen seit 2005 | 10490 | 39,6 % | −0,01 R | **0,99** | −575 R |
| Vergleich: VIX 10 % über/unter SMA10 (VIX-Stop, 1d) | – | Tageskerzen seit 2005 | 11331 | 57,1 % | −0,01 R | **0,99** | −787 R |
| Vergleich: nur Schluss über/unter Wolke (1d) | – | Tageskerzen seit 2005 | 2777 | 33,9 % | −0,01 R | **0,99** | −102 R |
| EMA50 Pullback (1h) | [Data Trader](https://youtu.be/7Ds9djcEKB4) | Forex + Aktien 1 Std, 2 Jahre | 2486 | 33,9 % | −0,02 R | **0,97** | −118 R |
| Connors CVR3 VIX (3 Tage, 1d) | [StockCharts ChartSchool (Connors/Landry)](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/cvr3-vix-market-timing) | Tageskerzen seit 2005 | 5888 | 51,2 % | −0,02 R | **0,97** | −621 R |
| Data Trader Stoch+RSI+MACD (30m) | [Data Trader](https://youtu.be/hh3BKTFE1dc) | Forex 30 Min, 60 Tage | 244 | 43,0 % | −0,02 R | **0,96** | −27 R |
| ChartSchool MACD-Nullkreuz + Swing (1d) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/macd-zero-line-crosses-with-swing-points) | Tageskerzen seit 2005 | 3230 | 35,9 % | −0,01 R | **0,96** | −100 R |
| Vergleich: nur Stochastik 20/80 + ATR (1d) | – | Tageskerzen seit 2005 | 16841 | 55,5 % | −0,02 R | **0,96** | −503 R |
| tbiktag Delta-RSI (1d) | [TV: tbiktag](https://www.tradingview.com/script/oIHW2xG2/) | Tageskerzen seit 2005 | 13288 | 39,3 % | −0,04 R | **0,95** | −670 R |
| Vergleich: jede MACD-Kreuzung (1d) | – | Tageskerzen seit 2005 | 9609 | 42,1 % | −0,05 R | **0,95** | −893 R |
| Vergleich: nur Bollinger 30 (1d) | – | Tageskerzen seit 2005 | 3839 | 65,3 % | −0,08 R | **0,94** | −360 R |
| ChartSchool Pre-Holiday (1 Tag vorher, 1d) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/the-pre-holiday-effect) | Tageskerzen seit 2005 | 5138 | 50,6 % | −0,01 R | **0,94** | −115 R |
| Vergleich: MACD+RSI ohne Stochastik (30m) | – | Forex 30 Min, 60 Tage | 457 | 41,8 % | −0,05 R | **0,92** | −50 R |
| ChartSchool Stochastic Pop & Drop (1d) | [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/stochastic-pop-and-drop) | Tageskerzen seit 2005 | 1757 | 34,5 % | −0,03 R | **0,91** | −72 R |
| Williams %R (1h, base) | [The Transparent Trader](https://youtu.be/GyikfniCLqU) | Forex 1 Std, 2 Jahre | 1720 | 61,2 % | −0,01 R | **0,89** | −14 R |
| Financial Wisdom Pullback (1d) | [Financial Wisdom](https://youtu.be/AKkeB8RJ6jM) | Tageskerzen seit 2005 | 219 | 18,7 % | −0,09 R | **0,89** | −51 R |
| Williams %R (1h, filter) | [The Transparent Trader](https://youtu.be/GyikfniCLqU) | Forex 1 Std, 2 Jahre | 965 | 61,6 % | −0,01 R | **0,88** | −9 R |
| Vergleich: MACD+RSI ohne Stochastik (1h) | – | Forex 1 Std, 2 Jahre | 3594 | 40,4 % | −0,09 R | **0,87** | −333 R |
| Vergleich: Kauf 9:45 ohne Ausbruch (1R) | – | 5 Min, 60 Tage | 911 | 48,6 % | −0,07 R | **0,86** | −77 R |
| SerdarYILMAZ AO+Stoch+RSI+ATR (1d) | [TV: SerdarYILMAZ](https://www.tradingview.com/script/RpYoQCVJ/) | Tageskerzen seit 2005 | 1589 | 52,4 % | −0,07 R | **0,85** | −144 R |
| Williams %R (1h, day) | [The Transparent Trader](https://youtu.be/GyikfniCLqU) | Forex 1 Std, 2 Jahre | 1363 | 55,2 % | −0,01 R | **0,85** | −13 R |
| Vergleich: Kauf 9:45 ohne Ausbruch (2R) | – | 5 Min, 60 Tage | 911 | 34,9 % | −0,11 R | **0,84** | −117 R |
| Day Trader Skill ORB (2R) | [GitHub: Jakeschincariol (Claude-Skill)](https://github.com/Jakeschincariol/day-trader-skill) | 5 Min, 60 Tage | 528 | 37,5 % | −0,10 R | **0,82** | −69 R |
| TradingLab Bollinger + RSI (1d) | [TradingLab](https://youtu.be/pCmJ8wsAS_w) | Tageskerzen seit 2005 | 1092 | 62,0 % | −0,31 R | **0,81** | −358 R |
| Day Trader Skill ORB (1R) | [GitHub: Jakeschincariol (Claude-Skill)](https://github.com/Jakeschincariol/day-trader-skill) | 5 Min, 60 Tage | 528 | 45,6 % | −0,11 R | **0,78** | −65 R |
| 5-Min Range + FVG | [Casper Trading](https://youtu.be/mzFXoK2pbNE) | 1 Min, ~7 Tage | 112 | 30,4 % | −0,18 R | **0,77** | −27 R |
| Data Trader Stoch+RSI+MACD (1h) | [Data Trader](https://youtu.be/hh3BKTFE1dc) | Forex 1 Std, 2 Jahre | 1588 | 37,3 % | −0,17 R | **0,75** | −275 R |
| Vergleich: RSI kreuzt 30/70 (1d) | – | Tageskerzen seit 2005 | 1043 | 61,6 % | −1,86 R | **0,59** | −2066 R |
| ChartArt Stochastik + RSI (1d) | [TV: ChartArt](https://www.tradingview.com/script/IGJPEi7L/) | Tageskerzen seit 2005 | 568 | 62,7 % | −4,58 R | **0,49** | −2721 R |
| Williams %R (30m, filter) | [The Transparent Trader](https://youtu.be/GyikfniCLqU) | Forex 30 Min, 60 Tage | 138 | 51,4 % | −0,03 R | **0,46** | −4 R |
| Williams %R (30m, base) | [The Transparent Trader](https://youtu.be/GyikfniCLqU) | Forex 30 Min, 60 Tage | 245 | 50,6 % | −0,03 R | **0,45** | −8 R |
| Vergleich: nur Bollinger-Kreuz (1d) | – | Tageskerzen seit 2005 | 432 | 61,3 % | −6,42 R | **0,39** | −2802 R |
| ChartArt Bollinger + RSI (1d) | [TV: ChartArt](https://www.tradingview.com/script/uCV8I4xA/) | Tageskerzen seit 2005 | 306 | 58,8 % | −15,85 R | **0,24** | −5020 R |
| ChartArt MACD + Stochastik (1d) | [TV: ChartArt](https://www.tradingview.com/script/G5ro3y87/) | Tageskerzen seit 2005 | 179 | 55,3 % | −136,24 R | **0,05** | −24605 R |

## Erkenntnisse

1. **Alle Day-Trading- und Scalping-Strategien verlieren Geld.** ORB, Pattern Scalp,
   Sneaky Pivot, FVG-Scalping und Williams %R liegen nach Kosten unter Profit-Faktor 1.
   Die „Verbesserung“ des ORB-Videos (Trendfilter) macht es sogar schlechter.
2. **Positiv sind nur Long-Strategien auf Tages- und Wochenkerzen** – aber vor allem,
   weil Aktien seit 2005 gestiegen sind. Die Kontrollgruppen ohne Video-Signal schneiden
   fast genauso gut oder besser ab:
   - *EMA200 + RSI + Engulfing* (1,43) ist nur wenig besser als „irgendeine grüne Kerze
     über dem EMA200“ (1,34). Das Signal hilft etwas, vor allem beim Drawdown (−25 R statt −69 R).
   - *Squeeze* bringt gegenüber „einfach über EMA21/34 kaufen“ praktisch nichts
     (2,54 vs. 2,47 wöchentlich, 1,42 vs. 1,50 täglich), halbiert aber die Zahl der Trades
     und den Drawdown.
3. Bei Einzelwerten große Unterschiede: die Strategien funktionieren bei den Gewinnern
   der letzten 20 Jahre (AAPL, NVDA, TSLA, QQQ) und kaum oder gar nicht bei VZ, T, PFE, KO.
   Trotz bewusst eingemischter Verlierer-Aktien bleibt ein **Survivorship-Bias**: Die
   Auswahl besteht aus Firmen, die es heute noch gibt.
4. Die Ergebnisse sind über die Zeiträume 2005–09, 2010–14, 2015–19, 2020–22 und
   2023–26 stabil positiv (Profit-Faktor jeweils > 1,2) – kein Zufallstreffer einzelner Jahre.
5. **Neu (Lauf 12.10.2026): Kurzfristige Rücksetzer kaufen funktioniert am besten.**
   *Connors RSI(2)* (1,77) und die *3 Swing-Regeln von Quantified Strategies* (1,92 auf SPY,
   1,40 auf allen Werten) schlagen ihre Vergleiche „Kauf nach rotem Tag“ (1,26 bzw. 1,28)
   deutlich – das sind die ersten Signale mit einem **echten Vorteil**. Stabil in allen
   fünf Zeiträumen (RSI(2): 1,54–2,20; QS: 1,33–1,49) und auch ohne die drei besten Werte
   (1,63 bzw. 1,34). Aber: **beide Originale haben keinen Stop-Loss.**
6. *Wochen-Ausbruch aus Konsolidierung* (Financial Wisdom, 1,88) ist profitabel, aber
   **schlechter als der simple Vergleich** „jeder Wochenschluss über dem 6-Wochen-Hoch“
   (2,68). Die Enge der Box und die Mindestgröße des Ausbruchs filtern eher Gewinner heraus.
   Der Vergleich lebt stark von TSLA, NVDA, AAPL (ohne sie 1,94).
7. Die beiden TradingView-Strategien bringen nichts Eigenes: *Donchian 50 + MACD* (1,14)
   ist exakt so gut wie Donchian ohne MACD (1,14). *Glow Ribbon Flip* ist mit Shorts kaum
   profitabel (1,07); nur Long (1,46) verdient es am Aktien-Aufwärtstrend – der Vergleich
   „EMA21-Kreuz mit festem Stop“ liegt bei 1,03.
8. Erneut: **Shorts auf Aktien kosten Geld** – alle Long+Short-Varianten sind schwächer
   als reine Long-Varianten.

9. **Neu (Lauf 18.10.2026):** *QS 5 Regeln* (Quantified Strategies) ist die einzige neue
   Strategie mit echtem Vorteil – robust auf 26 und auf 200 Werten, aber nur knapp besser
   als „Kauf nach rotem Tag“ (PF 1,26 vs. 1,23 auf 200 Werten). Kein Stop-Loss im Original.
10. Die TradingView-Wendesysteme von ChartArt (Bollinger + RSI, MACD + SMA200) verlieren
    mit Shorts deutlich (PF 0,23 bzw. 2,47 auf 26 Werten, Short-Seite stark negativ). Nur
    Long sehen sie mit PF 5–6,6 glänzend aus, halten aber im Schnitt über ein Jahr und sind
    **schlechter als zufällige Einstiege mit gleicher Haltedauer** – reines Mitlaufen im
    Aktienanstieg. Beide haben im Original keinen Stop-Loss.
11. *Weinstein Stufe 2* (PF 4,40 / 2,92) und *Moving Momentum* (nur Long 2,99 / 2,06) zeigen
    dasselbe Muster: hohe PF durch lange Haltedauer, kein Vorteil gegenüber Zufall. Die
    relative Stärke bei Weinstein bringt kaum etwas (Vergleich ohne: 4,01 / 2,84); die
    Stochastik bei Moving Momentum (Long+Short 1,69) ist sogar schlechter als ohne (1,84).
12. Alle Tests dieses Laufs nutzen wie bisher heutige Indexmitglieder (siehe „Grenzen“):
    Trend- und Haltestrategien sind dadurch eher zu günstig bewertet, Mean-Reversion kaum.

13. **Neu (Lauf 25.10.2026): Alle 6 Connors-Strategien von Quantified Strategies sind auf
    200 Werten robust** (PF 1,34–1,51 vs. 1,20 für „roter Tag > SMA200“). Am besten: *%b 3
    Tage* (1,88 / 1,51), *RSI(5) 30/50* (1,60 / 1,46) und *R3* (1,64 / 1,43). Das bestätigt
    erneut: Rücksetzer im Aufwärtstrend kaufen funktioniert, die Signale verstärken es.
    Kein Stop-Loss in den Originalen.
14. *TradingLab Bollinger + RSI* verliert mit Shorts (0,81 / 1,03); nur Long 2,04 / 1,59, aber
    nicht besser als zufällige Einstiege. Der Vergleich ohne RSI liegt bei 0,94 / 1,04 – der
    RSI hilft etwas, macht die Strategie aber nicht robust.
15. *ChartArt Golden Cross* (4,42 / 2,86) und *Turtles tmr0* (nur Long 1,68 / 1,34; Long+Short
    1,14 / 0,99) sind Trend-Haltestrategien: hohe PF durch monatelanges Halten (Golden Cross
    im Mittel 253 Tage), schlechter als Zufall mit gleicher Haltedauer. Ohne Stop-Loss.
16. *Data Trader Stoch+RSI+MACD* (Forex) verliert: 0,69 (30 Min) / 0,77 (1 Std); ohne
    Stochastik 0,80 / 0,85 – auch hier macht der Zusatzfilter es schlechter.

17. **Neu (Lauf 01.11.2026): keine neue Strategie zeigt einen echten Vorteil.**
    *Connors Double 7s* (StatOasis) liegt mit PF 1,49 / 1,38 (26 / 200 Werte) knapp über
    Double 5 (1,37 / 1,34) und klar über „roter Tag > SMA200“ (1,26 / 1,20). Sie schlägt alle
    1000 Zufallsdurchläufe, ist aber nur eine weitere Variante der bekannten Connors-Idee.
    Kein Stop-Loss im Original.
18. *QS 5-Tage-Tief + Zeitstopp* (1,18 / 1,19) ist **schlechter** als dieselbe Regel ohne
    Zeitstopp (1,31 / 1,27): Der 5-Tage-Zeitstopp schneidet Erholungen ab. Kein Stop-Loss.
19. *Trade Pro Ichimoku*: Long+Short 1,13 / 1,10, nur Long 1,77 / 1,49 – aber zufällige
    Einstiege mit gleicher Haltedauer erreichen im Mittel 2,16. Die Ichimoku-Signale bringen
    gegenüber „nur Schluss über/unter der Wolke“ (0,99 / 0,98) etwas, gegenüber Zufall nichts.
20. *KivancOzbilgic SuperTrend* (25.600 Likes): Long+Short 1,06 / 1,00, nur Long 1,75 / 1,55
    (Zufall 1,70); Vergleich „Kurs kreuzt EMA20“ 1,03 / 0,96 bzw. 1,39 / 1,25. Trendfolge auf
    Tageskerzen lebt wieder nur vom Halten im Aufwärtsmarkt. Kein Stop-Loss im Original.
21. *ChartSchool Stochastic Pop & Drop* verliert mit Shorts (0,91 / 0,89), nur Long 1,34 / 1,26
    unter Zufall (1,41). *SerdarYILMAZ AO+Stoch+RSI+ATR* (vom Autor selbst als Lernbeispiel
    bezeichnet) 0,86 / 0,99, nur Long 1,02 / 1,22 – kaum besser als nur Stochastik (0,95 / 1,02).
22. **Wichtig zur Robustheits-Prüfung:** Seit diesem Lauf ist auf 200 Werten *keine* Strategie
    mehr „robust“ – auch die bisher robusten Connors-/QS-Regeln nicht. Ursache ist allein die
    Holm-Korrektur: Bei 1000 Zufallsdurchläufen ist der kleinste mögliche p-Wert 1/1001 ≈ 0,001;
    Holm multipliziert ihn mit der Zahl der Strategien (jetzt 59, vorher 43) → 0,059 > 0,05.
    Jede neue Strategie verschlechtert so das Urteil aller anderen. Die Zahlen der bisherigen
    Spitzenreiter haben sich nicht verschlechtert. Gemäß Regel 2 oben wurde `robustness.py`
    **nicht** geändert; ob die Zahl der Simulationen erhöht werden soll, entscheidet der Nutzer.

23. **Neu (Lauf 08.11.2026): wieder keine neue Strategie mit echtem Vorteil.**
    *Financial Wisdom Pullback* (Rücksetzer 10–20 % an die EMA21 in Aufwärtstrend und
    -markt, Umkehrtag, Ziel 4 R): 0,89 / 1,26 (26 / 200 Werte) bei nur 219 / 1.639 Trades –
    nicht besser als zufällige Einstiege (1,47). Der Vergleich „Umkehrtag im Aufwärtstrend“
    liegt bei 1,22 / 1,11.
24. *ChartArt Fractal Breakout* 1,10 / 1,14; ohne Trendfilter sogar 1,29 / 1,23 – der
    Fraktal-Trendfilter schadet eher. Kein Stop-Loss im Original.
25. *ChartArt MACD + Stochastik* (immer im Markt) ist ein Warnbeispiel: Die Signale sind so
    selten (178 auf 26 Werten in 20 Jahren), dass Short-Positionen jahrelang gegen steigende
    Kurse laufen (z. B. AAPL short 2009–2026) → PF 0,04 / 0,15. Nur Long 3,79 / 4,51 – aber
    das ist praktisch Kaufen und Halten (Median-Haltedauer 392 Tage; Zufall mit gleicher
    Haltedauer 6,02). Kein Stop-Loss im Original.
26. *Bollinger %B + MFI* (ChartSchool, Parabolic-SAR-Stop): 1,00 / 0,93, nur Long 1,35 / 1,12;
    nur %B ohne MFI 1,06 / 0,92. Der MFI hilft etwas, ein Vorteil entsteht nicht.
27. Durch die 4 neuen Strategien laufen jetzt 70 Tagesstrategien durch die Holm-Korrektur;
    der kleinste mögliche korrigierte p-Wert steigt auf 0,070 (siehe Erkenntnis 22).

28. **Day Trader Skill (Claude-Skill-Paket von Jake Schincariol, ca. 640 GitHub-Sterne,
    getestet 09.11.2026):** Kern ist ein 15-Min-Opening-Range-Breakout (nur Long, Einstieg beim
    ersten 5-Min-Schluss über dem Range-Hoch, Stop Range-Mitte, glatt bis 15:55). Ergebnis
    auf 16 Werten / ca. 60 Tagen: PF 0,83 (Ziel 2 R, Standard) bzw. 0,79 (1 R, README-
    Beispiel); Kauf um 9:45 ohne Ausbruch 0,78 / 0,77. Der Ausbruch bringt kaum etwas, die
    Strategie verliert nach Kosten. Das deckt sich mit der eigenen "Time Machine" des Skills,
    die im README-Beispiel "nahe am Münzwurf" meldet. Die Werkzeuge (Risiko-Check, Bestätigung
    vor jeder Order, Paper Trading als Standard) sind sinnvoll gebaut – ein Vorteil beim
    Einstieg entsteht dadurch nicht. Kleine Stichprobe (Yahoo liefert 5 Min nur ca. 60 Tage).

29. **Neu (Lauf 15.11.2026): Der Saisoneffekt ("Sell in May") ist sichtbar, der MACD bringt
    nichts dazu.** *Sy Harding Six-Month Cycle MACD* (ChartSchool): 3,07 / 3,02 (26 / 200
    Werte), reine Saison 16.10.–20.04. ohne MACD genauso 2,96 / 3,02. Beide schlagen zufällige
    Einstiege gleicher Haltedauer (2,41, rohes p = 0,001), die umgekehrte Saison 20.04.–16.10.
    liegt mit 2,26 / 1,57 darunter. Die günstige Saison war in 17 von 22 Jahren im Plus.
    Offiziell nicht robust nur wegen der Holm-Untergrenze (jetzt 81 Strategien → 0,081).
    Kein Stop-Loss; 2008 und 2020 mit Verlusten.
30. *ChartSchool Slope Performance Trend* (Monatskerzen): 10,58 / 5,85, nur Kurs-Steigung 6,78 /
    5,58 – beides lange Haltestrategien, Zufall mit gleicher Haltedauer 6,30. Die relative
    Stärke zum S&P 500 bringt wenig. Kein Stop-Loss.
31. *ChartArt Stochastik + RSI* (immer im Markt): wie ChartArt MACD + Stochastik ein
    Warnbeispiel – sehr seltene Signale, jahrelange Shorts → 0,48 / 0,63. Nur Long 3,88 / 3,38
    knapp über Zufall (3,18, rohes p = 0,03, nach Holm nicht signifikant); nur RSI 30/70
    2,33 / 2,53. Kein Stop-Loss.
32. *KivancOzbilgic MACD ReLoaded* (adaptive VAR-Durchschnitte): 0,99 / 0,95, nur Long 1,56 /
    1,39 – kaum anders als der klassische EMA-MACD (1,01 / 0,97 bzw. 1,43 / 1,29), unter Zufall.
    Kein Stop-Loss.

33. **Neu (Lauf 22.11.2026): keine neue Strategie mit echtem Vorteil.** *TradeDots Kurs +
    Volumen-Ausbruch* (60-Tage-Hoch mit Rekordvolumen über SMA200, Ausstieg nach 5 Schlüssen
    unter SMA200): 4,58 / 2,62 (26 / 200 Werte), ohne Volumen 3,56 / 2,48 – lange Haltedauer,
    Zufall mit gleicher Haltedauer 3,52. Das Volumen bringt kaum etwas. Kein Stop-Loss.
34. *QuantNomad Heikin-Ashi PSAR*: 1,05 / 0,96, nur Long 1,44 / 1,25; dieselbe SAR-Logik auf
    normalen Kerzen 1,00 / 0,95 bzw. 1,36 / 1,23. Heikin-Ashi macht praktisch keinen
    Unterschied. Kein Stop-Loss.
35. *ChartSchool Pre-Holiday-Effekt*: Kauf 1 Tag vor dem Feiertag, Verkauf zur Eröffnung danach:
    0,93 / 0,93 (Ø −0,03 % je Trade). Kauf 2 Tage vorher: 1,13 / 1,23 (Ø +0,16 %, schlägt
    Zufall roh mit p = 0,001, nach Holm nicht). Der Gewinn entsteht also am vorletzten Tag vor
    dem Feiertag, nicht über den Feiertag. Normales Wochenende Fr→Mo: 1,01 / 0,97. Kein Stop.
36. *Crabel NR7* (Ausbruch aus dem engsten Tag der letzten 7, Stop Gegenseite): 1,07 / 0,99
    (Ausstieg erster Gewinn-Schluss) bzw. 1,07 / 0,99 (Schluss Einstiegstag); Ausbruch aus
    jedem Vortag 1,01 (nur 26 Werte: auf 200 Werten wären es ~1,4 Mio. Trades, zu groß für
    GitHub; ein Vorlauf ergab 0,97 / 0,98). Hinweis zur Plausibilität: Eine erste Fassung übersprang Tage,
    an denen beide Seiten durchbrochen wurden, und kam so auf PF 2,1–2,8 – genau diese Tage
    sind die Verlierer. Jetzt werden sie konservativ als Verlust gerechnet.

37. **Neu (26.11.2026): Zufallstest mit 10.000 statt 1.000 Durchläufen** (Entscheidung des
    Nutzers, siehe Regel 2 oben). Die kleinste mögliche Holm-Zahl sinkt damit von 0,092 auf
    0,0094. Ergebnis auf 200 Werten: **16 Strategien robust** – alle Connors-/QS-
    Rückkaufregeln (inkl. „roter Tag > SMA200“) und die Saison Oktober–April (Sy Harding
    Six-Month Cycle MACD und dieselbe Saison ohne MACD). Alle übrigen bleiben nicht robust,
    weil sie echt am Zufall scheitern oder andere Kriterien verfehlen. Erkenntnis 22 ist damit
    erledigt. Robust auf 200 Werten:
    - Sy Harding Six-Month Cycle MACD (1d): PF 3,02 (Zufall 2,41)
    - Vergleich: Saison 16.10.–20.04. ohne MACD (1d): PF 3,02 (Zufall 2,39)
    - QS/Connors %b 3 Tage (1d): PF 1,51 (Zufall 1,18)
    - Connors RSI(2) (1d): PF 1,47 (Zufall 1,17)
    - QS/Connors RSI(5) 30/50 (1d): PF 1,46 (Zufall 1,24)
    - QS/Connors R3 (1d): PF 1,43 (Zufall 1,20)
    - QS/Connors 3 Tage tiefere Hochs/Tiefs (1d): PF 1,41 (Zufall 1,18)
    - Connors Double 7s (1d): PF 1,38 (Zufall 1,28)
    - QS/Connors 4 von 5 Tagen runter (1d): PF 1,38 (Zufall 1,18)
    - QS/Connors Double 5 (1d): PF 1,34 (Zufall 1,22)
    - QS 3 Swing-Regeln (1d): PF 1,29 (Zufall 1,18)
    - Vergleich: 5-Tage-Tief ohne Zeitstopp (1d): PF 1,27 (Zufall 1,18)
    - QS 5 Regeln (1d): PF 1,26 (Zufall 1,18)
    - Vergleich: Kauf nach rotem Tag (1d): PF 1,23 (Zufall 1,18)
    - Vergleich: roter Tag > SMA200 (1d): PF 1,20 (Zufall 1,14)
    - QS 5-Tage-Tief + Zeitstopp (1d): PF 1,19 (Zufall 1,15)

38. **Neu (29.11.2026)** – vier Strategien, PF 26 / 200 Werte, jeweils mit Vergleich.
    Keine ist robust. Die Long-Varianten liegen über ihrem Vergleich, aber nicht über Zufall:
    - *pmk07 SR Trend* ([TV](https://www.tradingview.com/script/hwHKYkE0/), Wechsel bei
      Bruch des letzten Pivot-Hochs/-Tiefs): L/S 1,14 / 0,99; nur Long 1,88 / 1,52.
      Vergleich Trendwechsel ohne Ausbruchsprüfung: 1,16 / 0,99 bzw. 1,89 / 1,52, also kein
      Unterschied. Zufall (Long, 200) 1,76.
    - *TradeChartist BB Breakout* ([TV](https://www.tradingview.com/script/GKgxKjlC/), SMA55
      ±1 Std.-Abw.): L/S 1,18 / 1,04; nur Long 2,16 / 1,74. Vergleich Kurs kreuzt SMA55:
      1,11 / 1,02 bzw. 1,69 / 1,47. Zufall (Long, 200) 1,99.
    - *Connors/Landry CVR3 VIX* (ChartSchool; VIX ≥ 10 % über SMA10 = Kauf): VIX-Ausstieg
      1,00 / 1,01; 3-Tage-Ausstieg 0,97 / 1,01; nur Long 1,09 / 1,08. Vergleich nur
      10-%-Regel 0,99 / 0,99. Die letzten 5 Jahre sind schwächer.
    - *ChartSchool Last Stochastic* (Stochastik(39) kreuzt 50 + 5-Tage-Ausbruch): L/S
      1,04 / 1,02; nur Long 1,90 / 1,67. Vergleich nur Stochastik-Kreuz 1,09 / 1,01 bzw.
      1,59 / 1,41. Zufall (Long, 200) 1,65, rohes p = 0,09.
    Plausibilität: Der PF 2,16 bei BB Long (26 Werte) kommt von langen Haltedauern (Median
    73 Tage) auf Gewinneraktien (NVDA, AAPL, AMD, TSLA). Ohne die besten 5 % der Trades
    bleibt PF 1,22. Zufällige Einstiege mit gleicher Haltedauer erreichen 2,32. Das ist
    Long-Beta, kein Vorteil. Handrechnung CVR3 (SPY 25.–29.03.2019): +1,21 %, wie die Engine.
    **Kein Stop** bei SR Trend, BB Breakout, Last Stochastic (Wechsel nur bei Gegensignal) und
    CVR3 (Ausstieg über VIX oder Zeit).

39. **Neu (06.12.2026)** – vier Strategien, PF 26 / 200 Werte, jeweils mit Vergleich.
    Keine ist robust, keine schlägt ihren Vergleich deutlich:
    - *WunderTrading Keltner + DMI* ([TV](https://www.tradingview.com/script/ezSBm5MS-Keltner-Channel-Trend-Based-Strategy/),
      nur Long, Ausbruch über Keltner(81, 2,5) mit DMI-Filter, Teilgewinn +4,5 %/+20 %):
      1,18 / 1,33. Vergleich nur Keltner-Ausbruch 1,17 / 1,32 – DMI und Trendfilter bringen
      nichts. Zufall (200) 1,63. Ohne die besten 5 % der Trades (26) PF 0,79.
    - *tbiktag Delta-RSI* ([TV](https://www.tradingview.com/script/oIHW2xG2/), Nulldurchgang
      der geglätteten RSI-Ableitung): L/S 0,95 / 0,93; nur Long 1,29 / 1,18. Vergleich
      lineare RSI-Steigung 1,01 / 1,00 bzw. 1,49 / 1,38 – die Polynom-Glättung ist schlechter.
    - *ChartSchool MACD-Nullkreuz + Swing* (Einstieg über letztes Swing-Hoch, Stop am
      Swing-Tief): L/S 0,96 / 0,95; nur Long 1,45 / 1,26. Vergleich reines MACD-Nullkreuz
      1,17 / 1,02 bzw. 1,89 / 1,55 – der Swing-Ausbruch verschlechtert.
    - *ChartSchool Faber Sektor-Rotation* (Top 3 von 9 SPDR-Sektoren nach 3-Monats-ROC,
      nur wenn SPY über 10-Monats-SMA): PF 2,17 (nur 9 ETFs, kein großer Test). Vergleich
      alle Sektoren mit SPY-Filter 4,73. Zufall 1,89 bzw. 4,10. Die Rotation verliert gegen
      einfaches Halten aller Sektoren.
    Plausibilität: PF 2,17 / 4,73 bei Faber kommen von langen Haltedauern (Median 61 bzw.
    259 Tage) im Aufwärtsmarkt; ohne die besten 5 % der Trades 1,61 bzw. 3,17. Long-Beta,
    kein Vorteil. Handrechnung Keltner (SPY, Signal 17.11.2023, Einstieg 450,53, TP1 und TP2
    per Gap-Öffnung, Mischkurs 531,26) stimmt mit der Engine überein.
    **Kein Stop** bei Delta-RSI, reinem MACD-Nullkreuz und Faber. Der Keltner-Stop wird nur
    auf Schlusskursbasis geprüft (Ausführung am nächsten Open).

40. **Neu (13.12.2026)** – vier Strategien, PF 26 / 200 Werte, jeweils mit Vergleich.
    Keine ist robust, keine schlägt zufällige Einstiege mit gleicher Haltedauer:
    - *Mizuki32 Ichimoku Basic* ([TV](https://www.tradingview.com/script/XZcsLIEW-Ichimoku-Kinko-Hyo-Basic-Strategy/),
      Tenkan > Kijun + Chikou + Kurs über Wolke, Wendesystem): L/S 1,22 / 1,05; nur Long
      2,16 / 1,74. Vergleich nur Tenkan/Kijun-Kreuz 1,11 / 1,02 bzw. 1,68 / 1,46. Die
      Zusatzbedingungen helfen etwas, aber Zufall (Long, 200) liegt bei 2,01.
    - *Philakone 55 EMA* ([TV](https://www.tradingview.com/script/tOKp5kg4-Philakone-55-EMA-Swing-Trading-Strategy/),
      EMA21/55-Kreuz mit EMA8/13-Filter): L/S 1,24 / 1,08; nur Long 2,26 / 1,85. Vergleich
      jedes EMA21/55-Kreuz 1,26 / 1,08 bzw. 2,23 / 1,81 – der 8/13-Filter bringt nichts.
      Zufall (Long, 200) 2,15.
    - *Davin 10/200 Pullback* ([TV](https://www.tradingview.com/script/Gkib6KgL-Davin-s-10-200MA-Pullback-on-SPY-Strategy-v2-0/),
      Kauf unter SMA10 über SMA200 oder 14 % unter 52-Tage-Hoch, Ausstieg über SMA10 mit
      tieferem Schluss, Stop 15 % auf Schlusskurs): 1,50 / 1,41. Vergleich ohne Dip-Kauf
      1,64 / 1,45 – der Dip-Kauf verschlechtert. Zufall (200) 1,45.
    - *ChartSchool Trend-Quantifizierung* (4 Viertel, je EMA50 über EMA125/150/175/200):
      3,94 / 2,81. Vergleich nur EMA50 über EMA200: 4,21 / 3,03. Zufall 5,02 / 3,73 – die
      Staffelung bringt nichts, beide liegen unter Zufall.
    Plausibilität: Die PF über 2 (Trend-Quantifizierung, Philakone und Ichimoku nur Long)
    kommen von langen Haltedauern (Median 177 / 71 / 68 Tage) auf Gewinneraktien (NVDA,
    AAPL, TSLA); ohne die besten 5 % der Trades 1,84 / 1,19 / 1,19. Long-Beta, kein Vorteil.
    Handrechnung Davin (SPY: Signal 31.12.2014, Einstieg 02.01.2015 zu 206,38, Ausstieg
    10.02.2015 zu 205,88 nach Schluss 204,63 über SMA10 und unter dem Vortagestief) stimmt
    mit der Engine überein.
    **Kein Stop** bei Ichimoku Basic, Philakone (beide Wendesysteme) und der
    Trend-Quantifizierung. Der Davin-Stop (15 %) wird nur auf Schlusskursbasis geprüft.

## Robustheits-Prüfung

```bash
python -m strategy_lab.robustness     # nach run_all; schreibt results/robustness.csv
```

Kein einzelner, von Hand gewählter Zeitraum entscheidet. Geprüft wird (Details im Kopf von
`robustness.py`):

- **Alle Trennjahre 2008–2023:** Profit-Faktor vor und nach jedem möglichen Trennjahr.
- **Jedes Kalenderjahr einzeln** (festes Raster, Jahre mit mind. 5 Trades).
- **Marktphasen nach objektiver Regel:** Bärenmarkt = SPY > 20 % unter seinem Hoch
  (erfasst 2008/09, COVID 2020 und 2022 automatisch, ohne Daten auszuwählen).
- **Zufallstest:** gleiche Werte und Haltedauern, zufällige Einstiegstage, 10.000 Durchläufe
  (bis 22.11.2026: 1.000).
  Gegenprobe mit zufälligen Trades ergibt p ≈ 0,5 – der Test bevorzugt keine Seite.
- **Bootstrap** des Profit-Faktors und **Holm-Korrektur** für die vielen getesteten Strategien.
- **Jüngere Jahre (nur Zusatzinfo, nicht Teil des Urteils):** `pf_letzte5` (Profit-Faktor
  der letzten 5 Kalenderjahre), `jahre_letzte5_pf>1`, `jahre_pf>1_gewichtet_%` (positive
  Jahre, gewichtet: letzte 5 Jahre x3, die 8 davor x2, ältere x1) und `hinweis_letzte5`
  = „zuletzt schwächer“, wenn der PF der letzten 5 Jahre <= 1 oder < 80 % des Gesamt-PF ist.

**„Robust“ (vorab festgelegt):** Zufallstest korrigiert p < 0,05 · Bootstrap-5-%-Quantil > 1 ·
mind. 70 % der Jahre positiv · vor und nach jedem Trennjahr PF > 1.

**Ergebnis (Stand 12.10.2026):** Robust sind nur **kurzfristige Mean-Reversion-Strategien**
(Kauf nach Rückgang, Verkauf bei Stärke): *Connors RSI(2)* (PF 1,77, 82 % der Jahre positiv,
schlechtestes Jahr 2008 mit 0,62, im Bärenmarkt 2,31) und die *Quantified-Strategies-Regeln*
(1,40 auf allen Werten, 1,92 auf SPY). Allerdings besteht auch der schlichte Vergleich
„Kauf nach rotem Tag“ (1,28) – der Effekt ist allgemein, die Signale verstärken ihn nur.
Alle Trendfolge- und Ausbruchs-Strategien schlagen **zufällige Einstiegstage nicht**: Ihr
Gewinn kommt aus dem Anstieg der getesteten Aktien seit 2005, nicht vom Signal.
Wichtig: Die Mean-Reversion-Quellen nennen **keinen Stop-Loss** – das reale Verlustrisiko in
Crashs ist größer, als R und Drawdown zeigen.

**Letzte 5 Jahre (2022–2026):** Die Gewichtung nach Alter ändert kaum etwas – die
Rangfolge bleibt, kein Urteil würde kippen. *Connors RSI(2)* ist zuletzt sogar etwas besser
(1,86), *QS 3 Swing-Regeln* auf allen Werten waren in allen 5 Jahren positiv (1,33).
Einziger Hinweis „zuletzt schwächer“: *QS 3 Swing-Regeln auf SPY* (1,53 statt 1,92, nur
115 Trades). Die Wochen-Strategien legen zuletzt stark zu, ihre Vergleiche ohne Signal aber
genauso – das ist der starke Aktienmarkt seit 2023, kein Verdienst der Signale.

**Nachtrag (18.10.2026):** Von den 5 neuen Quellen besteht nur *QS 5 Regeln* (26 Werte: PF
1,78 auf SPY, 1,33 auf allen; 200 Werte: 1,26 – jeweils „robust“). Alle anderen scheitern am
Zufallstest.

**Nachtrag (25.10.2026):** Neu robust (200 Werte): alle 6 QS/Connors-Strategien (%b 3 Tage,
R3, RSI(5) 30/50, 4 von 5 Tagen runter, 3 Tage tiefere Hochs/Tiefs, Double 5). Auf 26 Werten
fehlen RSI(5) und Double 5 knapp (3/4). Nicht robust: TradingLab Bollinger + RSI, Golden Cross,
Turtles, Data Trader.

**Nachtrag (01.11.2026):** Offizielles Urteil auf 200 Werten: **keine Strategie robust**
(alle neuen: Double 7s 3/4, QS 5-Tage-Tief + Zeitstopp 3/4, Ichimoku nur Long 3/4 bzw.
Long+Short 1/4, SuperTrend nur Long 3/4 bzw. 0/4, Stochastic Pop nur Long 3/4 bzw. 0/4,
SerdarYILMAZ nur Long 3/4 bzw. 0/4). Bei Double 7s, QS 5-Tage-Tief und allen bisher robusten
Connors/QS-Regeln fehlt nur der Zufallstest, und zwar wegen der Holm-Untergrenze (rohes p =
0,001, keine Zufallssimulation war besser; siehe Erkenntnis 22). Bei Ichimoku, SuperTrend,
Stochastic Pop und SerdarYILMAZ scheitert der Zufallstest dagegen echt (rohes p > 0,05).

**Nachtrag (08.11.2026):** Neue Strategien auf 200 Werten: Financial Wisdom Pullback 1/4,
ChartArt Fractal Breakout 3/4, ChartArt MACD + Stochastik 0/4 (nur Long 3/4), Bollinger %B +
MFI 0/4 (nur Long 2/4). Bei allen scheitert der Zufallstest echt (rohes p > 0,25).
Weiterhin ist keine Strategie offiziell robust (Holm-Untergrenze, jetzt 70 Strategien).

**Nachtrag (15.11.2026):** Neue Strategien auf 200 Werten: Six-Month Cycle MACD 3/4 (fehlt nur
der Zufallstest wegen Holm, rohes p = 0,001), Slope Performance Trend 3/4, ChartArt Stochastik
+ RSI 0/4 (nur Long 3/4), MACD ReLoaded 0/4 (nur Long 3/4). Bei Slope, Stochastik + RSI und
MACD ReLoaded scheitert der Zufallstest echt.

**Nachtrag (22.11.2026):** Neue Strategien auf 200 Werten: TradeDots 3/4, Heikin-Ashi PSAR
0/4 (nur Long 3/4), Pre-Holiday 0/4 (2 Tage vorher 2/4, rohes p = 0,001), NR7 0/4. Bei
TradeDots, PSAR und NR7 scheitert der Zufallstest echt. Holm-Untergrenze jetzt 0,092
(92 Strategien).

**Nachtrag (26.11.2026, 10.000 Zufallsdurchläufe):** 16 Strategien robust auf 200 Werten
(Liste in Erkenntnis 37): alle Connors-/QS-Rückkaufregeln und die Saison Oktober–April.
Von den Neuen der letzten Wochen sind robust: Connors Double 7s, QS 5-Tage-Tief + Zeitstopp,
Six-Month Cycle MACD. Pre-Holiday (2 Tage vorher) bleibt 2/4 (verfehlt Gewinnjahre und
Trennjahre).

**Nachtrag (29.11.2026):** Neue Strategien auf 200 Werten: SR Trend, BB Breakout und Last
Stochastic jeweils 0/4 (nur Long 3/4), CVR3 VIX 0/4 bis 1/4. Bei allen scheitert der
Zufallstest echt. Es bleiben 16 robuste Strategien; die Holm-Untergrenze liegt bei 0,011
(110 Strategien).

**Nachtrag (06.12.2026):** Neue Strategien auf 200 Werten: WunderTrading Keltner + DMI,
tbiktag Delta-RSI und ChartSchool MACD-Nullkreuz + Swing samt Vergleichen – alle nicht robust.
Faber Sektor-Rotation nur auf den 9 Sektor-ETFs getestet, ebenfalls nicht robust.

**Nachtrag (13.12.2026):** Neue Strategien auf 200 Werten: Mizuki32 Ichimoku Basic, Philakone
55 EMA, Davin 10/200 Pullback und ChartSchool Trend-Quantifizierung samt Vergleichen – alle
nicht robust.

## Momentum-Filter (Aktienauswahl)

```bash
python -m strategy_lab.momentum_filter   # nach run_all; schreibt results/momentum_filter.csv
```

Vor jede reine Long-Strategie (Tages-/Wochenkerzen, ganze SWING-Liste) wird ein
Momentum-Filter geschaltet: Ein Trade bleibt nur, wenn die Aktie am Vortag (Wochen-
strategien: in der Vorwoche) das Kriterium erfüllt. Sieben Kriterien mit Standardwerten
aus der Literatur, nicht optimiert: über SMA200 · 12-1-Monats-Rendite > 0 · 12-1-Rendite in
der oberen Hälfte der Liste · 6-Monats-Rendite in der oberen Hälfte · 6 Monate besser als
SPY · höchstens 10 % unter dem 52-Wochen-Hoch · Dual Momentum (relativ + absolut).
Kontrolle: Zufallstest mit 5.000 Durchläufen, zufällige Einstiege **nur an Tagen, an denen
derselbe Filter erfüllt ist**, Holm-Korrektur über alle 96 Kombinationen.

**Ergebnis (Stand 13.10.2026):**
1. **Der Filter macht aus keiner Strategie eine robuste.** Alle Trendfolge- und
   Wochenstrategien bleiben auch mit Filter nicht besser als zufällige Einstiege in
   dieselben Momentum-Aktien. Robust bleiben nur *Connors RSI(2)*, *QS 3 Swing-Regeln* und
   die „roter Tag“-Vergleiche – mit jedem Filter.
2. **Bei den robusten Mean-Reversion-Strategien hilft relatives Momentum etwas:**
   12-1-Rendite in der oberen Hälfte hebt *Connors RSI(2)* von 1,77 auf 1,95 und
   *QS 3 Swing-Regeln* von 1,40 auf 1,58 (Rücksetzer bei starken Aktien kaufen). Bei QS
   ist der Unterschied zwischen behaltenen und weggefilterten Trades klar (90-%-Intervall
   +0,22 bis +0,46), bei Connors knapp (+0,06 bis +0,86). Aber: rund ein Drittel bis die
   Hälfte der Trades fällt weg, die **Summe der Gewinne sinkt** (Connors 932 % statt
   1.143 %, QS 4.130 % statt 6.104 %). In den letzten 5 Jahren bringt der Filter bei Connors
   nichts (1,86 mit und ohne).
3. **Am meisten im Schnitt bringen 6-Monats-Kriterien** (relativ zur Liste oder besser als
   SPY: Ø +0,14 bis +0,16 PF, bei 92–100 % der Strategien positiv). Der Großteil davon steckt
   aber schon im Zufallstest mit Filter (Ø +0,15 bis +0,19) – es ist der allgemeine
   Momentum-Effekt, kein besseres Timing der Strategien.
4. **Nähe zum 52-Wochen-Hoch schadet** (Ø −0,10). Absolutes Momentum und SMA200 ändern kaum
   etwas (+0,04 / +0,05).
5. Wochenstrategien schwanken mit Filter stark (−0,5 bis +0,8), weil oft nur 200–500 Trades
   übrig bleiben – dort keine Schlüsse ziehen.

Vorsicht: Die Bootstrap-Vergleiche in Punkt 2 wurden nach Sicht der Ergebnisse für die
besten Filter gerechnet und sind daher optimistisch.

## Großer Test: 200 Werte aus S&P 500 und DAX

```bash
python -m strategy_lab.big_test   # ca. 25 Min.; schreibt results/big/
```

Universum (`universe.py`): alle **40 DAX-Werte** + **160 S&P-500-Werte**, zufällig gezogen
je GICS-Sektor (Seed 2026) – also nicht nach Erfolg ausgesucht. Alle Tages-/Wochen-
strategien, gleiche Kosten, gleiche Robustheits-Kriterien. Grenze: heutige Indexmitglieder
(Survivorship-Bias bleibt), Bärenmarkt-Regel weiter über SPY.

| Strategie | PF 26 Werte | PF 200 Werte | PF letzte 5 J. | Gewinnjahre | PF Strategie / Zufall | Urteil |
|---|---|---|---|---|---|---|
| ChartSchool Slope Performance Trend (1M) | 10,11 | **5,85** | 5,88 | 95 % | 6,41 / 6,30 | nein (3/4) |
| Vergleich: nur 12-Monats-Steigung des Kurses (1M) | 6,49 | **5,58** | 5,22 | 91 % | 5,92 / 5,60 | nein (3/4) |
| ChartArt MACD + SMA200 (1d, nur Long) | 6,32 | **5,41** | 4,38 | 95 % | 5,99 / 7,35 | nein (3/4) |
| ChartArt MACD + Stochastik (1d, nur Long) | 3,55 | **4,51** | 3,57 | 91 % | 4,95 / 6,02 | nein (3/4) |
| ChartArt Bollinger + RSI (1d, nur Long) | 5,08 | **4,05** | 3,79 | 95 % | 5,04 / 4,59 | nein (3/4) |
| ChartArt Stochastik + RSI (1d, nur Long) | 3,72 | **3,38** | 3,25 | 91 % | 3,69 / 3,18 | nein (3/4) |
| Vergleich: nur EMA50 über EMA200 (1d) | 4,21 | **3,03** | 2,66 | 77 % | 3,32 / 4,12 | nein (3/4) |
| Sy Harding Six-Month Cycle MACD (1d) | 2,90 | **3,02** | 2,41 | 82 % | 3,05 / 2,40 | robust |
| Vergleich: Saison 16.10.–20.04. ohne MACD (1d) | 2,79 | **3,02** | 2,37 | 82 % | 2,99 / 2,39 | robust |
| Weinstein Stufe 2 (1w) | 4,21 | **2,92** | 2,49 | 86 % | 3,17 / 3,53 | nein (3/4) |
| ChartArt Golden Cross (1d) | 4,26 | **2,86** | 2,87 | 82 % | 3,22 / 3,71 | nein (3/4) |
| Vergleich: Stufe 2 ohne rel. Stärke (1w) | 3,84 | **2,84** | 2,53 | 82 % | 3,10 / 3,47 | nein (3/4) |
| ChartSchool Trend-Quantifizierung 4×PPO (1d) | 3,94 | **2,81** | 2,38 | 73 % | 3,13 / 3,73 | nein (3/4) |
| TradeDots Kurs + Volumen-Ausbruch (1d) | 4,56 | **2,62** | 2,55 | 82 % | 2,91 / 3,50 | nein (3/4) |
| Vergleich: RSI kreuzt 30/70 (1d, nur Long) | 2,26 | **2,53** | 2,83 | 91 % | 2,52 / 2,31 | nein (3/4) |
| Vergleich: 60-Tage-Ausbruch ohne Volumen (1d) | 3,56 | **2,48** | 2,11 | 73 % | 2,69 / 3,04 | nein (3/4) |
| ChartArt MACD + SMA200 (1d) | 2,40 | **2,22** | 1,57 | 91 % | 1,89 / 5,35 | nein (3/4) |
| Vergleich: Kurs kreuzt SMA200 (1d) | 2,75 | **2,13** | 1,91 | 77 % | 2,26 / 2,11 | nein (3/4) |
| Moving Momentum (1d, nur Long) | 2,91 | **2,06** | 1,56 | 73 % | 2,33 / 2,51 | nein (3/4) |
| Squeeze + EMA21/34 (1w) | 2,42 | **1,97** | 1,78 | 77 % | 2,11 / 2,29 | nein (3/4) |
| Vergleich: EMA21/34 ohne Squeeze (1w) | 2,40 | **1,94** | 1,65 | 77 % | 2,15 / 2,25 | nein (3/4) |
| Philakone 55 EMA (1d, nur Long) | 2,26 | **1,85** | 1,44 | 77 % | 1,94 / 2,15 | nein (3/4) |
| Vergleich: jedes EMA21/55-Kreuz (1d, nur Long) | 2,23 | **1,81** | 1,40 | 77 % | 1,91 / 2,12 | nein (3/4) |
| Mizuki32 Ichimoku Basic (1d, nur Long) | 2,16 | **1,74** | 1,39 | 77 % | 1,82 / 2,01 | nein (3/4) |
| TradeChartist BB Breakout (1d, nur Long) | 2,15 | **1,74** | 1,36 | 77 % | 1,80 / 1,98 | nein (3/4) |
| ChartSchool Last Stochastic (1d, nur Long) | 1,89 | **1,67** | 1,55 | 77 % | 1,70 / 1,64 | nein (3/4) |
| Vergleich: 6-Wochen-Hoch-Ausbruch (1w) | 2,66 | **1,67** | 1,44 | 73 % | 1,81 / 2,01 | nein (3/4) |
| TradingLab Bollinger + RSI (1d, nur Long) | 2,02 | **1,59** | 2,18 | 91 % | 1,63 / 1,44 | nein (3/4) |
| Vergleich: umgekehrte Saison 20.04.–16.10. (1d) | 2,26 | **1,57** | 1,37 | 73 % | 1,86 / 2,39 | nein (2/4) |
| KivancOzbilgic SuperTrend (1d, nur Long) | 1,73 | **1,55** | 1,31 | 73 % | 1,62 / 1,70 | nein (3/4) |
| Vergleich: reines MACD-Nullkreuz (1d, nur Long) | 1,89 | **1,55** | 1,33 | 73 % | 1,61 / 1,69 | nein (3/4) |
| Vergleich: SR-Trendwechsel ohne Ausbruch (1d, nur Long) | 1,87 | **1,52** | 1,26 | 77 % | 1,58 / 1,73 | nein (3/4) |
| pmk07 SR Trend (1d, nur Long) | 1,87 | **1,52** | 1,27 | 77 % | 1,58 / 1,76 | nein (3/4) |
| QS/Connors %b 3 Tage (1d) | 1,89 | **1,51** | 1,33 | 82 % | 1,58 / 1,18 | robust |
| Trade Pro Ichimoku (1d, nur Long) | 1,75 | **1,49** | 1,32 | 77 % | 1,69 / 2,16 | nein (3/4) |
| Wochen-Ausbruch + MACD-Ausstieg (1w) | 1,88 | **1,49** | 1,36 | 68 % | 1,54 / 1,93 | nein (2/4) |
| Connors RSI(2) (1d) | 1,77 | **1,47** | 1,24 | 82 % | 1,52 / 1,17 | robust |
| Vergleich: Kurs kreuzt SMA55 (1d, nur Long) | 1,68 | **1,47** | 1,24 | 77 % | 1,49 / 1,53 | nein (3/4) |
| QS/Connors RSI(5) 30/50 (1d) | 1,61 | **1,46** | 1,19 | 82 % | 1,52 / 1,24 | robust |
| Vergleich: nur Tenkan/Kijun-Kreuz (1d, nur Long) | 1,68 | **1,46** | 1,27 | 82 % | 1,51 / 1,55 | nein (3/4) |
| Vergleich: 10/200-Rücksetzer ohne Dip-Kauf (1d) | 1,64 | **1,45** | 1,22 | 82 % | 1,45 / 1,48 | nein (3/4) |
| QS/Connors R3 (1d) | 1,64 | **1,43** | 1,17 | 82 % | 1,47 / 1,20 | robust |
| Davin 10/200 Pullback + Dip (1d) | 1,50 | **1,41** | 1,33 | 91 % | 1,41 / 1,45 | nein (2/4) |
| QS/Connors 3 Tage tiefere Hochs/Tiefs (1d) | 1,46 | **1,41** | 1,27 | 82 % | 1,48 / 1,18 | robust |
| Vergleich: Stochastik(39) kreuzt 50 (1d, nur Long) | 1,58 | **1,41** | 1,29 | 73 % | 1,42 / 1,47 | nein (3/4) |
| KivancOzbilgic MACD ReLoaded (1d, nur Long) | 1,55 | **1,39** | 1,30 | 73 % | 1,46 / 1,53 | nein (3/4) |
| Connors Double 7s (1d) | 1,48 | **1,38** | 1,17 | 82 % | 1,41 / 1,28 | robust |
| QS/Connors 4 von 5 Tagen runter (1d) | 1,55 | **1,38** | 1,20 | 82 % | 1,42 / 1,18 | robust |
| Vergleich: lineare RSI-Steigung (1d, nur Long) | 1,48 | **1,38** | 1,32 | 82 % | 1,42 / 1,42 | nein (3/4) |
| Glow Ribbon Flip (1d, nur Long) | 1,45 | **1,37** | 1,19 | 77 % | 1,41 / 1,53 | nein (3/4) |
| QS/Connors Double 5 (1d) | 1,36 | **1,34** | 1,18 | 82 % | 1,36 / 1,22 | robust |
| Turtles tmr0 (1d, nur Long) | 1,67 | **1,34** | 1,21 | 73 % | 1,36 / 1,52 | nein (3/4) |
| WunderTrading Keltner + DMI (1d) | 1,18 | **1,33** | 1,15 | 68 % | 1,30 / 1,63 | nein (2/4) |
| Vergleich: EMA21/34 ohne Squeeze (1d) | 1,49 | **1,32** | 1,20 | 73 % | 1,32 / 1,40 | nein (3/4) |
| Vergleich: nur Keltner-Ausbruch (1d) | 1,17 | **1,32** | 1,25 | 73 % | 1,30 / 1,54 | nein (3/4) |
| QS 3 Swing-Regeln (1d) | 1,39 | **1,29** | 1,20 | 95 % | 1,35 / 1,18 | robust |
| Vergleich: MACD-Histogramm kreuzt 0 (1d, nur Long) | 1,42 | **1,29** | 1,24 | 82 % | 1,32 / 1,35 | nein (3/4) |
| EMA200 + RSI + Engulfing (1d) | 1,43 | **1,28** | 1,12 | 68 % | 1,35 / 1,62 | nein (2/4) |
| Squeeze + EMA21/34 (1d) | 1,40 | **1,27** | 1,16 | 77 % | 1,29 / 1,43 | nein (3/4) |
| Vergleich: 5-Tage-Tief ohne Zeitstopp (1d) | 1,30 | **1,27** | 1,18 | 86 % | 1,32 / 1,18 | robust |
| Vergleich: Moving Momentum ohne Stochastik (1d) | 1,82 | **1,27** | 1,16 | 68 % | 1,27 / 2,26 | nein (2/4) |
| ChartSchool MACD-Nullkreuz + Swing (1d, nur Long) | 1,45 | **1,26** | 1,11 | 68 % | 1,24 / 1,40 | nein (2/4) |
| ChartSchool Stochastic Pop (1d, nur Long) | 1,34 | **1,26** | 1,32 | 82 % | 1,28 / 1,40 | nein (3/4) |
| Financial Wisdom Pullback (1d) | 0,89 | **1,26** | 1,00 | 64 % | 1,33 / 1,47 | nein (1/4) |
| QS 5 Regeln (1d) | 1,33 | **1,26** | 1,16 | 86 % | 1,30 / 1,18 | robust |
| QuantNomad Heikin-Ashi PSAR (1d, nur Long) | 1,44 | **1,25** | 1,16 | 77 % | 1,27 / 1,38 | nein (3/4) |
| Vergleich: Kurs kreuzt EMA20 (1d, nur Long) | 1,38 | **1,25** | 1,16 | 77 % | 1,25 / 1,31 | nein (3/4) |
| Vergleich: grüne Kerze > EMA200 (1d) | 1,33 | **1,25** | 1,12 | 77 % | 1,32 / 1,61 | nein (3/4) |
| Moving Momentum (1d) | 1,67 | **1,24** | 1,03 | 55 % | 1,28 / 2,22 | nein (2/4) |
| ChartSchool Pre-Holiday (2 Tage vorher, 1d) | 1,14 | **1,23** | 1,07 | 68 % | 1,25 / 1,11 | nein (3/4) |
| Vergleich: Fraktal-Ausbruch ohne Trendfilter (1d) | 1,29 | **1,23** | 1,18 | 77 % | 1,27 / 1,27 | nein (3/4) |
| Vergleich: Kauf nach rotem Tag (1d) | 1,27 | **1,23** | 1,13 | 82 % | 1,26 / 1,18 | robust |
| Vergleich: PSAR auf normalen Kerzen (1d, nur Long) | 1,36 | **1,23** | 1,13 | 77 % | 1,24 / 1,36 | nein (3/4) |
| SerdarYILMAZ AO+Stoch+RSI+ATR (1d, nur Long) | 1,01 | **1,22** | 1,20 | 77 % | 1,28 / 1,15 | nein (3/4) |
| Vergleich: roter Tag > SMA200 (1d) | 1,25 | **1,20** | 1,10 | 77 % | 1,22 / 1,14 | robust |
| QS 5-Tage-Tief + Zeitstopp (1d) | 1,18 | **1,19** | 1,13 | 86 % | 1,22 / 1,14 | robust |
| tbiktag Delta-RSI (1d, nur Long) | 1,29 | **1,18** | 1,12 | 73 % | 1,20 / 1,30 | nein (2/4) |
| ChartArt Fractal Breakout (1d) | 1,10 | **1,14** | 1,12 | 82 % | 1,15 / 1,14 | nein (3/4) |
| Bollinger %B + MFI (1d, nur Long) | 1,35 | **1,12** | 1,15 | 64 % | 1,13 / 1,34 | nein (2/4) |
| Vergleich: Umkehrtag im Aufwärtstrend (1d) | 1,22 | **1,11** | 1,05 | 73 % | 1,16 / 1,32 | nein (3/4) |
| Trade Pro Ichimoku (1d) | 1,13 | **1,10** | 0,99 | 68 % | 1,01 / 2,28 | nein (1/4) |
| Connors CVR3 VIX (VIX-Stop, 1d, nur Long) | 1,09 | **1,08** | 1,00 | 68 % | 1,09 / 1,18 | nein (1/4) |
| Philakone 55 EMA (1d) | 1,24 | **1,08** | 0,92 | 55 % | 1,08 / 1,97 | nein (1/4) |
| Vergleich: jedes EMA21/55-Kreuz (1d) | 1,26 | **1,08** | 0,92 | 55 % | 1,09 / 1,94 | nein (1/4) |
| Mizuki32 Ichimoku Basic (1d) | 1,22 | **1,05** | 0,93 | 55 % | 1,06 / 1,87 | nein (1/4) |
| TradeChartist BB Breakout (1d) | 1,19 | **1,04** | 0,90 | 55 % | 1,05 / 1,86 | nein (0/4) |
| Vergleich: nur Bollinger 30 (1d) | 0,94 | **1,04** | 1,05 | 64 % | 1,06 / 1,47 | nein (1/4) |
| TradingLab Bollinger + RSI (1d) | 0,81 | **1,03** | 1,09 | 59 % | 1,09 / 1,52 | nein (0/4) |
| ChartSchool Last Stochastic (1d) | 1,04 | **1,02** | 1,06 | 45 % | 1,02 / 1,62 | nein (0/4) |
| Vergleich: Kurs kreuzt SMA55 (1d) | 1,11 | **1,02** | 0,93 | 59 % | 1,02 / 1,46 | nein (0/4) |
| Vergleich: nur Stochastik 20/80 + ATR (1d) | 0,96 | **1,02** | 1,01 | 59 % | 1,05 / 1,15 | nein (1/4) |
| Vergleich: nur Tenkan/Kijun-Kreuz (1d) | 1,11 | **1,02** | 0,98 | 50 % | 1,03 / 1,49 | nein (0/4) |
| Vergleich: reines MACD-Nullkreuz (1d) | 1,17 | **1,02** | 0,97 | 50 % | 1,04 / 1,61 | nein (0/4) |
| Connors CVR3 VIX (3 Tage, 1d) | 0,97 | **1,01** | 0,85 | 50 % | 0,99 / 1,13 | nein (0/4) |
| Connors CVR3 VIX (VIX-Stop, 1d) | 1,00 | **1,01** | 0,92 | 55 % | 1,02 / 1,19 | nein (0/4) |
| EMA50 Pullback (1d) | 1,13 | **1,01** | 0,91 | 48 % | 0,97 / 1,64 | nein (0/4) |
| Glow Ribbon Flip (1d) | 1,07 | **1,01** | 0,98 | 45 % | 0,98 / 1,51 | nein (0/4) |
| Vergleich: Stochastik(39) kreuzt 50 (1d) | 1,09 | **1,01** | 1,01 | 59 % | 1,01 / 1,42 | nein (0/4) |
| KivancOzbilgic SuperTrend (1d) | 1,06 | **1,00** | 0,94 | 45 % | 1,02 / 1,64 | nein (0/4) |
| Vergleich: lineare RSI-Steigung (1d) | 1,01 | **1,00** | 1,06 | 55 % | 1,02 / 1,41 | nein (0/4) |
| Crabel NR7 (Schluss Einstiegstag, 1d) | 1,07 | **0,99** | 0,96 | 45 % | 1,01 / 1,06 | nein (0/4) |
| Crabel NR7 (erster Gewinn-Schluss, 1d) | 1,07 | **0,99** | 0,95 | 41 % | 1,01 / 1,06 | nein (0/4) |
| Donchian 50 + MACD (1d) | 1,14 | **0,99** | 0,81 | 59 % | 0,95 / 1,77 | nein (0/4) |
| SerdarYILMAZ AO+Stoch+RSI+ATR (1d) | 0,85 | **0,99** | 1,02 | 45 % | 1,05 / 1,15 | nein (0/4) |
| Turtles tmr0 (1d) | 1,14 | **0,99** | 0,93 | 45 % | 0,97 / 1,47 | nein (0/4) |
| Vergleich: Donchian 50 ohne MACD (1d) | 1,14 | **0,99** | 0,82 | 59 % | 0,95 / 1,77 | nein (0/4) |
| Vergleich: SR-Trendwechsel ohne Ausbruch (1d) | 1,16 | **0,99** | 0,91 | 50 % | 1,01 / 1,66 | nein (0/4) |
| Vergleich: VIX 10 % über/unter SMA10 (VIX-Stop, 1d) | 0,99 | **0,99** | 0,98 | 50 % | 1,01 / 1,20 | nein (0/4) |
| pmk07 SR Trend (1d) | 1,14 | **0,99** | 0,92 | 45 % | 1,00 / 1,68 | nein (0/4) |
| Vergleich: Ausbruch aus jedem Vortag (Schluss Einstiegstag, 1d) | 1,01 | **0,98** | 0,97 | 27 % | 0,97 / 1,06 | nein (0/4) |
| Vergleich: EMA21-Kreuz, fester Stop (1d) | 1,03 | **0,98** | 1,00 | 59 % | 0,97 / 1,22 | nein (0/4) |
| Vergleich: nur Schluss über/unter Wolke (1d) | 0,99 | **0,98** | 1,01 | 41 % | 0,95 / 1,59 | nein (0/4) |
| Vergleich: Ausbruch aus jedem Vortag (erster Gewinn-Schluss, 1d) | 1,01 | **0,97** | 0,97 | 18 % | 0,96 / 1,08 | nein (0/4) |
| Vergleich: MACD-Histogramm kreuzt 0 (1d) | 1,01 | **0,97** | 1,02 | 36 % | 0,99 / 1,35 | nein (0/4) |
| Vergleich: normales Wochenende Fr→Mo (1d) | 1,02 | **0,97** | 0,94 | 50 % | 0,98 / 1,06 | nein (0/4) |
| QuantNomad Heikin-Ashi PSAR (1d) | 1,05 | **0,96** | 0,97 | 32 % | 0,95 / 1,36 | nein (0/4) |
| Vergleich: Kurs kreuzt EMA20 (1d) | 1,03 | **0,96** | 0,97 | 45 % | 0,95 / 1,28 | nein (0/4) |
| Vergleich: Stochastik-Kreuz ohne ADX/Volumen (1d) | 1,09 | **0,96** | 0,94 | 41 % | 0,94 / 1,37 | nein (0/4) |
| ChartSchool MACD-Nullkreuz + Swing (1d) | 0,96 | **0,95** | 0,94 | 36 % | 0,94 / 1,37 | nein (0/4) |
| KivancOzbilgic MACD ReLoaded (1d) | 1,00 | **0,95** | 0,97 | 27 % | 0,98 / 1,51 | nein (0/4) |
| Vergleich: PSAR auf normalen Kerzen (1d) | 0,99 | **0,95** | 0,95 | 23 % | 0,94 / 1,35 | nein (0/4) |
| Bollinger %B + MFI (1d) | 1,00 | **0,93** | 0,92 | 36 % | 0,87 / 1,33 | nein (0/4) |
| ChartSchool Pre-Holiday (1 Tag vorher, 1d) | 0,94 | **0,93** | 0,65 | 41 % | 0,92 / 1,06 | nein (0/4) |
| Vergleich: jede MACD-Kreuzung (1d) | 0,95 | **0,93** | 0,98 | 36 % | 0,94 / 1,36 | nein (0/4) |
| tbiktag Delta-RSI (1d) | 0,95 | **0,93** | 0,95 | 14 % | 0,92 / 1,30 | nein (0/4) |
| Vergleich: nur %B 0,8/0,2 + SAR (1d) | 1,06 | **0,92** | 0,96 | 18 % | 0,91 / 1,31 | nein (0/4) |
| ChartSchool Stochastic Pop & Drop (1d) | 0,91 | **0,89** | 0,90 | 23 % | 0,90 / 1,35 | nein (0/4) |
| Vergleich: RSI kreuzt 30/70 (1d) | 0,59 | **0,78** | 0,88 | 32 % | 0,77 / 2,68 | nein (0/4) |
| ChartArt Stochastik + RSI (1d) | 0,49 | **0,63** | 0,72 | 36 % | 0,69 / 4,04 | nein (0/4) |
| Vergleich: nur Bollinger-Kreuz (1d) | 0,39 | **0,45** | 0,44 | 23 % | 0,54 / 4,69 | nein (0/4) |
| ChartArt Bollinger + RSI (1d) | 0,24 | **0,34** | 0,51 | 23 % | 0,44 / 7,19 | nein (0/4) |
| ChartArt MACD + Stochastik (1d) | 0,05 | **0,15** | 0,63 | 9 % | 0,17 / 14,25 | nein (0/4) |

*Tabelle Stand 13.12.2026: neu Ichimoku Basic (Mizuki32), Philakone 55 EMA, Davin 10/200 Pullback, Trend-Quantifizierung (ChartSchool) samt Vergleichen.*

**Ergebnis (Stand 13.10.2026):**
1. **Alle Profit-Faktoren sinken** gegenüber der kleinen Liste (z. B. Squeeze 1w 2,54 → 1,97,
   Connors 1,77 → 1,47, QS 1,40 → 1,29) – die 26 Werte mit vielen Tech-Gewinnern waren zu
   günstig.
2. **Das Urteil bleibt gleich:** robust sind nur *Connors RSI(2)*, *QS 3 Swing-Regeln* und
   die beiden „roter Tag“-Vergleiche. Alle Trend-/Wochenstrategien sind schlechter als
   zufällige Einstiege mit gleicher Haltedauer.
3. **Verlierer werden sichtbar:** *EMA50 Pullback*, *Glow Ribbon (Long+Short)* und
   *Donchian 50 + MACD* liegen bei PF ≈ 1,0, zuletzt darunter.
4. **Die robusten Strategien sind zuletzt schwächer:** Connors 1,24 und QS 1,20 in den
   letzten 5 Jahren (gesamt 1,47 / 1,29).
5. **DAX schwächer als USA:** Connors 1,34 (DAX) vs. 1,50 (USA), QS 1,07 vs. 1,36.
6. **Momentum-Filter** (`results/big/momentum_filter.csv`, 5.000 Zufallsdurchläufe): relatives
   12-1-Momentum hebt Connors auf 1,53 und QS auf 1,37 – deutlich weniger als auf der kleinen
   Liste, bei 20–40 % weniger Gesamtgewinn. Keine Trend-/Wochenstrategie wird mit einem Filter
   besser als zufällige Einstiege in dieselben Momentum-Aktien.

## Connors RSI(2) mit Stop-Loss

```bash
python -m strategy_lab.connors_stops   # schreibt results/connors_stops.csv
```

Das Original hat keinen Stop. Getestet (vorab festgelegt): Stop 5 % / 10 % unter Einstieg,
2 / 3 ATR(14) unter Einstieg, Zeit-Stop nach 10 Handelstagen. Der Ausstieg „Schluss > SMA5“
bleibt immer aktiv; Preis-Stops werden ab dem Folgetag über das Tagestief geprüft, Kurslücken
zur Eröffnung gefüllt.

| 200 Werte | PF | Ø je Trade | Summe | 1-%-Quantil | Stop-Ausstiege | PF letzte 5 J. | Urteil |
|---|---|---|---|---|---|---|---|
| ohne Stop (Original) | **1,47** | +0,49 % | 6.880 % | −12,4 % | – | 1,24 | robust |
| Zeit-Stop 10 Tage | 1,45 | +0,48 % | 6.741 % | −12,3 % | 2,9 % | 1,23 | robust |
| Stop 10 % | 1,38 | +0,42 % | 5.906 % | −10,0 % | 5,2 % | 1,20 | robust |
| Stop 3 ATR | 1,33 | +0,40 % | 5.605 % | −11,1 % | 10,2 % | 1,16 | robust |
| Stop 2 ATR | 1,27 | +0,33 % | 4.864 % | −9,1 % | 20,0 % | 1,11 | robust |
| Stop 5 % | 1,26 | +0,30 % | 4.380 % | −6,5 % | 18,3 % | 1,11 | robust |

**Ergebnis (Stand 13.10.2026):** Jeder Stop **kostet Ertrag** – je enger, desto mehr (Stop 5 %:
PF 1,47 → 1,26, Summe −36 %). Mean-Reversion kauft Schwäche; ein enger Stop verkauft genau
die Trades, die sich danach erholen. Dafür werden die großen Einzelverluste kleiner (1-%-
Quantil −12,4 % → −6,5 %). Der summierte Drawdown sinkt **nicht** (mehr, kleinere Verluste in
Serie). **Kurslücken umgeht kein Stop:** Crashs über Nacht (z. B. OXY 2020 −53 %) werden zur
Eröffnung gefüllt. Alle Varianten bleiben robust. Bester Kompromiss: **Stop 10 %** (PF 1,38,
begrenzt die Verluste, 5 % der Trades gestoppt) oder kein Preis-Stop und stattdessen kleine
Positionen. Auf 26 Werten gleiches Bild (Original 1,77, Stop 10 % 1,55, Stop 5 % 1,41).

## Connors RSI(2) als Portfolio mit Kapitalgrenze (alle S&P-500-Werte)

```bash
python -m strategy_lab.portfolio   # schreibt results/portfolio/ (summary, yearly, equity, trades)
```

Alle 503 aktuellen S&P-500-Werte (499 mit genug Historie), seit 2005. Höchstens N Positionen,
jede 1/N des Depotwerts, Kauf/Verkauf zum Schluss, bei zu vielen Signalen niedrigster
RSI(2) zuerst. Barbestand ohne Zins. Kosten 0,01 % je Seite.

| Variante | Rendite p. a. | Max. Drawdown | Sharpe | 2008 | 2022 | Letzte 5 J. p. a. | Investiert |
|---|---|---|---|---|---|---|---|
| N=5, ohne Stop | 20,4 % | −35,6 % | 1,12 | −10,1 % | +10,7 % | 13,7 % | 80 % |
| N=5, Stop 10 % | 20,0 % | −29,3 % | 1,15 | −13,7 % | +15,2 % | 13,8 % | 80 % |
| N=10, ohne Stop | 15,4 % | −29,7 % | 1,01 | −20,1 % | +2,3 % | 11,2 % | 71 % |
| N=10, Stop 10 % | 14,4 % | −28,3 % | 1,00 | −22,9 % | −3,1 % | 8,5 % | 71 % |
| **N=20, ohne Stop** | **14,0 %** | **−19,6 %** | **1,09** | −5,2 % | −7,3 % | 12,4 % | 58 % |
| N=20, Stop 10 % | 12,0 % | −22,2 % | 0,98 | −14,8 % | −14,1 % | 10,4 % | 58 % |
| N=10, Kosten 0,05 % je Seite | 11,4 % | −31,5 % | 0,79 | −21,6 % | −0,4 % | 7,3 % | 71 % |
| Vergleich: gleichgewichtet halten, gleiche Werte | 14,4 % | −52,1 % | 0,77 | −31,9 % | −11,8 % | 12,2 % | 100 % |
| Vergleich: SPY halten (ohne Dividenden) | 9,0 % | −56,5 % | 0,55 | −38,3 % | −19,5 % | 12,4 % | 100 % |

**Ergebnis (Stand 13.10.2026):**
1. **Gleiche Rendite wie Halten, aber deutlich weniger Risiko.** Fairer Maßstab ist das
   gleichgewichtete Halten derselben Werte (gleicher Survivorship-Bias): Connors mit 10–20
   Positionen bringt 14–15 % p. a. wie das Halten (14,4 %), aber mit halbem Drawdown
   (−20 bis −30 % statt −52 %), nur 58–71 % der Zeit investiert und besserem Sharpe.
2. **Die absolute Rendite ist zu günstig:** heutige Indexmitglieder seit 2005
   (Survivorship-Bias) – darum nur relativ zum gleichgewichteten Halten vergleichen.
3. **Die Auswahl nach niedrigstem RSI(2) bringt nichts:** zufällige Auswahl unter den
   Kandidaten ergibt gleich viel (N=10: 15,0–18,9 % über 8 Zufallsläufe, RSI-Auswahl 15,4 %).
   Die Unterschiede zwischen N=5/10/20 sind daher vor allem Zufall und Konzentration.
4. **Kosten sind entscheidend:** 0,05 % statt 0,01 % je Seite kostet 4 Prozentpunkte p. a.
   Ausführung in der Schlussauktion (Market-on-Close) ohne Spread ist Pflicht.
5. **Stop 10 % lohnt sich im Portfolio nicht** (außer leicht bei N=5).
6. **Zuletzt schwächer:** letzte 5 Jahre 11–14 % p. a. – etwa wie Halten (12,2 %), 2026 bisher
   bei N=10 ±0 %.
7. Empfehlung für einen Live-Test: **N=20, ohne Preis-Stop** – geringster Drawdown, bester
   Sharpe, Rendite wie Halten.

## TOP 200 nach Liquidität (monatlich, ohne Blick in die Zukunft)

```bash
python -m strategy_lab.top200   # ~1 Std.; schreibt results/top200/
```

Pool: alle aktuellen S&P-500- und DAX-Werte (~540). Zu jedem Monatsanfang die 200 Werte mit
dem höchsten Ø Tagesumsatz in USD der 63 Handelstage **vor** dem Monat (447 verschiedene Werte
waren seit 2003 mindestens einmal dabei). Ein Trade zählt nur, wenn die Aktie im Monat des
Einstiegs zur TOP 200 gehört. Gleiche Regeln, Kosten und Robustheits-Kriterien.

| Strategie | PF zufällige 200 | PF TOP 200 | PF ganzer Pool | TOP 200 letzte 5 J. | Urteil zufällig | Urteil TOP 200 |
|---|---|---|---|---|---|---|
| Squeeze + EMA21/34 (1w) | 1,97 | **1,85** | 2,10 | 1,57 | nein (3/4) | nein (3/4) |
| Vergleich: EMA21/34 ohne Squeeze (1w) | 1,94 | **1,73** | 1,96 | 1,75 | nein (3/4) | nein (3/4) |
| Vergleich: 6-Wochen-Hoch-Ausbruch (1w) | 1,67 | **1,54** | 1,67 | 1,40 | nein (3/4) | nein (3/4) |
| Connors RSI(2) (1d) | 1,47 | **1,53** | 1,48 | 1,28 | robust | robust |
| Wochen-Ausbruch + MACD-Ausstieg (1w) | 1,49 | **1,38** | 1,51 | 1,30 | nein (2/4) | nein (3/4) |
| Glow Ribbon Flip (1d, nur Long) | 1,37 | **1,31** | 1,37 | 1,17 | nein (3/4) | nein (3/4) |
| QS 3 Swing-Regeln (1d) | 1,29 | **1,31** | 1,32 | 1,22 | robust | robust |
| Vergleich: EMA21/34 ohne Squeeze (1d) | 1,32 | **1,25** | 1,30 | 1,19 | nein (3/4) | nein (2/4) |
| Squeeze + EMA21/34 (1d) | 1,27 | **1,24** | 1,28 | 1,12 | nein (3/4) | nein (3/4) |
| EMA200 + RSI + Engulfing (1d) | 1,28 | **1,22** | 1,28 | 1,13 | nein (2/4) | nein (3/4) |
| Vergleich: Kauf nach rotem Tag (1d) | 1,23 | **1,22** | 1,25 | 1,13 | robust | robust |
| Vergleich: roter Tag > SMA200 (1d) | 1,20 | **1,21** | 1,22 | 1,11 | robust | robust |
| Vergleich: grüne Kerze > EMA200 (1d) | 1,25 | **1,20** | 1,26 | 1,11 | nein (3/4) | nein (3/4) |
| Vergleich: EMA21-Kreuz, fester Stop (1d) | 0,98 | **0,99** | 0,98 | 0,99 | nein (0/4) | nein (0/4) |
| EMA50 Pullback (1d) | 1,01 | **0,99** | 1,00 | 0,88 | nein (0/4) | nein (0/4) |
| Glow Ribbon Flip (1d) | 1,01 | **0,98** | 1,00 | 0,95 | nein (0/4) | nein (0/4) |
| Vergleich: Donchian 50 ohne MACD (1d) | 0,99 | **0,94** | 0,99 | 0,83 | nein (0/4) | nein (0/4) |
| Donchian 50 + MACD (1d) | 0,99 | **0,93** | 0,99 | 0,83 | nein (0/4) | nein (0/4) |

**Ergebnis (Stand 15.10.2026):**
1. **Das Urteil ändert sich bei keiner Strategie:** robust bleiben nur *Connors RSI(2)*,
   *QS 3 Swing-Regeln* und die beiden „roter Tag“-Vergleiche.
2. **Connors RSI(2) wird mit den liquidesten Werten etwas besser** (1,47 → 1,53, letzte 5
   Jahre 1,24 → 1,28) – Rücksetzer bei großen, viel gehandelten Aktien erholen sich
   zuverlässiger. QS leicht besser (1,29 → 1,31).
3. **Trend- und Wochenstrategien werden schlechter** (Squeeze 1w 1,97 → 1,85, Ausbruch
   1,67 → 1,54): Ihr Gewinn kam zum Teil aus kleineren Werten mit starken Kursläufen.
4. Zufällige 200 und ganzer Pool liegen fast gleich – die bisherige Zufallsauswahl war
   repräsentativ. Die TOP-200-Auswahl ist näher an dem, was live gehandelt wird (große,
   liquide Werte) und vermeidet die nachträgliche Auswahl nach Größe.

## Hedgefonds- und Quant-Strategien (Portfolio-Backtest)

```bash
python -m strategy_lab.quant.run   # ~45 Min.; schreibt results/quant/
```

Neun klassische, regelbasierte Strategien aus Forschung und Fondspraxis (Quellen und Regeln im
Kopf von `quant/strategies.py` und `quant/pairs.py`): Aktien-Momentum (Jegadeesh/Titman, AQR),
Clenow „Stocks on the Move“, niedrige Schwankung (Frazzini/Pedersen), Kurzfrist-Umkehr
(Lehmann), Trendfolge über Anlageklassen (Moskowitz/Ooi/Pedersen – CTAs wie Man AHL), Dual
Momentum (Antonacci), Risk Parity (Bridgewater-Idee), Monatswechsel-Effekt, Paarhandel (Gatev
et al.). Aktien aus der monatlichen TOP 200, Kurse **inkl. Dividenden**, freies Geld verzinst
wie SHY, Kosten 0,05 % (Aktien) bzw. 0,02 % (ETFs) je Umschichtung, seit 2005 bzw. erstem Signal.
Nicht testbar mit freien Daten: Value/Quality (Bilanzdaten), Hochfrequenz/Spezialdaten.

**„Robust“ (vorab festgelegt):** höhere Sharpe-Quote als der Vergleich (Aktien: TOP 200
gleichgewichtet; sonst 60/40 SPY/IEF) · besser in ≥ 3 von 4 Zeitabschnitten · alle
Nachbar-Parameter besser · Aktienauswahl zusätzlich besser als 100 Zufallsportfolios (Holm).

| Strategie | Rendite p. a. | Sharpe | Max. DD | letzte 5 J. p. a. | Sharpe Vergleich | Abschnitte besser | Urteil |
|---|---|---|---|---|---|---|---|
| Aktien-Momentum 12-1 | 20,3 % | 0,72 | -59,9 % | 35,9 % | 0,61 | 4/4 | robust |
| Clenow Stocks on the Move | 10,3 % | 0,57 | -24,8 % | 7,3 % | 0,61 | 1/4 | nein (1/4) |
| Niedrige Schwankung | 9,5 % | 0,58 | -37,9 % | 6,6 % | 0,61 | 2/4 | nein (0/4) |
| Kurzfrist-Umkehr (Wochenverlierer) | 19,2 % | 0,66 | -57,7 % | 19,7 % | 0,61 | 1/4 | nein (2/4) |
| Trendfolge Anlageklassen (TSMOM) | 4,7 % | 0,56 | -11,9 % | 3,6 % | 0,60 | 1/4 | nein (0/3) |
| Dual Momentum GEM | 8,4 % | 0,47 | -35,9 % | 6,8 % | 0,59 | 1/4 | nein (0/3) |
| Risk Parity (All-Weather-Idee) | 5,9 % | 0,64 | -18,9 % | 4,4 % | 0,61 | 2/4 | nein (2/3) |
| Monatswechsel-Effekt SPY | 3,6 % | 0,24 | -14,9 % | 3,0 % | 0,59 | 1/4 | nein (0/3) |
| Paarhandel (Gatev et al.) | 3,2 % | 0,23 | -15,0 % | 3,4 % | 0,59 | 0/4 | nein (0/3) |
| Vergleich: TOP 200 gleichgewichtet | 13,2 % | 0,61 | -57,5 % | 13,6 % | – | – | – |
| Vergleich: 60 % SPY / 40 % IEF | 8,1 % | 0,59 | -32,6 % | 7,2 % | – | – | – |
| Vergleich: SPY | 10,9 % | 0,53 | -55,2 % | 13,1 % | – | – | – |

> **Korrektur (16.10.2026):** Diese Tabelle nutzt heutige Indexmitglieder auch für
> frühere Jahre – spätere Aufsteiger (CVNA, APP, SMCI …) wurden schon vor ihrer Aufnahme
> gekauft. Mit Stichtags-Universum (Abschnitt „Fairer Vergleich“ unten) besteht **keine**
> Strategie mehr, auch Momentum nicht (Sharpe 0,55 statt 0,72).

**Ergebnis (Stand 15.10.2026, vor der Korrektur):**
1. **Nur Aktien-Momentum 12-1 besteht alle Prüfungen** (20,3 % p. a., Sharpe 0,72 vs. 0,61,
   in allen 4 Zeitabschnitten besser, alle Nachbar-Parameter besser, besser als alle 100
   Zufallsportfolios). **Aber:** größter Einbruch −60 % (2008: −47 %), sehr konzentriert auf
   die Gewinner des Moments (2024: +73 %, 2026 bisher +78 %) – Rückschläge wie der
   „Momentum-Crash“ 2009 (+17 % gegenüber +39 % des Markts) gehören dazu.
2. **Kurzfrist-Umkehr** hat eine gute Sharpe (0,66), ist aber nur in 1 von 4 Abschnitten besser.
3. **Risk Parity** hat die beste Sharpe der Mischportfolios (0,64) bei −19 % Einbruch, aber
   nur 5,9 % p. a. – nicht in allen Abschnitten besser als 60/40.
4. **Trendfolge (TSMOM)** schützt am besten (−12 % Einbruch, 2008 positiv), bringt ohne Hebel
   aber nur 4,7 % p. a.; Fonds setzen dafür Hebel ein.
5. Clenow, niedrige Schwankung, Dual Momentum, Monatswechsel und Paarhandel schlagen ihren
   Vergleich nicht. Paarhandel ist seit den 2000ern bekannt und nach Kosten fast ausgereizt.
6. Survivorship-Bias bleibt (Pool = heutige Indexmitglieder) – trifft Momentum vermutlich
   stärker, weil abgestürzte frühere Gewinner fehlen.

## Fairer Vergleich mit Stichtags-Universum (Connors, Momentum, Kombinationen)

```bash
python -m strategy_lab.quant.compare            # Vergleich + 5.000-€-Konto
python -m strategy_lab.quant.run --pit          # 9 Quant-Strategien mit Stichtags-Universum
python -m strategy_lab.quant.momentum_research  # Merkmale der künftigen Momentum-Gewinner
python -m strategy_lab.quant.explore_resid      # explorativ: Residual-Momentum
```

**Stichtags-Universum:** nur US-Werte, jeder erst ab seinem Aufnahmedatum in den S&P 500
(`quant/sp500_aufnahme.csv`, Wikipedia), daraus die monatliche TOP 200 nach Liquidität
(~150–196 Werte). 293 der 503 heutigen Mitglieder kamen erst nach 2005 dazu – ohne diese
Regel kaufte der Test z. B. CVNA, APP oder SMCI Jahre vor ihrem Aufstieg. Später
entfernte Verlierer fehlen weiterhin (Rest-Verzerrung zugunsten aller Long-Strategien).
Alles mit derselben Engine, Kursen inkl. Dividenden, Kosten 0,05 % je Umschichtung.

| Variante | Rendite p. a. | Sharpe | Max. DD | 2008 | letzte 5 J. p. a. | Urteil |
|---|---|---|---|---|---|---|
| Connors RSI(2), 20 Pos. | 9,5 % | 0,74 | -19,6 % | 4,6 % | 7,2 % | nein (2/3) |
| Momentum 12-1, 20 Pos. | 13,9 % | 0,55 | -54,9 % | -42,1 % | 18,9 % | nein (0/3) |
| Momentum + Marktfilter | 11,9 % | 0,55 | -32,6 % | 6,6 % | 1,6 % | nein (1/3) |
| Momentum + Schwankungssteuerung | 11,5 % | 0,54 | -35,2 % | -26,3 % | 13,2 % | nein (0/3) |
| 50 % Momentum + 50 % Connors | 12,2 % | 0,66 | -30,5 % | -21,3 % | 14,0 % | nein (2/3) |
| 50 % Momentum+Filter + 50 % Connors | 11,0 % | 0,67 | -22,0 % | 5,7 % | 5,0 % | nein (2/3) |
| Vergleich: TOP 200 gleichgewichtet | 12,7 % | 0,59 | -55,8 % | -35,9 % | 12,4 % | – |
| Vergleich: SPY | 10,8 % | 0,53 | -55,2 % | -36,8 % | 12,8 % | – |

**9 Quant-Strategien – Sharpe vorher (heutige Mitglieder) und mit Stichtags-Universum:**

| Strategie | Sharpe vorher | Sharpe Stichtag | Rendite p. a. Stichtag | Urteil Stichtag |
|---|---|---|---|---|
| Aktien-Momentum 12-1 | 0,72 | **0,55** | 13,9 % | nein (0/4) |
| Clenow Stocks on the Move | 0,57 | **0,56** | 9,8 % | nein (1/4) |
| Niedrige Schwankung | 0,58 | **0,59** | 9,7 % | nein (1/4) |
| Kurzfrist-Umkehr (Wochenverlierer) | 0,66 | **0,63** | 17,8 % | nein (1/4) |
| Trendfolge Anlageklassen (TSMOM) | 0,56 | **0,55** | 4,7 % | nein (0/3) |
| Dual Momentum GEM | 0,47 | **0,46** | 8,3 % | nein (0/3) |
| Risk Parity (All-Weather-Idee) | 0,64 | **0,63** | 5,9 % | nein (2/3) |
| Monatswechsel-Effekt SPY | 0,24 | **0,23** | 3,5 % | nein (0/3) |
| Paarhandel (Gatev et al.) | 0,23 | **0,24** | 3,3 % | nein (0/3) |

**Merkmale, die künftige Momentum-Gewinner vorhersagen sollen** (Rangkorrelation „IC“ mit
der Folgemonats-Rendite unter den 40 besten 12-1-Werten; 0 = keine Vorhersagekraft):

| Merkmal | Quelle | IC 2005–15 | IC 2016–26 | bestätigt |
|---|---|---|---|---|
| 12-1-Rendite selbst (stärkste Gewinner) | Jegadeesh & Titman 1993 | 0,015 | 0,027 | nein |
| gleichmäßiger Anstieg statt Sprünge (−Informations-Diskretheit) | Da, Gurun & Warachka 2014 'Frog in the Pan' | 0,009 | -0,009 | nein |
| Residual-Momentum: Rendite über dem Markt (Beta-bereinigt) / Restschwankung | Blitz, Huij & Martens 2011 | 0,009 | 0,018 | nein |
| Nähe zum 52-Wochen-Hoch | George & Hwang 2004 | -0,011 | -0,037 | nein |
| 12-1-Rendite / Schwankung (Rendite je Risiko) | Rachev et al. 2007 | 0,006 | 0,008 | nein |
| Trendqualität: R² der Regression über 12 Monate | Clenow 2015 | -0,003 | -0,004 | nein |
| niedrige 12-Monats-Schwankung | Frazzini & Pedersen 2014 | -0,007 | -0,038 | nein |
| kein Umsatzanstieg (−Umsatz 3 M / 12 M) | Lee & Swaminathan 2000 | 0,005 | -0,029 | nein |
| mittelfristiges Momentum 12-7 Monate | Novy-Marx 2012 | 0,022 | 0,000 | nein |
| Momentum des Sektors (Ø 12-1 der Sektor-Werte) | Moskowitz & Grinblatt 1999 | 0,001 | -0,000 | nein |
| kein extremer Tagesgewinn im letzten Monat (−Max-Tagesrendite) | Bali, Cakici & Whitelaw 2011 | 0,005 | -0,026 | nein |
| Rücksetzer im letzten Monat (−1-Monats-Rendite) | Jegadeesh 1990 | -0,002 | 0,001 | nein |

**5.000-€-Konto** (Kosten je Order = 0,02 % + 0,50 $ / Ordergröße):

| Pos. | Variante | Rendite p. a. | Sharpe | Max. DD | letzte 5 J. p. a. |
|---|---|---|---|---|---|
| 3 | Connors RSI(2) | 9,4 % | 0,49 | -31,7 % | -2,1 % |
| 3 | Momentum 12-1 | 20,1 % | 0,61 | -66,3 % | 41,3 % |
| 3 | Momentum + Marktfilter | 17,6 % | 0,60 | -42,4 % | 12,5 % |
| 3 | 50/50 Momentum+Filter / Connors | 14,3 % | 0,64 | -33,2 % | 6,6 % |
| 5 | Connors RSI(2) | 10,0 % | 0,57 | -24,8 % | 1,6 % |
| 5 | Momentum 12-1 | 20,1 % | 0,65 | -59,4 % | 26,7 % |
| 5 | Momentum + Marktfilter | 17,3 % | 0,64 | -38,7 % | 3,8 % |
| 5 | 50/50 Momentum+Filter / Connors | 14,2 % | 0,70 | -29,0 % | 3,9 % |
| 10 | Connors RSI(2) | 7,1 % | 0,45 | -29,6 % | 2,9 % |
| 10 | Momentum 12-1 | 16,2 % | 0,58 | -56,4 % | 22,8 % |
| 10 | Momentum + Marktfilter | 13,8 % | 0,57 | -36,4 % | 2,1 % |
| 10 | 50/50 Momentum+Filter / Connors | 10,8 % | 0,59 | -26,1 % | 3,4 % |

**Ergebnis (Stand 16.10.2026):**
1. **Der Vorsprung von Momentum kam großteils aus der Aktienauswahl mit heutigem Wissen.**
   Mit Stichtags-Universum: 13,9 % statt 20,0 % p. a., Sharpe 0,55 – unter dem
   gleichgewichteten Halten (0,59). Mit Marktfilter halbiert sich der Einbruch (−33 % statt
   −55 %), die Sharpe bleibt 0,55.
2. **Connors RSI(2) ist kaum betroffen** (Sharpe 0,74, Einbruch −20 %, 2008 +4,6 %) und hat
   die beste Rendite je Risiko – aber **sein Vorteil schrumpft**: Sharpe je Abschnitt
   1,05 / 1,08 / 0,46 / 0,47 gegen 0,25 / 0,86 / 0,73 / 0,82 beim Halten. Seit 2016
   schlechter als Halten.
3. **Beste Mischung: 50 % Momentum mit Marktfilter + 50 % Connors** (Sharpe 0,67, Einbruch
   −22 %, 2008 +5,7 %). Die Korrelation der beiden ist nur 0,54 – sie ergänzen sich.
   Nicht „robust“ nach den Regeln (nur 2/4 Abschnitte besser).
4. **Keines der 12 Merkmale sagt die künftigen Gewinner unter den Momentum-Kandidaten
   voraus** (alle IC nahe 0, keines besteht schon die Entdeckungsphase). Am nächsten kommt
   *Residual-Momentum* (Blitz et al.): als eigene Strategie Sharpe 0,66 vs. 0,59, besser
   als 97 % der Zufallsauswahlen, aber nur in 2 von 4 Abschnitten besser – ein Hinweis,
   kein Beweis (`results/quant/explorativ_residual.csv`).
5. **Bei 5.000 €** stehen Momentum-Varianten mit 3–5 Positionen auf dem Papier am besten da,
   sind aber extrem konzentriert (Einbruch −40 bis −66 %) und hängen an einzelnen Werten;
   Connors mit 5 Positionen brachte in den letzten 5 Jahren nur 1,6 % p. a.
6. Nicht testbar mit freien Daten, laut Forschung aber die stärkste Ergänzung zu Momentum:
   **Gewinn-Momentum** (Gewinnüberraschungen, Analysten-Anhebungen; Chan, Jegadeesh &
   Lakonishok 1996) – braucht Gewinn- und Schätzungsdaten.

## Grenzen

- Intraday-Daten von Yahoo: 1 Min nur ~7 Tage, 5/15/30 Min nur ~60 Tage, 1 Std ~2 Jahre.
  Day-Trading-Ergebnisse beruhen deshalb auf kurzen Zeiträumen.
- Video-Regeln sind oft unscharf („nah genug“, „bullische Kursbewegung“). Jede Annahme
  steht im Kopf der jeweiligen Datei unter `strategies/`.
- Treffen Stop und Ziel in derselben Kerze, wird der Stop angenommen (konservativ).
- Yahoo-Schlusskurse sind um Splits, aber nicht um Abspaltungen und Sonderdividenden
  bereinigt; im großen Test gibt es drei solche Fehlsprünge (DB1.DE 2007, MO 2008, WY 2010).
  Sie betreffen 1–3 Trades je Strategie und ändern die Profit-Faktoren um weniger als 0,01.
- **Aufnahme-Verzerrung:** Alle Tests vor dem Abschnitt „Fairer Vergleich mit
  Stichtags-Universum“ nutzen heutige Indexmitglieder auch für frühere Jahre. Das schönt vor
  allem Trend- und Momentum-Strategien (Momentum-Sharpe 0,72 → 0,55); Connors RSI(2) ist
  kaum betroffen (0,74 → 0,74).
- Fundamentaldaten und Marktkapitalisierung (z. B. bei Financial Wisdom) lassen sich mit
  Yahoo-Kursdaten nicht prüfen und wurden weggelassen.
- Nicht getestet: [Tradeciety](https://youtu.be/dDLG5VEVRL8) – Strategie beruht auf
  Ermessen (Dreiecke, Zonen, Fibonacci) und lässt sich nicht eindeutig programmieren.

## Neue Strategie hinzufügen

1. Datei `strategies/<name>.py` mit einer Funktion `run(symbols, ...) -> list[Trade]` anlegen
   (Vorlage: `orb15.py` für Intraday, `ema_rsi_engulf.py` für Tageskerzen).
2. Im Kopf der Datei Quelle (Video, TradingView-Link, Buch), Regeln und eigene Annahmen dokumentieren.
3. In `run_all.py` in `jobs` und `VIDEOS` eintragen und `python -m strategy_lab.run_all` starten.
4. Wo möglich eine **Vergleichs-Variante** ohne das besondere Signal mittesten.

> Keine Anlageberatung. Vergangene Ergebnisse sagen nichts über zukünftige Gewinne aus.
