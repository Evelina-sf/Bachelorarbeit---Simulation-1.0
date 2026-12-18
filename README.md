# Nachhaltige letzte Meile – Monte-Carlo-Simulationsmodell

Streamlit-Anwendung zum simulationsbasierten Vergleich von drei Zustellkonzepten für einen Liefertag mit 160 Paketen:

1. 100 % Haustürlieferung
2. 100 % Paketstationslieferung
3. 50 % Haustür- und 50 % Paketstationslieferung

Die Projektstruktur basiert auf dem früheren Prototyp (`app.py`, `simulation.py`, `parameters.py`) und übernimmt dessen Streamlit-Oberfläche, Ergebnis-Tabs, Verteilungen, Kennzahlen und CSV-Export. Die frühere Platzhalterlogik wurde durch die im Gespräch festgelegten Modellwerte ersetzt.

## Monte-Carlo-Logik

- Einzige variable Eingangsgröße ist die Quote erfolgloser Erstzustellungen.
- Je Simulationslauf wird diese Quote gleichverteilt aus U(0,35; 0,50) gezogen.
- Die Anzahl erfolgloser Erstzustellungen wird anschließend binomial für die jeweilige Zahl der Haustürpakete bestimmt.
- Alle übrigen Modellparameter bleiben fest.
- Die drei Szenarien enthalten jeweils insgesamt 160 Pakete; im Mischkonzept sind es 80 Haustür- und 80 Paketstationspakete.

## Kostenmodell

Die täglichen Fixkosten betragen 8 h × 17,50 €/h Personal + 8 h × 2,25 €/h Fahrzeugbereitstellung = 158,00 €. Hinzu kommen die Kraftstoffkosten aus Fahrzeugkilometern × 10 l/100 km × 1,35 €/l. Die 8 Stunden dienen ausschließlich als Kostenbasis und begrenzen die simulierte Tour nicht.

## Fahrzeugkilometer

- Haustürzustellung: 0,93 km je Paket.
- Paketstation: 0,60 km je Paket.
- Je erfolglosem Erstversuch werden zusätzlich 1,86 km (2 × 0,93 km) angesetzt.

## CO₂e-Abgrenzung

Die CO₂e-Vergleichsgrafik verwendet die sendungsbezogenen TTW-Faktoren aus BPEX (2025, S. 31): 565 g je erfolgreicher Haustürsendung, 660 g je Haustürsendung mit zweitem Zustellversuch und 550 g je Paketstationssendung. Der Wert von 660 g wird als gesamter Wert für die betroffene Sendung verwendet, nicht als zusätzlicher Aufschlag auf 565 g. Zusätzliche Empfängerwege werden separat nach Pkw, ÖPNV, Fahrrad und Fußweg berechnet und nicht in die Zustellfahrzeug-Grafik eingerechnet.

Der Diesel-Emissionsfaktor von 2.540 g CO₂e/l (BPEX 2025, S. 26) wird in der Parameterdokumentation geführt, aber nicht zusätzlich auf die BPEX-Sendungswerte aufgeschlagen, um Doppelzählung unterschiedlicher Emissionsansätze zu vermeiden. Kraftstoffverbrauch wird separat als ökologische Kennzahl ausgewiesen.

## Paketstationen und Empfängerwege

Für die Empfängerwege wird die zusätzliche Gesamtstrecke (Hin- und Rückweg) pro Abholung angesetzt. Der Standardwert beträgt 1,52 km. Die App zeigt für alle vier Verkehrsmittel die Emissionen je Empfängerweg sowie die hochgerechneten Emissionen für 160 bzw. 80 Paketstationssendungen. Der rechnerische Stationsbedarf wird anhand von durchschnittlich 14 Paketen je Station und Tag ermittelt; die Kapazität von 68 Schließfächern je Station ist in den Modellannahmen dokumentiert.

## Installation und Start

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Tests

```bash
pytest -q
```

## GitHub und Streamlit Community Cloud

Alle Dateien dieses Ordners in das gewünschte GitHub-Repository hochladen. In Streamlit Community Cloud das Repository, den Branch und `app.py` als Hauptdatei auswählen. `requirements.txt` enthält die benötigten Pakete.

## Wichtige Modellgrenzen

Keine Routenoptimierung; keine Wegeketten, Fahrgemeinschaften oder ohnehin stattfindenden Empfängerwege; keine zusätzliche Personalzeit für Zweitzustellversuche; 8 Stunden werden als pauschale Kostenbasis verwendet. Die Quellennachweise und Seitenangaben sind im Parameter-Tab und in `parameterquellen.csv` dokumentiert und sollten vor der endgültigen Abgabe mit den tatsächlich verwendeten Literaturausgaben abgeglichen werden.
