import pandas as pd
import plotly.express as px
import streamlit as st

from parameters import (
    FAILED_RATE_MAX,
    FAILED_RATE_MIN,
    PACKAGES_PER_DAY,
    PARAMETERS,
    SIMULATION_RUNS_DEFAULT,
    SIMULATION_RUNS_MAX,
    SIMULATION_RUNS_MIN,
    TRANSPORT_MODES,
)
from simulation import distribution_summary, recipient_mode_impact, run_monte_carlo, strategy_means

st.set_page_config(page_title="Nachhaltige letzte Meile", page_icon="📦", layout="wide")
st.title("Nachhaltige letzte Meile – Simulationsmodell")
st.caption("Monte-Carlo-Vergleich von Haustürlieferung, Paketstation und einem 50/50-Mischkonzept | 160 Pakete je Liefertag")

# Inputs remain in the main page and are visually organized as a parameter table.
left, right = st.columns([0.95, 1.75], gap="large")
with left:
    st.subheader("Aktuelle Einstellungen")
    st.markdown("**Simulationsparameter**")
    with st.container(border=True):
        label_col, input_col = st.columns([1.2, 1])
        label_col.markdown("**Simulationsparameter**")
        input_col.markdown("**Eingabe**")

        def parameter_row(label, key, *, value, disabled=True, minimum=None, maximum=None, step=None, fmt=None, help_text=None):
            label_col, input_col = st.columns([1.2, 1])
            label_col.write(label)
            kwargs = {"label": label, "value": value, "disabled": disabled, "key": key, "label_visibility": "collapsed"}
            if minimum is not None: kwargs["min_value"] = minimum
            if maximum is not None: kwargs["max_value"] = maximum
            if step is not None: kwargs["step"] = step
            if fmt is not None: kwargs["format"] = fmt
            if help_text is not None: kwargs["help"] = help_text
            return input_col.number_input(**kwargs)

        parameter_row("Pakete je Liefertag", "packages_fixed", value=160, minimum=160, maximum=160)
        parameter_row("Paketstationsanteil im Mischkonzept", "mix_fixed", value=50, minimum=50, maximum=50)
        parameter_row("Fehlzustellquote – Untergrenze (%)", "failed_min_fixed", value=35, minimum=35, maximum=35)
        parameter_row("Fehlzustellquote – Obergrenze (%)", "failed_max_fixed", value=50, minimum=50, maximum=50)
        label_col, input_col = st.columns([1.2, 1])
        label_col.write("Wahrscheinlichkeitsverteilung")
        input_col.text_input("Wahrscheinlichkeitsverteilung", value="Gleichverteilung", disabled=True, label_visibility="collapsed")
        additional_distance = parameter_row(
            "Zusätzlicher Empfängerweg (km, hin und zurück)", "additional_distance_input",
            value=1.52, disabled=False, minimum=0.0, maximum=50.0, step=0.1, fmt="%.2f",
            help_text="Die Distanz bezeichnet bereits den gesamten zusätzlichen Hin- und Rückweg je Abholung.",
        )
        runs = parameter_row(
            "Simulationsdurchläufe", "simulation_runs_input", value=SIMULATION_RUNS_DEFAULT,
            disabled=False, minimum=SIMULATION_RUNS_MIN, maximum=SIMULATION_RUNS_MAX, step=100,
            help_text="Anzahl der Monte-Carlo-Wiederholungen.",
        )
        run_clicked = st.button("Simulation starten", type="primary", use_container_width=True)
    st.caption("Nur die erfolglose Erstzustellquote wird stochastisch variiert. Alle übrigen Modellparameter sind fest vorgegeben. Die 8-Stunden-Arbeitszeit dient ausschließlich als Kostenbasis.")

if "results" not in st.session_state or run_clicked:
    with st.spinner("Monte-Carlo-Simulation wird ausgeführt …"):
        st.session_state.results = run_monte_carlo(
            runs=int(runs), additional_recipient_distance_km=float(additional_distance)
        )
        st.session_state.last_run_settings = {"runs": int(runs), "distance": float(additional_distance)}

results = st.session_state.results
settings = st.session_state.last_run_settings
means = strategy_means(results)

