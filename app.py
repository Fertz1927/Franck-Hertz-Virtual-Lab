from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="Franck-Hertz 3D", page_icon="⚛️", layout="wide")

GASES = {"Mercurio": {"energy": 4.90, "contact": 1.2, "nominal_c": 180.0},
         "Neón": {"energy": 18.60, "contact": 2.0, "nominal_c": 80.0}}


def vapor_ratio(temp_c: float, nominal_c: float) -> float:
    """Relative vapor density; pedagogical Clausius-Clapeyron approximation."""
    t = temp_c + 273.15
    t0 = nominal_c + 273.15
    if nominal_c < 100.0:  # Neón: tubo sellado a presión aproximadamente constante.
        return t0 / t
    b = 3272.0
    return (10 ** (10.437 - b / t) / t) / (10 ** (10.437 - b / t0) / t0)


@st.cache_data(show_spinner=False)
def sweep(gas: str, temp_c: float, brake_v: float, integration_s: float,
          noise_scale: float, max_v: float, step_v: float, electrons: int,
          seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    preset = GASES[gas]
    e_exc, contact = preset["energy"], preset["contact"]
    voltages = np.arange(0, max_v + step_v / 2, step_v)
    density = vapor_ratio(temp_c, preset["nominal_c"])
    # Probability of an inelastic event per excitation opportunity.
    p_collision = 1.0 - np.exp(-3.0 * density)
    sigma_e = 0.18 * (1 + 0.8 * noise_scale) + 0.12 * max(density - 1, 0)
    ideal, measured, sigma_i, status = [], [], [], []
    n = max(250, int(electrons))
    for voltage in voltages:
        energy = np.maximum(voltage - contact + rng.normal(0, sigma_e, n), 0)
        opportunities = np.floor(energy / e_exc).astype(int)
        losses = rng.binomial(opportunities, np.clip(p_collision, 0, 1))
        residual = np.maximum(energy - losses * e_exc, 0)
        transmitted = residual >= brake_v
        fraction = transmitted.mean()
        current_a = 0.035 + 0.965 * fraction
        # Longer integration reduces counting and instrument noise.
        rel_noise = noise_scale * (0.018 + 0.12 / np.sqrt(n)) / np.sqrt(max(integration_s, 0.05))
        spread = max(0.002, current_a * rel_noise)
        reading = max(0.0, current_a + rng.normal(0, spread))
        state = "normal"
        if density < 0.12:
            state = "baja densidad"
        elif density > 3.0:
            state = "presión elevada"
        if integration_s < 0.25 or noise_scale > 2.0:
            state = "señal ruidosa"
        if voltage >= (68 if gas == "Mercurio" else 82):
            state = "descarga / saturación"
            reading = min(1.35, 1.03 + (voltage - (68 if gas == "Mercurio" else 82)) * 0.012)
        ideal.append(current_a)
        measured.append(reading)
        sigma_i.append(spread)
        status.append(state)
    return pd.DataFrame({"Voltaje acelerador (V)": voltages,
                         "Corriente medida (u.a.)": measured,
                         "Corriente ideal (u.a.)": ideal,
                         "Incertidumbre (u.a.)": sigma_i,
                         "Estado": status})


def add_cylinder_x(fig: go.Figure, x0: float, x1: float, radius: float,
                   color: str, opacity: float, name: str, showlegend: bool = False) -> None:
    theta = np.linspace(0, 2 * np.pi, 48)
    xs = np.linspace(x0, x1, 12)
    xx, tt = np.meshgrid(xs, theta)
    yy, zz = radius * np.cos(tt), radius * np.sin(tt)
    fig.add_trace(go.Surface(x=xx, y=yy, z=zz, surfacecolor=np.zeros_like(xx),
        colorscale=[[0, color], [1, color]], showscale=False, opacity=opacity,
        name=name, showlegend=showlegend, hoverinfo="skip", lighting={"ambient": 0.75, "diffuse": 0.35}))


def add_grid(fig: go.Figure, x: float, color: str, label: str) -> None:
    # Open wire grid plane perpendicular to the electron beam (x axis).
    ys = np.linspace(-0.78, 0.78, 9)
    zs = np.linspace(-0.78, 0.78, 9)
    for y in ys:
        fig.add_trace(go.Scatter3d(x=[x, x], y=[y, y], z=[-0.78, 0.78],
            mode="lines", line={"color": color, "width": 2}, showlegend=False, hoverinfo="skip"))
    for z in zs:
        fig.add_trace(go.Scatter3d(x=[x, x], y=[-0.78, 0.78], z=[z, z],
            mode="lines", line={"color": color, "width": 2}, showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=[x], y=[0], z=[1.02], mode="text", text=[label],
        textfont={"color": color, "size": 12}, showlegend=False, hoverinfo="skip"))


def apparatus_3d(gas: str, va: float, vr: float, temp: float, phase: float,
                 seed: int, sweep_status: str) -> go.Figure:
    """Interactive 3D cutaway tube. Drag to orbit; scroll to zoom."""
    fig = go.Figure()
    # Vacuum tube shell, with a cutaway-like low opacity for visibility.
    add_cylinder_x(fig, -4.0, 4.0, 1.0, "#63c7e8", 0.10, "Tubo de vidrio")
    # End caps and electrode assembly.
    for x in (-3.75, 3.75):
        theta = np.linspace(0, 2*np.pi, 120)
        fig.add_trace(go.Scatter3d(x=np.full_like(theta, x), y=np.cos(theta), z=np.sin(theta),
            mode="lines", line={"color": "#7dd3fc", "width": 5}, showlegend=False, hoverinfo="skip"))
    # Cathode plate.
    yy, zz = np.meshgrid(np.linspace(-0.55, 0.55, 2), np.linspace(-0.72, 0.72, 2))
    fig.add_trace(go.Surface(x=np.full_like(yy, -3.0), y=yy, z=zz,
        colorscale=[[0, "#fb923c"], [1, "#fb923c"]], showscale=False,
        opacity=0.92, name="Cátodo", hovertemplate="Cátodo emisor<extra></extra>"))
    add_grid(fig, -0.2, "#a78bfa", "Rejilla aceleradora")
    # Collector is a thin plate. Its color reflects the retarding potential.
    col = "#ef4444" if vr > 6 else "#67e8f9"
    fig.add_trace(go.Surface(x=np.full_like(yy, 2.35), y=yy, z=zz,
        colorscale=[[0, col], [1, col]], showscale=False, opacity=0.82,
        name="Colector", hovertemplate="Colector · potencial de frenado<extra></extra>"))

    # Gas atoms in a deterministic cloud inside the tube.
    rng = np.random.default_rng(1600 + seed)
    atoms = rng.uniform([-2.7, -0.82, -0.82], [2.1, 0.82, 0.82], size=(88, 3))
    density = vapor_ratio(temp, GASES[gas]["nominal_c"])
    atom_count = int(np.clip(22 + 34 * np.log1p(density), 16, 78))
    atoms = atoms[:atom_count]
    fig.add_trace(go.Scatter3d(x=atoms[:, 0], y=atoms[:, 1], z=atoms[:, 2], mode="markers",
        marker={"size": 3.5, "color": "#94a3b8", "opacity": 0.55}, name=f"Átomos de {gas.lower()}",
        hovertemplate=f"Átomo de {gas.lower()}<extra></extra>"))

    # Electron trajectories. Their energy gain follows the accelerating voltage;
    # positions of excitation events are shown as luminous collision markers.
    e_exc = GASES[gas]["energy"]
    path_color = "#fbbf24" if sweep_status not in ("descarga / saturación",) else "#fb7185"
    for j in range(5):
        y0 = (j - 2) * 0.085
        z0 = ((j % 3) - 1) * 0.11
        x_start, x_end = -2.92, 2.2
        reach = x_start + (x_end - x_start) * phase
        xs = np.linspace(x_start, reach, 100)
        ys_path = y0 + 0.035 * np.sin(xs * 3.1 + j)
        zs_path = z0 + 0.035 * np.cos(xs * 2.4 + j)
        fig.add_trace(go.Scatter3d(x=xs, y=ys_path, z=zs_path, mode="lines",
            line={"color": path_color, "width": 4 if j == 0 else 2},
            name="Trayectorias electrónicas" if j == 0 else None,
            showlegend=j == 0, hoverinfo="skip"))
        # Excitation positions increase with Va; event markers pulse with phase.
        available_energy = max(0.0, va - GASES[gas]["contact"])
        n_events = min(5, int(available_energy // e_exc))
        if n_events:
            event_energy = e_exc * np.arange(1, n_events + 1)
            event_x = -2.92 + (event_energy / max(available_energy, e_exc)) * (2.2 + 2.92)
            event_x = event_x[event_x <= reach]
            if len(event_x):
                fig.add_trace(go.Scatter3d(x=event_x, y=np.full(len(event_x), y0),
                    z=np.full(len(event_x), z0), mode="markers",
                    marker={"size": 7, "color": "#f472b6", "symbol": "diamond",
                            "line": {"color": "#fff1f2", "width": 1}},
                    name="Colisiones inelásticas" if j == 0 else None,
                    showlegend=j == 0, hovertemplate="Colisión inelástica · pérdida de energía<extra></extra>"))
    # Labels at the ends of the assembly.
    fig.add_trace(go.Scatter3d(x=[-3.0, 2.35], y=[0, 0], z=[-0.96, -0.96], mode="text",
        text=["CÁTODO", "COLECTOR"], textfont={"color": "#dbeafe", "size": 11},
        showlegend=False, hoverinfo="skip"))
    fig.update_layout(
        height=520, margin={"l": 0, "r": 0, "t": 46, "b": 0},
        title={"text": "Montaje 3D · tubo de Franck–Hertz", "x": 0.04, "font": {"size": 17}},
        paper_bgcolor="#07111f", plot_bgcolor="#07111f", font={"color": "#dbeafe"},
        legend={"orientation": "h", "y": -0.03, "font": {"size": 10}},
        scene={"bgcolor": "#07111f", "xaxis": {"title": "Eje del haz (cm)", "range": [-4.2, 4.2], "showbackground": False, "gridcolor": "#1e293b"},
               "yaxis": {"title": "y (cm)", "range": [-1.25, 1.25], "showbackground": False, "gridcolor": "#1e293b"},
               "zaxis": {"title": "z (cm)", "range": [-1.25, 1.25], "showbackground": False, "gridcolor": "#1e293b"},
               "aspectmode": "manual", "aspectratio": {"x": 2.6, "y": 1, "z": 1},
               "camera": {"eye": {"x": 1.55, "y": 1.65, "z": 1.15}}},
        uirevision="franck-hertz-camera")
    return fig


def main() -> None:
    st.markdown("<div style='color:#9fb3c8;letter-spacing:.16em;font-size:.75rem'>LABORATORIO VIRTUAL · FÍSICA MODERNA</div>", unsafe_allow_html=True)
    st.title("Franck–Hertz · cámara experimental 3D")
    st.caption("Explora el tubo, barre el voltaje y mide la periodicidad de la corriente colectora.")
    with st.sidebar:
        st.header("Controles del montaje")
        gas = st.selectbox("Gas del tubo", list(GASES), index=0)
        default_temp = GASES[gas]["nominal_c"]
        temp = st.slider("Temperatura del horno (°C)", 30.0, 240.0, float(default_temp), 1.0)
        brake = st.slider("Potencial de frenado (V)", 0.0, 10.0, 1.5, 0.1)
        max_v = st.slider("Límite del voltaje acelerador (V)", 20.0, 90.0, 65.0, 1.0)
        step = st.select_slider("Paso de adquisición (V)", [0.1, 0.2, 0.5, 1.0], value=0.2)
        integration = st.slider("Integración por lectura (s)", 0.05, 5.0, 1.0, 0.05)
        electrons = st.slider("Electrones por punto", 250, 5000, 1500, 250)
        noise = st.slider("Ruido instrumental", 0.0, 3.0, 1.0, 0.1)
        seed = int(st.number_input("Semilla reproducible", 0, 999999, 42))
        va_view = st.slider("Voltaje instantáneo del montaje 3D (V)", 0.0, float(max_v), min(25.0, float(max_v)), 0.1)
        phase = st.slider("Avance de los electrones", 0.0, 1.0, 0.72, 0.01)

    data = sweep(gas, temp, brake, integration, noise, max_v, float(step), electrons, seed)
    density = vapor_ratio(temp, GASES[gas]["nominal_c"])
    current_va = float(np.interp(va_view, data.iloc[:, 0], data.iloc[:, 1]))
    current_status = str(data.iloc[int(np.argmin(abs(data.iloc[:, 0] - va_view)))] ["Estado"])
    top1, top2, top3, top4 = st.columns(4)
    top1.metric("Va instantáneo", f"{va_view:.1f} V")
    top2.metric("Corriente colectora", f"{current_va:.3f} u.a.")
    top3.metric("Densidad relativa del vapor", f"{density:.2f}")
    top4.metric("Estado de operación", current_status)

    scene_col, data_col = st.columns([1.15, 1])
    with scene_col:
        fig3d = apparatus_3d(gas, va_view, brake, temp, phase, seed, current_status)
        st.plotly_chart(fig3d, width="stretch", config={"displaylogo": False, "scrollZoom": True})
        st.caption("Arrastra para orbitar · rueda para acercar · las marcas rosadas representan excitaciones inelásticas.")
    with data_col:
        st.subheader("Curva experimental")
        curve = go.Figure()
        curve.add_trace(go.Scatter(x=data.iloc[:, 0], y=data.iloc[:, 1], mode="lines+markers",
            name="Corriente medida", line={"color": "#38bdf8", "width": 2}, marker={"size": 4},
            error_y={"type": "data", "array": data.iloc[:, 3], "visible": True, "color": "#64748b"}))
        curve.update_layout(height=400, margin={"l": 20, "r": 15, "t": 18, "b": 25},
            paper_bgcolor="#07111f", plot_bgcolor="#07111f", font={"color": "#dbeafe"},
            xaxis_title="Voltaje acelerador Va (V)", yaxis_title="Corriente colectora (u.a.)",
            xaxis={"gridcolor": "#1e293b"}, yaxis={"gridcolor": "#1e293b"},
            shapes=[{"type": "line", "x0": va_view, "x1": va_view, "y0": 0, "y1": 1,
                     "yref": "paper", "line": {"color": "#fbbf24", "dash": "dot"}}])
        st.plotly_chart(curve, width="stretch", config={"displaylogo": False})
        st.caption("Usa zoom y hover para leer puntos. Marca dos voltajes para estimar la separación entre mínimos consecutivos.")
        c1, c2 = st.columns(2)
        with c1:
            v1 = st.number_input("Lectura V₁ (V)", 0.0, float(max_v), 5.0, 0.1)
        with c2:
            v2 = st.number_input("Lectura V₂ (V)", 0.0, float(max_v), 10.0, 0.1)
        st.metric("Separación medida |V₂ − V₁|", f"{abs(v2-v1):.2f} V")

    with st.expander("Registro del barrido y descarga de datos"):
        st.dataframe(data, width="stretch", height=230, hide_index=True)
        csv = data.to_csv(index=False).encode("utf-8")
        st.download_button("Descargar datos CSV", csv, "franck_hertz_datos.csv", "text/csv")
    st.info("Actividad: identifica varios mínimos con la gráfica y estima su separación. Después baja la temperatura y aumenta el ruido para observar cómo empeora la lectura.")


if __name__ == "__main__":
    main()
