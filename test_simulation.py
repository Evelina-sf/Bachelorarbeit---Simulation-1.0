import numpy as np
import pytest
from simulation import run_monte_carlo, strategy_means, recipient_mode_impact


def test_three_strategies_and_fixed_package_counts():
    df = run_monte_carlo(runs=200, seed=7)
    assert set(df["Strategie"].unique()) == {"Haustürlieferung", "Paketstation", "Mischkonzept (50/50)"}
    assert len(df) == 600
    mixed = df[df["Strategie"] == "Mischkonzept (50/50)"].iloc[0]
    assert mixed["Haustürpakete"] == 80
    assert mixed["Paketstationspakete"] == 80


def test_only_failed_rate_varies_within_limits():
    df = run_monte_carlo(runs=500, seed=9)
    assert df["Gezogene Fehlzustellquote"].between(0.35, 0.50).all()
    assert df["Gezogene Fehlzustellquote"].nunique() > 1


def test_station_delivery_has_no_failed_home_deliveries():
    df = run_monte_carlo(runs=100)
    station = df[df["Strategie"] == "Paketstation"]
    assert (station["Erfolglose Erstzustellungen"] == 0).all()


def test_recipient_modes_separate_and_four_modes():
    table = recipient_mode_impact(1.52)
    assert len(table) == 4
    car = table[table["Verkehrsmittel"] == "Pkw"].iloc[0]
    assert car["Emissionen je Empfängerweg (g CO₂e)"] == pytest.approx(246.24)


def test_cost_formula_and_vehicle_km():
    df = run_monte_carlo(runs=100, seed=2)
    home = df[df["Strategie"] == "Haustürlieferung"]
    expected_km = 160 * 0.93 + home["Erfolglose Erstzustellungen"] * 1.86
    assert np.allclose(home["Fahrzeugkilometer"], expected_km)
    assert np.allclose(home["Logistikkosten (€)"], 158 + home["Fahrzeugkilometer"] * 0.1 * 1.35)