with right:
    st.subheader("Ergebnisse im Überblick")
    tabs = st.tabs(["Strategievergleich", "Verteilungen", "Kennzahlen", "Parameter & Annahmen"])
    with tabs[0]:
        st.markdown("**Strategievergleich – Mittelwerte je Liefertag**")
        st.dataframe(
            means.style.format({
                "Logistikkosten (€)": "{:,.2f}",
                "Fahrzeugkilometer": "{:,.1f}",
                "Kraftstoffverbrauch (l)": "{:,.2f}",
                "Erfolglose Erstzustellungen": "{:,.1f}",
                "Fahrzeugemissionen (kg CO₂e)": "{:,.2f}",
            }), use_container_width=True, hide_index=True,
        )
        st.markdown("**Empfängerwege und Auswirkungen der Verkehrsmittel auf Paketstationen**")
        mode_table = recipient_mode_impact(settings["distance"])
        st.dataframe(
            mode_table.style.format({
                "Zusätzlicher Weg je Abholung (km, hin und zurück)": "{:.2f}",
                "Emissionen je Empfängerweg (g CO₂e)": "{:.1f}",
                "Emissionen bei 160 Paketstationssendungen (kg CO₂e)": "{:.2f}",
                "Emissionen bei 80 Paketstationssendungen (kg CO₂e)": "{:.2f}",
                "Auslastung Schließfächer bei 160 Sendungen (%)": "{:.1f}",
                "Auslastung Schließfächer bei 80 Sendungen (%)": "{:.1f}",
            }), use_container_width=True, hide_index=True,
        )
        st.caption("Der rechnerische Stationsbedarf basiert auf durchschnittlich 14 Paketen je Station und Tag. Die 68 Schließfächer je Station werden in den Modellannahmen separat dokumentiert. Empfängeremissionen sind nicht Bestandteil der folgenden Zustellfahrzeug-Grafiken.")

        st.markdown("**Logistikkosten der drei Lieferkonzepte**")
        cost_chart = means[["Strategie", "Logistikkosten (€)"]]
        st.plotly_chart(px.bar(cost_chart, x="Strategie", y="Logistikkosten (€)", text_auto=".2f"), use_container_width=True)
        st.markdown("**CO₂e-Emissionen der drei Lieferkonzepte (ohne zusätzliche Empfängerwege)**")
        emission_chart = means[["Strategie", "Fahrzeugemissionen (kg CO₂e)"]]
        st.plotly_chart(px.bar(emission_chart, x="Strategie", y="Fahrzeugemissionen (kg CO₂e)", text_auto=".2f"), use_container_width=True)
        st.caption("Die CO₂e-Grafik verwendet die sendungsbezogenen TTW-Werte aus BPEX (2025, S. 31). 660 g CO₂e werden für eine Haustürsendung mit zweitem Zustellversuch als Gesamtwert angesetzt, nicht zusätzlich zu 565 g.")

    with tabs[1]:
        st.markdown("**Verteilungen über alle Monte-Carlo-Durchläufe**")
        metric = st.selectbox("Kennzahl", [
            "Logistikkosten (€)", "Fahrzeugkilometer", "Kraftstoffverbrauch (l)",
            "Erfolglose Erstzustellungen", "Fahrzeugemissionen (kg CO₂e)",
        ])
        selected = results[["Strategie", metric]]
        st.plotly_chart(px.histogram(selected, x=metric, color="Strategie", barmode="overlay", opacity=0.65, nbins=35), use_container_width=True)
        st.markdown("**Verteilungsübersicht**")
        dist = distribution_summary(results)
        st.dataframe(dist[dist["Kennzahl"] == metric].style.format({
            "Mittelwert": "{:,.2f}", "Median": "{:,.2f}", "5. Perzentil": "{:,.2f}",
            "95. Perzentil": "{:,.2f}", "Standardabweichung": "{:,.2f}",
        }), use_container_width=True, hide_index=True)

    with tabs[2]:
        st.markdown("**Kennzahlen je Strategie**")
        st.dataframe(means.style.format({
            "Logistikkosten (€)": "{:,.2f}", "Fahrzeugkilometer": "{:,.1f}",
            "Kraftstoffverbrauch (l)": "{:,.2f}", "Erfolglose Erstzustellungen": "{:,.1f}",
            "Fahrzeugemissionen (kg CO₂e)": "{:,.2f}",
        }), use_container_width=True, hide_index=True)
        st.markdown("**Verwendete Monte-Carlo-Einstellungen**")
        st.dataframe(pd.DataFrame([
            {"Einstellung": "Simulationsdurchläufe", "Wert": settings["runs"]},
            {"Einstellung": "Zufallsverteilung der Fehlzustellquote", "Wert": "Gleichverteilung U(35 %, 50 %)"},
            {"Einstellung": "Einziger variabler Faktor", "Wert": "Erfolglose Erstzustellquote"},
            {"Einstellung": "Zusätzlicher Empfängerweg", "Wert": f"{settings['distance']:.2f} km (Hin- und Rückweg)"},
        ]), use_container_width=True, hide_index=True)
        st.download_button("Simulationsergebnisse als CSV herunterladen", data=results.to_csv(index=False).encode("utf-8-sig"), file_name="monte_carlo_ergebnisse.csv", mime="text/csv")

    with tabs[3]:
        st.markdown("**Parameter, Quellen und Modellannahmen**")
        params = pd.DataFrame(PARAMETERS)
        st.dataframe(params, use_container_width=True, hide_index=True)
        st.markdown("**Verkehrsmittel zur Paketstation**")
        modes = pd.DataFrame([
            {"Verkehrsmittel": mode, "Emissionsfaktor (g CO₂e/Personen-km)": data["emissions_g_per_person_km"], "Quelle": data["source"]}
            for mode, data in TRANSPORT_MODES.items()
        ])
        st.dataframe(modes, use_container_width=True, hide_index=True)
        st.markdown("**Berechnungslogik und Abgrenzungen**")
        st.markdown(
            "- Logistikkosten = 8 h × 17,50 €/h Personalkosten + 8 h × 2,25 €/h Fahrzeugbereitstellung + Kraftstoffkosten.\n"
            "- Kraftstoffverbrauch = Fahrzeugkilometer × 10 l/100 km; Kraftstoffkosten = Liter × 1,35 €/l.\n"
            "- Fahrzeugkilometer = 0,93 km je Haustürpaket + 0,60 km je Paketstationspaket + 1,86 km je erfolglosem Erstversuch.\n"
            "- CO₂e-Zustellemissionen werden mit den sendungsbezogenen BPEX-Werten berechnet; Empfängerwege werden separat ausgewiesen.\n"
            "- Es wird ein Liefertag mit einem Transporter betrachtet. Die Arbeitszeit von 8 Stunden ist eine Kostenbasis und keine zeitliche Begrenzung der Tour."
        )

st.divider()
st.caption("Modellgrenzen: keine Routenoptimierung; keine Wegeketten, Fahrgemeinschaften oder ohnehin stattfindenden Empfängerwege; die Emissionsgrafik zeigt ausschließlich die sendungsbezogenen Zustellfahrzeug-Emissionen. TTW bezeichnet die Emissionen innerhalb der Fahrzeugnutzungsphase und umfasst nicht die vorgelagerte Energiebereitstellung (Well-to-Tank).")
