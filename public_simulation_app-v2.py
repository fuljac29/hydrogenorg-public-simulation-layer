import math
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="HydrogenOrg — Public Simulation Layer",
    page_icon="H2",
    layout="wide",
)

st.markdown(
    """
<style>
:root{
  --h2-bg:#020711;
  --h2-panel:#07111e;
  --h2-panel-2:#0b1523;
  --h2-green:#6bd14a;
  --h2-cyan:#35d6ff;
  --h2-muted:rgba(255,255,255,.72);
  --h2-line:rgba(255,255,255,.10);
}
.stApp{
  background:
    radial-gradient(circle at 20% 10%, rgba(53,214,255,.12), transparent 30%),
    radial-gradient(circle at 85% 25%, rgba(107,209,74,.10), transparent 30%),
    linear-gradient(180deg,#020711 0%,#040a12 100%);
  color:#f6f7f8;
}
.block-container{padding-top:2.2rem;padding-bottom:4rem;max-width:1320px;}
.h2-hero{
  padding:36px 34px;
  border:1px solid var(--h2-line);
  border-radius:18px;
  background:linear-gradient(180deg,rgba(7,17,30,.96),rgba(5,13,23,.96));
  box-shadow:0 24px 70px rgba(0,0,0,.30);
  margin-bottom:28px;
}
.h2-kicker{color:var(--h2-cyan);font-size:13px;font-weight:900;letter-spacing:2px;text-transform:uppercase;margin-bottom:14px;}
.h2-title{color:#fff;font-size:52px;line-height:1.05;font-weight:900;letter-spacing:1.5px;text-transform:uppercase;margin:0 0 18px;}
.h2-title span{color:var(--h2-green);}
.h2-subtitle{color:var(--h2-muted);font-size:18px;line-height:1.65;max-width:980px;}
.h2-note{color:rgba(255,255,255,.64);font-size:13px;line-height:1.55;}
[data-testid="stMetricValue"]{color:#fff;}
[data-testid="stMetricLabel"]{color:rgba(255,255,255,.72);}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="h2-hero">
  <div class="h2-kicker">HydrogenOrg Public Simulation Layer</div>
  <div class="h2-title">Open Technical <span>Scenario Simulator</span></div>
  <div class="h2-subtitle">
    A public, non-administrative interface for exploring conceptual hydrogen,
    plasma, geothermal, water and mobility scenarios. This tool is educational
    and pre-feasibility oriented: it does not access WordPress, WooCommerce,
    private files or credentials.
  </div>
</div>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Scenario Setup")
    scenario = st.selectbox(
        "Simulation domain",
        [
            "Hydrogen Production",
            "Plasma Energy Process",
            "Plasma Hydrogen Optimization Suite",
            "Integrated Hydrogen Ecosystem",
            "Geothermal Recovery",
            "Water Regeneration",
            "Mobility Hydrogen Demand",
        ],
    )
    st.divider()
    st.caption("Global assumptions")
    operating_hours = st.slider("Operating hours per year", 500, 8760, 4000, 100)
    electricity_price = st.number_input("Electricity price (EUR/MWh)", min_value=0.0, value=90.0, step=5.0)
    co2_grid_factor = st.number_input("Grid CO2 factor (kg CO2/MWh)", min_value=0.0, value=250.0, step=10.0)
    st.divider()
    st.caption("Disclaimer")
    st.write("Conceptual outputs only. Not engineering certification, safety approval, financial advice or permitting guidance.")

def fmt(x: float, unit: str = "") -> str:
    if abs(x) >= 1_000_000:
        return f"{x/1_000_000:.2f}M {unit}".strip()
    if abs(x) >= 1_000:
        return f"{x/1_000:.2f}k {unit}".strip()
    return f"{x:.2f} {unit}".strip()

def report_download(name: str, rows: dict):
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [
        "HydrogenOrg Public Simulation Layer",
        f"Scenario: {name}",
        f"Generated UTC: {timestamp}",
        "",
        "Results:",
    ]
    for k, v in rows.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("Disclaimer: Conceptual pre-feasibility simulation only.")
    st.download_button(
        "Download scenario report",
        data="\n".join(lines),
        file_name=f"hydrogenorg_{name.lower().replace(' ', '_')}_report.txt",
        mime="text/plain",
        use_container_width=True,
    )

if scenario == "Hydrogen Production":
    st.subheader("Hydrogen Production Scenario")
    c1, c2, c3 = st.columns(3)
    power_mw = c1.number_input("Electrolyzer power (MW)", min_value=0.1, value=10.0, step=0.5)
    efficiency_kwh_kg = c2.number_input("Specific energy (kWh/kg H2)", min_value=35.0, value=52.0, step=1.0)
    utilization = c3.slider("Utilization factor (%)", 1, 100, 70)

    annual_mwh = power_mw * operating_hours * utilization / 100
    h2_kg = annual_mwh * 1000 / efficiency_kwh_kg
    h2_t = h2_kg / 1000
    electricity_cost = annual_mwh * electricity_price
    implied_cost = electricity_cost / max(h2_kg, 1)
    co2_if_grid = annual_mwh * co2_grid_factor / 1000

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Annual electricity", fmt(annual_mwh, "MWh"))
    m2.metric("Hydrogen output", fmt(h2_t, "t H2/year"))
    m3.metric("Electricity cost", fmt(electricity_cost, "EUR"))
    m4.metric("Power-related CO2", fmt(co2_if_grid, "t CO2"))

    df = pd.DataFrame({
        "Metric": ["Power", "Operating hours", "Utilization", "Specific energy", "H2 output", "Implied electricity cost"],
        "Value": [power_mw, operating_hours, utilization, efficiency_kwh_kg, h2_t, implied_cost],
        "Unit": ["MW", "h/year", "%", "kWh/kg H2", "t/year", "EUR/kg H2"],
    })
    st.dataframe(df, use_container_width=True, hide_index=True)
    report_download(scenario, {
        "Annual electricity": fmt(annual_mwh, "MWh"),
        "Hydrogen output": fmt(h2_t, "t H2/year"),
        "Electricity cost": fmt(electricity_cost, "EUR"),
        "Implied electricity cost": fmt(implied_cost, "EUR/kg H2"),
        "Power-related CO2": fmt(co2_if_grid, "t CO2"),
    })

elif scenario == "Plasma Energy Process":
    st.subheader("Plasma Energy Process Scenario")
    c1, c2, c3 = st.columns(3)
    plasma_power_kw = c1.number_input("Plasma power (kW)", min_value=1.0, value=250.0, step=10.0)
    process_efficiency = c2.slider("Useful process efficiency (%)", 1, 95, 55)
    feed_rate = c3.number_input("Feed rate (kg/h)", min_value=0.1, value=120.0, step=5.0)

    annual_mwh = plasma_power_kw * operating_hours / 1000
    useful_mwh = annual_mwh * process_efficiency / 100
    annual_feed_t = feed_rate * operating_hours / 1000
    energy_per_ton = annual_mwh / max(annual_feed_t, 0.001)
    cost = annual_mwh * electricity_price

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Annual plasma energy", fmt(annual_mwh, "MWh"))
    m2.metric("Useful energy", fmt(useful_mwh, "MWh"))
    m3.metric("Processed feed", fmt(annual_feed_t, "t/year"))
    m4.metric("Energy intensity", fmt(energy_per_ton, "MWh/t"))

    chart = pd.DataFrame({
        "Category": ["Input energy", "Useful process energy", "Losses"],
        "MWh/year": [annual_mwh, useful_mwh, max(annual_mwh - useful_mwh, 0)],
    })
    st.bar_chart(chart.set_index("Category"))
    report_download(scenario, {
        "Annual plasma energy": fmt(annual_mwh, "MWh"),
        "Useful process energy": fmt(useful_mwh, "MWh"),
        "Processed feed": fmt(annual_feed_t, "t/year"),
        "Energy intensity": fmt(energy_per_ton, "MWh/t"),
        "Electricity cost": fmt(cost, "EUR"),
    })

elif scenario == "Plasma Hydrogen Optimization Suite":
    st.subheader("Plasma Hydrogen Optimization Suite")

    st.markdown(
        """
        Conceptual pre-feasibility model for plasma-assisted hydrogen production
        powered by renewable electricity, with thermal recovery and catalyst effects.
        """
    )

    catalyst_profiles = {
        "None / Baseline": 1.00,
        "Nickel (Ni)": 1.08,
        "Nickel-Molybdenum (Ni-Mo)": 1.14,
        "Iron-Nickel (Fe-Ni)": 1.10,
        "Platinum-group catalyst": 1.20,
        "Experimental catalyst": 1.25,
    }

    energy_sources = {
        "Geothermal": 0.92,
        "Hydropower": 0.95,
        "Solar PV": 0.75,
        "Wind": 0.82,
        "Hybrid renewable": 0.88,
        "Grid electricity": 0.60,
    }

    c1, c2, c3 = st.columns(3)

    electric_power_kw = c1.number_input(
        "Electric power input (kW)",
        min_value=1.0,
        value=250.0,
        step=10.0,
    )

    plasma_temperature_k = c2.number_input(
        "Plasma temperature (K)",
        min_value=1000.0,
        value=4500.0,
        step=100.0,
    )

    water_flow_kg_h = c3.number_input(
        "Water / steam feed rate (kg/h)",
        min_value=0.1,
        value=80.0,
        step=5.0,
    )

    c4, c5, c6 = st.columns(3)

    pressure_bar = c4.number_input(
        "Reactor pressure (bar)",
        min_value=1.0,
        value=10.0,
        step=1.0,
    )

    thermal_recovery_pct = c5.slider(
        "Thermal recovery (%)",
        min_value=0,
        max_value=80,
        value=35,
    )

    base_specific_energy = c6.number_input(
        "Base specific energy (kWh/kg H2)",
        min_value=25.0,
        value=52.0,
        step=1.0,
    )

    c7, c8 = st.columns(2)

    catalyst = c7.selectbox(
        "Catalyst profile",
        list(catalyst_profiles.keys()),
    )

    energy_source = c8.selectbox(
        "Renewable electricity source",
        list(energy_sources.keys()),
    )

    catalyst_factor = catalyst_profiles[catalyst]
    source_reliability = energy_sources[energy_source]

    # --- Conceptual correction factors ---
    # Temperature improves process activation, capped for conceptual stability.
    temperature_factor = min(max(plasma_temperature_k / 4500.0, 0.65), 1.35)

    # Pressure can improve reaction density but also increases auxiliary losses.
    pressure_factor = min(max(1 + math.log10(pressure_bar) * 0.04, 0.95), 1.12)

    # Thermal recovery lowers effective energy demand.
    thermal_factor = 1 - (thermal_recovery_pct / 100.0) * 0.35

    # Combined efficiency modifier.
    process_modifier = catalyst_factor * temperature_factor * pressure_factor * source_reliability

    effective_specific_energy = base_specific_energy * thermal_factor / max(process_modifier, 0.01)

    # Available annual electricity
    annual_mwh = electric_power_kw * operating_hours / 1000

    # Hydrogen production
    h2_kg_year = annual_mwh * 1000 / effective_specific_energy
    h2_kg_hour = h2_kg_year / max(operating_hours, 1)
    h2_t_year = h2_kg_year / 1000

    # Water theoretical consumption: ~9 kg water per 1 kg H2
    theoretical_water_need_kg_h = h2_kg_hour * 9
    water_utilization_pct = min(theoretical_water_need_kg_h / max(water_flow_kg_h, 0.001) * 100, 100)

    # Energy values
    h2_lhv_kwh_kg = 33.33
    useful_h2_energy_mwh = h2_kg_year * h2_lhv_kwh_kg / 1000
    recovered_heat_mwh = annual_mwh * thermal_recovery_pct / 100
    total_useful_energy_mwh = useful_h2_energy_mwh + recovered_heat_mwh

    global_efficiency_pct = total_useful_energy_mwh / max(annual_mwh, 0.001) * 100
    cop_equivalent = total_useful_energy_mwh / max(annual_mwh, 0.001)

    # Cost
    electricity_cost = annual_mwh * electricity_price
    estimated_cost_per_kg = electricity_cost / max(h2_kg_year, 0.001)

    # CO2 comparison vs steam methane reforming, approximate benchmark
    smr_kg_co2_per_kg_h2 = 9.0
    avoided_co2_t = h2_kg_year * smr_kg_co2_per_kg_h2 / 1000

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Hydrogen output", fmt(h2_kg_hour, "kg H2/h"))
    m2.metric("Annual hydrogen", fmt(h2_t_year, "t H2/year"))
    m3.metric("Specific energy", fmt(effective_specific_energy, "kWh/kg H2"))
    m4.metric("Estimated cost", fmt(estimated_cost_per_kg, "EUR/kg H2"))

    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Global efficiency", fmt(global_efficiency_pct, "%"))
    m6.metric("COP equivalent", fmt(cop_equivalent, ""))
    m7.metric("Recovered heat", fmt(recovered_heat_mwh, "MWh/year"))
    m8.metric("CO2 avoided vs SMR", fmt(avoided_co2_t, "t CO2/year"))

    st.divider()

    df = pd.DataFrame({
        "Parameter": [
            "Electric power input",
            "Operating hours",
            "Plasma temperature",
            "Water / steam feed rate",
            "Pressure",
            "Thermal recovery",
            "Catalyst",
            "Energy source",
            "Effective specific energy",
            "Hydrogen output",
            "Annual hydrogen",
            "Water utilization",
            "Recovered heat",
            "Global efficiency",
            "COP equivalent",
            "Estimated cost",
            "CO2 avoided vs SMR",
        ],
        "Value": [
            electric_power_kw,
            operating_hours,
            plasma_temperature_k,
            water_flow_kg_h,
            pressure_bar,
            thermal_recovery_pct,
            catalyst,
            energy_source,
            effective_specific_energy,
            h2_kg_hour,
            h2_t_year,
            water_utilization_pct,
            recovered_heat_mwh,
            global_efficiency_pct,
            cop_equivalent,
            estimated_cost_per_kg,
            avoided_co2_t,
        ],
        "Unit": [
            "kW",
            "h/year",
            "K",
            "kg/h",
            "bar",
            "%",
            "-",
            "-",
            "kWh/kg H2",
            "kg/h",
            "t/year",
            "%",
            "MWh/year",
            "%",
            "-",
            "EUR/kg H2",
            "t CO2/year",
        ],
    })

    st.dataframe(df, use_container_width=True, hide_index=True)

    chart = pd.DataFrame({
        "Category": [
            "Electric input",
            "Hydrogen energy",
            "Recovered heat",
            "System losses",
        ],
        "MWh/year": [
            annual_mwh,
            useful_h2_energy_mwh,
            recovered_heat_mwh,
            max(annual_mwh - useful_h2_energy_mwh - recovered_heat_mwh, 0),
        ],
    })

    st.bar_chart(chart.set_index("Category"))

    st.warning(
        "Conceptual model only. Catalyst effects, plasma chemistry, reactor kinetics, "
        "materials limits and safety constraints require experimental validation."
    )

    report_download(scenario, {
        "Electric power input": fmt(electric_power_kw, "kW"),
        "Plasma temperature": fmt(plasma_temperature_k, "K"),
        "Water / steam feed rate": fmt(water_flow_kg_h, "kg/h"),
        "Pressure": fmt(pressure_bar, "bar"),
        "Thermal recovery": fmt(thermal_recovery_pct, "%"),
        "Catalyst": catalyst,
        "Energy source": energy_source,
        "Effective specific energy": fmt(effective_specific_energy, "kWh/kg H2"),
        "Hydrogen output": fmt(h2_kg_hour, "kg H2/h"),
        "Annual hydrogen": fmt(h2_t_year, "t H2/year"),
        "Global efficiency": fmt(global_efficiency_pct, "%"),
        "COP equivalent": fmt(cop_equivalent, ""),
        "Recovered heat": fmt(recovered_heat_mwh, "MWh/year"),
        "Estimated cost": fmt(estimated_cost_per_kg, "EUR/kg H2"),
        "CO2 avoided vs SMR": fmt(avoided_co2_t, "t CO2/year"),
    })
elif scenario == "Integrated Hydrogen Ecosystem":
    st.subheader("Integrated Hydrogen Ecosystem")

    st.markdown(
        """
        Integrated conceptual model linking renewable electricity, plasma-assisted
        hydrogen production, thermal recovery, water demand, mobility use and CO2 avoidance.
        """
    )

    catalyst_profiles = {
        "None / Baseline": 1.00,
        "Nickel (Ni)": 1.08,
        "Nickel-Molybdenum (Ni-Mo)": 1.14,
        "Iron-Nickel (Fe-Ni)": 1.10,
        "Platinum-group catalyst": 1.20,
        "Experimental catalyst": 1.25,
    }

    energy_sources = {
        "Geothermal": 0.92,
        "Hydropower": 0.95,
        "Solar PV": 0.75,
        "Wind": 0.82,
        "Hybrid renewable": 0.88,
        "Grid electricity": 0.60,
    }

    c1, c2, c3 = st.columns(3)

    renewable_source = c1.selectbox(
        "Primary energy source",
        list(energy_sources.keys()),
    )

    electric_power_kw = c2.number_input(
        "Available electric power (kW)",
        min_value=1.0,
        value=1000.0,
        step=50.0,
    )

    plasma_temperature_k = c3.number_input(
        "Plasma temperature (K)",
        min_value=1000.0,
        value=4500.0,
        step=100.0,
    )

    c4, c5, c6 = st.columns(3)

    water_flow_kg_h = c4.number_input(
        "Water / steam feed rate (kg/h)",
        min_value=0.1,
        value=300.0,
        step=10.0,
    )

    pressure_bar = c5.number_input(
        "Reactor pressure (bar)",
        min_value=1.0,
        value=10.0,
        step=1.0,
    )

    thermal_recovery_pct = c6.slider(
        "Thermal recovery (%)",
        min_value=0,
        max_value=80,
        value=40,
    )

    c7, c8, c9 = st.columns(3)

    catalyst = c7.selectbox(
        "Catalyst profile",
        list(catalyst_profiles.keys()),
    )

    base_specific_energy = c8.number_input(
        "Base specific energy (kWh/kg H2)",
        min_value=25.0,
        value=52.0,
        step=1.0,
    )

    h2_consumption_kg_100km = c9.number_input(
        "Vehicle H2 consumption (kg/100 km)",
        min_value=0.1,
        value=7.5,
        step=0.5,
    )

    c10, c11 = st.columns(2)

    vehicle_count = c10.number_input(
        "Target vehicle fleet",
        min_value=1,
        value=100,
        step=10,
    )

    km_day_vehicle = c11.number_input(
        "Average distance (km/day/vehicle)",
        min_value=1.0,
        value=180.0,
        step=10.0,
    )

    catalyst_factor = catalyst_profiles[catalyst]
    source_reliability = energy_sources[renewable_source]

    temperature_factor = min(max(plasma_temperature_k / 4500.0, 0.65), 1.35)
    pressure_factor = min(max(1 + math.log10(pressure_bar) * 0.04, 0.95), 1.12)
    thermal_factor = 1 - (thermal_recovery_pct / 100.0) * 0.35

    process_modifier = (
        catalyst_factor
        * temperature_factor
        * pressure_factor
        * source_reliability
    )

    effective_specific_energy = (
        base_specific_energy
        * thermal_factor
        / max(process_modifier, 0.01)
    )

    annual_mwh = electric_power_kw * operating_hours / 1000

    h2_kg_year = annual_mwh * 1000 / effective_specific_energy
    h2_kg_hour = h2_kg_year / max(operating_hours, 1)
    h2_t_year = h2_kg_year / 1000

    theoretical_water_kg_h = h2_kg_hour * 9
    theoretical_water_t_year = theoretical_water_kg_h * operating_hours / 1000

    water_supply_limited = theoretical_water_kg_h > water_flow_kg_h
    available_h2_from_water_kg_h = water_flow_kg_h / 9
    final_h2_kg_h = min(h2_kg_hour, available_h2_from_water_kg_h)
    final_h2_kg_year = final_h2_kg_h * operating_hours
    final_h2_t_year = final_h2_kg_year / 1000

    daily_h2_production = final_h2_kg_year / 365

    h2_needed_per_vehicle_day = (
        km_day_vehicle * h2_consumption_kg_100km / 100
    )

    vehicles_supported = daily_h2_production / max(h2_needed_per_vehicle_day, 0.001)

    target_fleet_daily_h2 = (
        vehicle_count
        * km_day_vehicle
        * h2_consumption_kg_100km
        / 100
    )

    fleet_coverage_pct = (
        daily_h2_production / max(target_fleet_daily_h2, 0.001) * 100
    )

    h2_lhv_kwh_kg = 33.33
    useful_h2_energy_mwh = final_h2_kg_year * h2_lhv_kwh_kg / 1000
    recovered_heat_mwh = annual_mwh * thermal_recovery_pct / 100
    total_useful_energy_mwh = useful_h2_energy_mwh + recovered_heat_mwh

    global_efficiency_pct = total_useful_energy_mwh / max(annual_mwh, 0.001) * 100
    cop_equivalent = total_useful_energy_mwh / max(annual_mwh, 0.001)

    electricity_cost = annual_mwh * electricity_price
    estimated_cost_per_kg = electricity_cost / max(final_h2_kg_year, 0.001)

    smr_kg_co2_per_kg_h2 = 9.0
    avoided_co2_t = final_h2_kg_year * smr_kg_co2_per_kg_h2 / 1000

    grid_related_co2_t = annual_mwh * co2_grid_factor / 1000

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Hydrogen output", fmt(final_h2_kg_h, "kg H2/h"))
    m2.metric("Annual hydrogen", fmt(final_h2_t_year, "t H2/year"))
    m3.metric("Vehicles supported", fmt(vehicles_supported, "vehicles"))
    m4.metric("Fleet coverage", fmt(fleet_coverage_pct, "%"))

    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Specific energy", fmt(effective_specific_energy, "kWh/kg H2"))
    m6.metric("Estimated cost", fmt(estimated_cost_per_kg, "EUR/kg H2"))
    m7.metric("Recovered heat", fmt(recovered_heat_mwh, "MWh/year"))
    m8.metric("CO2 avoided vs SMR", fmt(avoided_co2_t, "t CO2/year"))

    m9, m10, m11, m12 = st.columns(4)
    m9.metric("Global efficiency", fmt(global_efficiency_pct, "%"))
    m10.metric("COP equivalent", fmt(cop_equivalent, ""))
    m11.metric("Water required", fmt(theoretical_water_t_year, "t/year"))
    m12.metric("Power-related CO2", fmt(grid_related_co2_t, "t CO2/year"))

    if water_supply_limited:
        st.warning(
            "Water / steam feed rate limits hydrogen production. "
            "Increase feed rate or reduce electric power input."
        )

    st.divider()

    df = pd.DataFrame({
        "Parameter": [
            "Primary energy source",
            "Available electric power",
            "Operating hours",
            "Plasma temperature",
            "Water / steam feed rate",
            "Reactor pressure",
            "Thermal recovery",
            "Catalyst profile",
            "Base specific energy",
            "Effective specific energy",
            "Hydrogen output",
            "Annual hydrogen",
            "Water required",
            "Vehicle fleet target",
            "Average distance",
            "Vehicle consumption",
            "Vehicles supported",
            "Fleet coverage",
            "Recovered heat",
            "Global efficiency",
            "COP equivalent",
            "Estimated cost",
            "CO2 avoided vs SMR",
            "Power-related CO2",
        ],
        "Value": [
            renewable_source,
            electric_power_kw,
            operating_hours,
            plasma_temperature_k,
            water_flow_kg_h,
            pressure_bar,
            thermal_recovery_pct,
            catalyst,
            base_specific_energy,
            effective_specific_energy,
            final_h2_kg_h,
            final_h2_t_year,
            theoretical_water_t_year,
            vehicle_count,
            km_day_vehicle,
            h2_consumption_kg_100km,
            vehicles_supported,
            fleet_coverage_pct,
            recovered_heat_mwh,
            global_efficiency_pct,
            cop_equivalent,
            estimated_cost_per_kg,
            avoided_co2_t,
            grid_related_co2_t,
        ],
        "Unit": [
            "-",
            "kW",
            "h/year",
            "K",
            "kg/h",
            "bar",
            "%",
            "-",
            "kWh/kg H2",
            "kWh/kg H2",
            "kg/h",
            "t/year",
            "t/year",
            "vehicles",
            "km/day/vehicle",
            "kg/100 km",
            "vehicles",
            "%",
            "MWh/year",
            "%",
            "-",
            "EUR/kg H2",
            "t CO2/year",
            "t CO2/year",
        ],
    })

    st.dataframe(df, use_container_width=True, hide_index=True)

    energy_chart = pd.DataFrame({
        "Category": [
            "Electric input",
            "Hydrogen energy",
            "Recovered heat",
            "System losses",
        ],
        "MWh/year": [
            annual_mwh,
            useful_h2_energy_mwh,
            recovered_heat_mwh,
            max(annual_mwh - useful_h2_energy_mwh - recovered_heat_mwh, 0),
        ],
    })

    st.bar_chart(energy_chart.set_index("Category"))

    mobility_chart = pd.DataFrame({
        "Category": [
            "Daily H2 production",
            "Target fleet demand",
        ],
        "kg H2/day": [
            daily_h2_production,
            target_fleet_daily_h2,
        ],
    })

    st.bar_chart(mobility_chart.set_index("Category"))

    st.warning(
        "Integrated conceptual model only. Plasma chemistry, catalytic behavior, "
        "thermal recovery, reactor materials, safety limits, system degradation and "
        "permitting requirements require experimental and engineering validation."
    )

    report_download(scenario, {
        "Primary energy source": renewable_source,
        "Available electric power": fmt(electric_power_kw, "kW"),
        "Operating hours": fmt(operating_hours, "h/year"),
        "Plasma temperature": fmt(plasma_temperature_k, "K"),
        "Water / steam feed rate": fmt(water_flow_kg_h, "kg/h"),
        "Reactor pressure": fmt(pressure_bar, "bar"),
        "Thermal recovery": fmt(thermal_recovery_pct, "%"),
        "Catalyst profile": catalyst,
        "Effective specific energy": fmt(effective_specific_energy, "kWh/kg H2"),
        "Hydrogen output": fmt(final_h2_kg_h, "kg H2/h"),
        "Annual hydrogen": fmt(final_h2_t_year, "t H2/year"),
        "Vehicles supported": fmt(vehicles_supported, "vehicles"),
        "Fleet coverage": fmt(fleet_coverage_pct, "%"),
        "Recovered heat": fmt(recovered_heat_mwh, "MWh/year"),
        "Global efficiency": fmt(global_efficiency_pct, "%"),
        "COP equivalent": fmt(cop_equivalent, ""),
        "Estimated cost": fmt(estimated_cost_per_kg, "EUR/kg H2"),
        "CO2 avoided vs SMR": fmt(avoided_co2_t, "t CO2/year"),
    })
elif scenario == "Geothermal Recovery":
    st.subheader("Geothermal Recovery Scenario")
    c1, c2, c3 = st.columns(3)
    flow_kg_s = c1.number_input("Thermal fluid flow (kg/s)", min_value=1.0, value=80.0, step=5.0)
    delta_t = c2.number_input("Temperature drop Delta T (C)", min_value=1.0, value=45.0, step=2.5)
    conversion_eff = c3.slider("Electric conversion efficiency (%)", 1, 35, 12)

    cp = 4.18
    thermal_mw = flow_kg_s * cp * delta_t / 1000
    electric_mw = thermal_mw * conversion_eff / 100
    annual_mwh = electric_mw * operating_hours
    avoided_co2_t = annual_mwh * co2_grid_factor / 1000

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Thermal power", fmt(thermal_mw, "MWth"))
    m2.metric("Electric power", fmt(electric_mw, "MWe"))
    m3.metric("Annual electricity", fmt(annual_mwh, "MWh"))
    m4.metric("Potential CO2 avoidance", fmt(avoided_co2_t, "t CO2"))

    df = pd.DataFrame({
        "Parameter": ["Flow", "Delta T", "Thermal power", "Conversion efficiency", "Electric power", "Annual output"],
        "Value": [flow_kg_s, delta_t, thermal_mw, conversion_eff, electric_mw, annual_mwh],
        "Unit": ["kg/s", "C", "MWth", "%", "MWe", "MWh/year"],
    })
    st.dataframe(df, use_container_width=True, hide_index=True)
    report_download(scenario, {
        "Thermal power": fmt(thermal_mw, "MWth"),
        "Electric power": fmt(electric_mw, "MWe"),
        "Annual electricity": fmt(annual_mwh, "MWh"),
        "Potential CO2 avoidance": fmt(avoided_co2_t, "t CO2"),
    })

elif scenario == "Water Regeneration":
    st.subheader("Water Regeneration Scenario")
    c1, c2, c3 = st.columns(3)
    flow_m3_day = c1.number_input("Water flow (m3/day)", min_value=1.0, value=500.0, step=25.0)
    energy_kwh_m3 = c2.number_input("Treatment energy (kWh/m3)", min_value=0.05, value=1.2, step=0.05)
    recovery_rate = c3.slider("Recovered clean water (%)", 1, 99, 82)

    annual_water = flow_m3_day * 365
    recovered_water = annual_water * recovery_rate / 100
    annual_mwh = annual_water * energy_kwh_m3 / 1000
    cost = annual_mwh * electricity_price
    co2 = annual_mwh * co2_grid_factor / 1000

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Input water", fmt(annual_water, "m3/year"))
    m2.metric("Recovered water", fmt(recovered_water, "m3/year"))
    m3.metric("Energy demand", fmt(annual_mwh, "MWh/year"))
    m4.metric("Electricity cost", fmt(cost, "EUR"))

    df = pd.DataFrame({
        "Flow": ["Input", "Recovered", "Residual"],
        "m3/year": [annual_water, recovered_water, max(annual_water - recovered_water, 0)],
    })
    st.bar_chart(df.set_index("Flow"))
    report_download(scenario, {
        "Input water": fmt(annual_water, "m3/year"),
        "Recovered water": fmt(recovered_water, "m3/year"),
        "Energy demand": fmt(annual_mwh, "MWh/year"),
        "Electricity cost": fmt(cost, "EUR"),
        "Power-related CO2": fmt(co2, "t CO2"),
    })

else:
    st.subheader("Mobility Hydrogen Demand Scenario")
    c1, c2, c3 = st.columns(3)
    vehicles = c1.number_input("Vehicles", min_value=1, value=100, step=10)
    km_day = c2.number_input("Average distance (km/day/vehicle)", min_value=1.0, value=180.0, step=10.0)
    kg_per_100km = c3.number_input("H2 consumption (kg/100 km)", min_value=0.1, value=7.5, step=0.5)

    daily_h2 = vehicles * km_day * kg_per_100km / 100
    annual_h2_t = daily_h2 * 365 / 1000
    electrolyzer_mwh = annual_h2_t * 1000 * 52 / 1000
    required_power_mw = electrolyzer_mwh / max(operating_hours, 1)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Daily H2 demand", fmt(daily_h2, "kg/day"))
    m2.metric("Annual H2 demand", fmt(annual_h2_t, "t/year"))
    m3.metric("Electricity for H2", fmt(electrolyzer_mwh, "MWh/year"))
    m4.metric("Electrolyzer power", fmt(required_power_mw, "MW"))

    df = pd.DataFrame({
        "Parameter": ["Vehicles", "km/day/vehicle", "H2 consumption", "Daily H2", "Annual H2", "Required power"],
        "Value": [vehicles, km_day, kg_per_100km, daily_h2, annual_h2_t, required_power_mw],
        "Unit": ["count", "km/day", "kg/100km", "kg/day", "t/year", "MW"],
    })
    st.dataframe(df, use_container_width=True, hide_index=True)
    report_download(scenario, {
        "Daily H2 demand": fmt(daily_h2, "kg/day"),
        "Annual H2 demand": fmt(annual_h2_t, "t/year"),
        "Electricity for H2": fmt(electrolyzer_mwh, "MWh/year"),
        "Required electrolyzer power": fmt(required_power_mw, "MW"),
    })

st.divider()
st.markdown(
    """
<div class="h2-note">
<strong>Public safety note:</strong> This simulator uses simplified conceptual equations and public assumptions.
It does not provide construction instructions, operational safety procedures, regulated engineering design,
chemical handling guidance or financial investment advice.
</div>
""",
    unsafe_allow_html=True,
)
