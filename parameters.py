"""Zentrale, quellenbasierte Modellparameter der Bachelorarbeit.

Alle Parameter sind zentral abgelegt, damit Modellrechnung, Tabellen und
Quellendokumentation konsistent bleiben. Veränderlich im Monte-Carlo-Modell
ist ausschließlich die Quote erfolgloser Erstzustellungen (Uniformverteilung
von 35 % bis 50 %).
"""

PACKAGES_PER_DAY = 160
WORKING_HOURS_PER_DAY = 8.0
SIMULATION_RUNS_DEFAULT = 5000
SIMULATION_RUNS_MIN = 100
SIMULATION_RUNS_MAX = 100000

FAILED_RATE_MIN = 0.35
FAILED_RATE_MAX = 0.50

SCENARIOS = {
    "Haustürlieferung": {"home_packages": 160, "station_packages": 0},
    "Paketstation": {"home_packages": 0, "station_packages": 160},
    "Mischkonzept (50/50)": {"home_packages": 80, "station_packages": 80},
}

# Zentrale Parameter mit Wert, Einheit, Quelle und Modellhinweis.
PARAMETERS = [
    {"Parameter": "Pakete je Liefertag", "Wert": 160, "Einheit": "Pakete/Tag", "Quelle": "BPEX (2025)", "Fundstelle": "Angabe zur Sendungsmenge je Transporter; genaue Seitenangabe in der Quellenliste prüfen", "Hinweis": "Feste Tagesmenge in allen drei Strategien."},
    {"Parameter": "Arbeitszeit je Liefertag", "Wert": WORKING_HOURS_PER_DAY, "Einheit": "h/Tag", "Quelle": "Modellannahme", "Fundstelle": "Eigene Festlegung", "Hinweis": "Kostenbasis; keine zeitliche Abbruchgrenze für die Tour."},
    {"Parameter": "Erfolglose Erstzustellung – Untergrenze", "Wert": 35, "Einheit": "%", "Quelle": "Heinemann (2026)", "Fundstelle": "S. 149", "Hinweis": "Untergrenze der einzigen stochastischen Eingangsgröße."},
    {"Parameter": "Erfolglose Erstzustellung – Obergrenze", "Wert": 50, "Einheit": "%", "Quelle": "Heinemann (2026)", "Fundstelle": "S. 149", "Hinweis": "Obergrenze der einzigen stochastischen Eingangsgröße."},
    {"Parameter": "Verteilung der erfolglosen Erstzustellung", "Wert": "Gleichverteilung", "Einheit": "35–50 %", "Quelle": "Modellannahme auf Basis Heinemann (2026)", "Fundstelle": "S. 149", "Hinweis": "In jedem Simulationslauf wird eine Quote gleichverteilt innerhalb der Grenzen gezogen."},
    {"Parameter": "Anteil Paketstation im Mischkonzept", "Wert": 50, "Einheit": "%", "Quelle": "Modellannahme", "Fundstelle": "Szenariendefinition", "Hinweis": "Feste Aufteilung: 80 Haustür- und 80 Paketstationssendungen."},
    {"Parameter": "Paketstation: Schließfächer je Station", "Wert": 68, "Einheit": "Schließfächer", "Quelle": "DHL Paket GmbH (2019)", "Fundstelle": "S. 2", "Hinweis": "Ein Schließfach kann Sendungen für jeweils einen Empfänger aufnehmen."},
    {"Parameter": "Paketstation: durchschnittliche Sendungen je Station und Tag", "Wert": 14, "Einheit": "Pakete/Station/Tag", "Quelle": "BPEX (2026)", "Fundstelle": "S. 16–17; eigene Berechnung", "Hinweis": "Aus B2C-Sendungsvolumen, Paketstationsanteil, Stationsanzahl und 302 Arbeitstagen abgeleitet."},
    {"Parameter": "Arbeitstage pro Jahr in NRW", "Wert": 302, "Einheit": "Tage/Jahr", "Quelle": "Eigene Berechnung", "Fundstelle": "Kalender-/Arbeitstageannahme", "Hinweis": "Wird nur zur Herleitung der durchschnittlichen Tagesmenge je Station verwendet."},
    {"Parameter": "Pakete je Haustürstopp", "Wert": 1, "Einheit": "Pakete/Stopp", "Quelle": "Heinemann (2026)", "Fundstelle": "Angabe von ca. 1,1 Paketen je B2C-Stopp; gerundet", "Hinweis": "Vereinfachte Modellannahme."},
    {"Parameter": "Pakete je Paketstationsstopp", "Wert": 14, "Einheit": "Pakete/Stopp", "Quelle": "BPEX (2026)", "Fundstelle": "S. 16–17; eigene Berechnung", "Hinweis": "Gebündelte Anlieferung an eine Paketstation."},
    {"Parameter": "Personalkosten Zustellung", "Wert": 17.50, "Einheit": "€/h", "Quelle": "Deutsche Post AG (2026)", "Fundstelle": "Tariflohn Zusteller, Bochum", "Hinweis": "Mit 8 Stunden pro Liefertag kalkuliert."},
    {"Parameter": "Fahrzeugbereitstellungskosten", "Wert": 2.25, "Einheit": "€/h", "Quelle": "Brabänder (2020)", "Fundstelle": "S. 38", "Hinweis": "Mit 8 Stunden pro Liefertag kalkuliert; beinhaltet die dort beschriebenen Fahrzeugfixkosten."},
    {"Parameter": "Dieselpreis netto", "Wert": 1.35, "Einheit": "€/l", "Quelle": "European Commission (2026), Weekly Oil Bulletin", "Fundstelle": "Jahresdurchschnitt 2025; Nettowert aus 1,61 €/l brutto abzüglich 19 % MwSt.", "Hinweis": "Annahme: Vorsteuerabzug des KEP-Unternehmens."},
    {"Parameter": "Dieselverbrauch Lieferfahrzeug", "Wert": 10.0, "Einheit": "l/100 km", "Quelle": "BPEX (2025)", "Fundstelle": "Quellenangabe im Datensatz; Wertebereich 9,5–11 l/100 km", "Hinweis": "Für die Kraftstoffkosten und den Kraftstoffverbrauch verwendet."},
    {"Parameter": "Fahrzeugkilometer je Haustürpaket", "Wert": 0.93, "Einheit": "Fahrzeug-km/Paket", "Quelle": "Hovi & Bø (2024)", "Fundstelle": "S. 5", "Hinweis": "Näherungswert für die Haustürzustellung."},
    {"Parameter": "Fahrzeugkilometer je Paketstationspaket", "Wert": 0.60, "Einheit": "Fahrzeug-km/Paket", "Quelle": "Hovi & Bø (2024)", "Fundstelle": "S. 5", "Hinweis": "Näherungswert; an die verwendete Sendungsmenge je Stationsstopp angenähert."},
    {"Parameter": "Zusätzliche Fahrzeugkilometer je erfolglosem Erstversuch", "Wert": 1.86, "Einheit": "Fahrzeug-km/Fehlversuch", "Quelle": "Eigene Berechnung auf Basis Hovi & Bø (2024)", "Fundstelle": "S. 5", "Hinweis": "Zweiter Zustellversuch mit erneut 0,93 km je Paket angesetzt (2 × 0,93 km)."},
    {"Parameter": "CO₂e je erfolgreicher Haustürsendung", "Wert": 565, "Einheit": "g CO₂e/Paket", "Quelle": "BPEX (2025)", "Fundstelle": "S. 31", "Hinweis": "TTW-Wert; direkt als sendungsbezogener Emissionsfaktor verwendet."},
    {"Parameter": "CO₂e je Paketstationssendung", "Wert": 550, "Einheit": "g CO₂e/Paket", "Quelle": "BPEX (2025)", "Fundstelle": "S. 31", "Hinweis": "TTW-Wert; ohne zusätzlichen Empfängerweg."},
    {"Parameter": "CO₂e je Haustürsendung mit zweitem Zustellversuch", "Wert": 660, "Einheit": "g CO₂e/Paket", "Quelle": "BPEX (2025)", "Fundstelle": "S. 31", "Hinweis": "Als gesamter sendungsbezogener Wert für eine Sendung mit zweitem Zustellversuch angesetzt, nicht zusätzlich zu 565 g."},
    {"Parameter": "Diesel-Emissionsfaktor", "Wert": 2540, "Einheit": "g CO₂e/l", "Quelle": "BPEX (2025)", "Fundstelle": "S. 26", "Hinweis": "Dokumentierter TTW-Faktor; separat zum BPEX-Sendungsfaktor ausgewiesen und nicht nochmals auf diesen aufgeschlagen."},
    {"Parameter": "Zusätzlicher Empfängerweg zur Paketstation", "Wert": 1.52, "Einheit": "km (Hin- und Rückweg)", "Quelle": "Gotsch et al. (2023)", "Fundstelle": "S. 25", "Hinweis": "Standardwert; im Frontend anpassbar. Die Eingabe bezeichnet bereits die gesamte zusätzliche Wegstrecke."},
]

TRANSPORT_MODES = {
    "Pkw": {"emissions_g_per_person_km": 162, "source": "Gotsch et al. (2023), S. 15"},
    "ÖPNV": {"emissions_g_per_person_km": 46, "source": "Gotsch et al. (2023), S. 15"},
    "Fahrrad": {"emissions_g_per_person_km": 0, "source": "Gutenschwager et al. (2024), S. 11"},
    "Zu Fuß": {"emissions_g_per_person_km": 0, "source": "Gutenschwager et al. (2024), S. 11"},
}
