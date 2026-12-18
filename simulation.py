"""Monte-Carlo-Modell für drei Zustellkonzepte der letzten Meile."""
from __future__ import annotations

import numpy as np
import pandas as pd

from parameters import (
    FAILED_RATE_MAX,
    FAILED_RATE_MIN,
    PACKAGES_PER_DAY,
    SCENARIOS,
    TRANSPORT_MODES,
    WORKING_HOURS_PER_DAY,
)


def run_monte_carlo(runs: int = 5000, additional_recipient_distance_km: float = 1.52, seed: int = 42) -> pd.DataFrame:
    """Simuliert einen Liefertag mit 160 Paketen pro Durchlauf.

    Einzige stochastische Eingangsgröße: p(erfolglose Erstzustellung),
    gezogen aus U(0.35, 0.50). Die Zahl erfolgloser Erstversuche ergibt sich
    anschließend binomial aus der jeweiligen Zahl an Haustürpaketen.
    Sämtliche anderen Modellparameter und Szenarien bleiben konstant.
    """
    if not isinstance(runs, int) or runs < 1:
        raise ValueError("Die Anzahl der Simulationsdurchläufe muss mindestens 1 sein.")
    if additional_recipient_distance_km < 0:
        raise ValueError("Der zusätzliche Empfängerweg darf nicht negativ sein.")

    rng = np.random.default_rng(seed)
    p_failed = rng.uniform(FAILED_RATE_MIN, FAILED_RATE_MAX, size=runs)

    # Feste Kosten je Liefertag: 8 Stunden Personal und Fahrzeugbereitstellung.
    personnel_cost = 17.50 * WORKING_HOURS_PER_DAY
    vehicle_readiness_cost = 2.25 * WORKING_HOURS_PER_DAY
    fixed_daily_cost = personnel_cost + vehicle_readiness_cost
    diesel_price = 1.35
    diesel_l_per_100km = 10.0
    fuel_l_per_km = diesel_l_per_100km / 100.0

    records: list[dict] = []
    for scenario, split in SCENARIOS.items():
        home_n = split["home_packages"]
        station_n = split["station_packages"]
        failed = rng.binomial(home_n, p_failed) if home_n else np.zeros(runs, dtype=int)

        # Fahrzeugkilometer: Basis-km plus zusätzlicher zweiter Zustellversuch.
        vehicle_km = home_n * 0.93 + station_n * 0.60 + failed * 1.86
        fuel_litres = vehicle_km * fuel_l_per_km
        fuel_cost = fuel_litres * diesel_price
        logistics_cost = fixed_daily_cost + fuel_cost

        # BPEX-Sendungswerte: 660 g ist der Gesamtwert einer Sendung mit
        # zweitem Zustellversuch (kein Aufschlag auf 565 g).
        home_successful = home_n - failed
        vehicle_emissions_g = (
            home_successful * 565
            + failed * 660
            + station_n * 550
        )

        records.append(pd.DataFrame({
            "Durchlauf": np.arange(runs),
            "Strategie": scenario,
            "Gezogene Fehlzustellquote": p_failed,
            "Erfolglose Erstzustellungen": failed,
            "Haustürpakete": home_n,
            "Paketstationspakete": station_n,
            "Fahrzeugkilometer": vehicle_km,
            "Kraftstoffverbrauch (l)": fuel_litres,
            "Kraftstoffkosten (€)": fuel_cost,
            "Personalkosten (€)": personnel_cost,
            "Fahrzeugbereitstellungskosten (€)": vehicle_readiness_cost,
            "Logistikkosten (€)": logistics_cost,
            "Fahrzeugemissionen (kg CO₂e)": vehicle_emissions_g / 1000,
            "Empfängerweg (km)": station_n * additional_recipient_distance_km,
        }))

    return pd.concat(records, ignore_index=True)


def strategy_means(results: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "Logistikkosten (€)", "Fahrzeugkilometer", "Kraftstoffverbrauch (l)",
        "Erfolglose Erstzustellungen", "Fahrzeugemissionen (kg CO₂e)",
    ]
    return results.groupby("Strategie", sort=False)[cols].mean().reset_index()


def distribution_summary(results: pd.DataFrame) -> pd.DataFrame:
    metrics = [
        "Logistikkosten (€)", "Fahrzeugkilometer", "Kraftstoffverbrauch (l)",
        "Erfolglose Erstzustellungen", "Fahrzeugemissionen (kg CO₂e)",
    ]
    rows = []
    for scenario, frame in results.groupby("Strategie", sort=False):
        for metric in metrics:
            values = frame[metric]
            rows.append({
                "Strategie": scenario,
                "Kennzahl": metric,
                "Mittelwert": values.mean(),
                "Median": values.median(),
                "5. Perzentil": values.quantile(0.05),
                "95. Perzentil": values.quantile(0.95),
                "Standardabweichung": values.std(ddof=1) if len(values) > 1 else 0.0,
            })
    return pd.DataFrame(rows)


def recipient_mode_impact(additional_distance_km: float = 1.52) -> pd.DataFrame:
    """Vergleicht Empfängerwege je Verkehrsmittel separat von Lieferfahrzeugen."""
    rows = []
    for mode, data in TRANSPORT_MODES.items():
        g_per_trip = data["emissions_g_per_person_km"] * additional_distance_km
        rows.append({
            "Verkehrsmittel": mode,
            "Zusätzlicher Weg je Abholung (km, hin und zurück)": additional_distance_km,
            "Emissionen je Empfängerweg (g CO₂e)": g_per_trip,
            "Emissionen bei 160 Paketstationssendungen (kg CO₂e)": g_per_trip * 160 / 1000,
            "Emissionen bei 80 Paketstationssendungen (kg CO₂e)": g_per_trip * 80 / 1000,
            "Stationen bei 160 Sendungen (à 14 Pakete/Tag)": int(np.ceil(160 / 14)),
            "Schließfächer bei 160 Sendungen (68 je Station)": int(np.ceil(160 / 14)) * 68,
            "Auslastung Schließfächer bei 160 Sendungen (%)": 160 / (int(np.ceil(160 / 14)) * 68) * 100,
            "Stationen bei 80 Sendungen (à 14 Pakete/Tag)": int(np.ceil(80 / 14)),
            "Schließfächer bei 80 Sendungen (68 je Station)": int(np.ceil(80 / 14)) * 68,
            "Auslastung Schließfächer bei 80 Sendungen (%)": 80 / (int(np.ceil(80 / 14)) * 68) * 100,
            "Quelle Emissionsfaktor": data["source"],
        })
    return pd.DataFrame(rows)
