from __future__ import annotations

from functools import lru_cache
import numpy as np

ELEMENTARY_CHARGE_C = 1.602176634e-19
BOLTZMANN_J_K = 1.380649e-23
TUBE_LENGTH_M = 0.010
EMISSION_CURRENT_PA = 500.0
CURRENT_RESOLUTION_PA = 0.1
INSTRUMENT_NOISE_PA_ROOT_HZ = 0.8

GASES = {
    "Mercurio": {
        "energy": 4.90,
        "contact": 1.2,
        "nominal_c": 180.0,
        "atom_radius_m": 1.5e-10,
        "reference_pressure_pa": 1157.7,
    },
    "Neón": {
        "energy": 18.60,
        "contact": 2.0,
        "nominal_c": 80.0,
        "atom_radius_m": 1.54e-10,
        "reference_pressure_pa": 1000.0,
    },
}

@lru_cache(maxsize=128)
def vapor_pressure_pa(temp_c: float, gas: str) -> float:
    """Mercury vapor pressure from the cited lab relation; Ne uses sealed-gas model."""
    temp_k = temp_c + 273.15
    if gas == "Mercurio":
        # log10(p[Torr]) = -3332.7/T + 10.5457 - 0.848 log10(T)
        pressure_torr = 10 ** (-3332.7 / temp_k + 10.5457 - 0.848 * np.log10(temp_k))
        return float(pressure_torr * 133.322368)
    # Neón se aproxima como gas sellado de volumen fijo: n permanece constante,
    # por lo que P escala con la temperatura absoluta.
    reference_k = GASES[gas]["nominal_c"] + 273.15
    return GASES[gas]["reference_pressure_pa"] * temp_k / reference_k

@lru_cache(maxsize=128)
def mean_free_path_m(temp_c: float, gas: str) -> float:
    """Hard-sphere mean free path from gas density and atomic radius."""
    preset = GASES[gas]
    temp_k = temp_c + 273.15
    pressure = vapor_pressure_pa(temp_c, gas)
    number_density = pressure / (BOLTZMANN_J_K * temp_k)
    radius = preset["atom_radius_m"]
    return 1.0 / (np.sqrt(2.0) * np.pi * number_density * radius**2)

@lru_cache(maxsize=128)
def vapor_ratio(temp_c: float, gas: str) -> float:
    """Relative number density, normalized to the nominal gas temperature."""
    nominal = GASES[gas]["nominal_c"]
    current_density = vapor_pressure_pa(temp_c, gas) / (BOLTZMANN_J_K * (temp_c + 273.15))
    reference_density = vapor_pressure_pa(nominal, gas) / (BOLTZMANN_J_K * (nominal + 273.15))
    return float(current_density / reference_density)


def simulate_trajectories(config: dict, voltage_v: float, seed: int, sample_count: int = 0) -> dict:
    """Monte Carlo electron paths with exponential free flights and discrete losses."""
    rng = np.random.default_rng(seed)
    gas = config["gas"]
    preset = GASES[gas]
    count = max(250, min(12000, int(config["electrons"] * config.get("integration_s", 1.0))))
    path_length = TUBE_LENGTH_M
    free_path = mean_free_path_m(config["temperature_c"], gas)
    energy_spread_ev = 0.18 * (1.0 + 0.8 * config["noise_scale"])
    initial_energy = np.maximum(rng.normal(0.0, energy_spread_ev, count), 0.0)
    effective_voltage = max(0.0, voltage_v - preset["contact"])
    position = np.zeros(count)
    excitations = np.zeros(count, dtype=int)

    # Neutral Hg/Ne collisions are sampled from an exponential free-flight law.
    # Only collisions above the first excitation threshold may transfer a
    # quantized packet; below threshold they are treated as elastic.
    expected_collisions = path_length / free_path
    max_events = min(6000, int(np.ceil(expected_collisions + 10 * np.sqrt(expected_collisions) + 50)))
    rep_positions = [0.0]
    rep_energies = [float(initial_energy[0])]
    rep_events = []
    if not isinstance(sample_count, int) or not 0 <= sample_count <= 100:
        raise ValueError("sample_count debe estar entre 0 y 100")
    sample_events = [[] for _ in range(sample_count)]
    for _ in range(max_events):
        position += rng.exponential(free_path, count)
        active = position < path_length
        if not np.any(active):
            break
        kinetic_energy = (
            initial_energy[active]
            + effective_voltage * position[active] / path_length
            - excitations[active] * preset["energy"]
        )
        above_threshold = kinetic_energy >= preset["energy"]
        active_indices = np.flatnonzero(active)
        # Effective excitation fraction approximates the energy-dependent
        # inelastic cross-section; its smooth maximum is near the first level.
        energy_ratio = kinetic_energy / preset["energy"]
        p_excitation = 0.34 * np.exp(-((energy_ratio - 1.22) / 0.72) ** 2)
        excite = above_threshold & (rng.random(active_indices.size) < p_excitation)
        if active[0]:
            energy_before_collision = float(kinetic_energy[0])
            rep_position = float(position[0] / path_length)
            rep_positions.append(rep_position)
            if excite[0]:
                rep_events.append(rep_position)
                rep_energies.append(max(0.0, energy_before_collision - preset["energy"]))
            else:
                rep_energies.append(max(0.0, energy_before_collision))
        if np.any(excite):
            excited_indices = active_indices[excite]
            excitations[excited_indices] += 1
            if sample_count:
                for idx in excited_indices[excited_indices < sample_count]:
                    sample_events[int(idx)].append(float(position[idx] / path_length))

    final_energy = initial_energy + effective_voltage - excitations * preset["energy"]
    transmitted = final_energy >= config["brake_v"]
    transmission_probability = float(np.mean(transmitted))

    if rep_positions[-1] < 1.0:
        rep_positions.append(1.0)
        rep_energies.append(float(max(0.0, final_energy[0])))

    sample = [{"id": i, "initial_energy_ev": float(initial_energy[i]),
               "events_x": sample_events[i], "final_energy_ev": float(final_energy[i]),
               "transmitted": bool(transmitted[i])} for i in range(sample_count)]
    return {
        **({"sample": sample} if sample_count else {}),
        "transmission_probability": transmission_probability,
        "n_trajectories": count,
        "mean_free_path_mm": free_path * 1000,
        "representative_x": rep_positions,
        "representative_energy_ev": rep_energies,
        "representative_events": rep_events,
        "representative_transmitted": bool(transmitted[0]),
    }


def read_point(config: dict, voltage_v: float, seed: int, sample_count: int = 0) -> dict:
    """Simulate one picoammeter reading from stochastic electron trajectories."""
    rng = np.random.default_rng(seed + 1901)
    gas = config["gas"]
    preset = GASES[gas]
    density = vapor_ratio(config["temperature_c"], gas)
    trajectories = simulate_trajectories(config, voltage_v, seed, sample_count)

    background_current_pa = 0.8
    mean_current_pa = background_current_pa + EMISSION_CURRENT_PA * trajectories["transmission_probability"]
    monte_carlo_uncertainty_pa = EMISSION_CURRENT_PA * np.sqrt(
        trajectories["transmission_probability"]
        * (1.0 - trajectories["transmission_probability"])
        / trajectories["n_trajectories"]
    )
    integration_s = config["integration_s"]
    # Poisson charge-count fluctuations: sigma = e*sqrt(N)/t = sqrt(e*I/t).
    shot_noise_pa = np.sqrt(ELEMENTARY_CHARGE_C * mean_current_pa * 1e-12 / integration_s) * 1e12
    # Didactic electrometer noise input-referred to 1 Hz; averages as 1/sqrt(t).
    instrument_noise_pa = INSTRUMENT_NOISE_PA_ROOT_HZ * config["noise_scale"] / np.sqrt(integration_s)
    sigma_pa = float(np.hypot(shot_noise_pa, instrument_noise_pa))
    raw_current_pa = max(0.0, mean_current_pa + rng.normal(0.0, sigma_pa))
    raw_current_pa = round(raw_current_pa / CURRENT_RESOLUTION_PA) * CURRENT_RESOLUTION_PA

    state = "normal"
    if density < 0.12:
        state = "baja densidad"
    elif density > 3.0:
        state = "presión elevada"
    if integration_s < 0.25 or config["noise_scale"] > 2.0:
        state = "señal ruidosa"
    discharge_v = 68 if gas == "Mercurio" else 82
    if voltage_v >= discharge_v:
        state = "descarga / saturación"
        raw_current_pa = round(min(700.0, 520.0 + (voltage_v - discharge_v) * 6.0) / CURRENT_RESOLUTION_PA) * CURRENT_RESOLUTION_PA

    return {
        **({"_electron_sample": trajectories["sample"]} if sample_count else {}),
        "Voltaje acelerador (V)": float(voltage_v),
        "Corriente bruta (pA)": raw_current_pa,
        "Corriente medida (pA)": raw_current_pa,
        "Incertidumbre instrumental estimada (pA)": sigma_pa,
        "Incertidumbre numérica Monte Carlo (pA)": float(monte_carlo_uncertainty_pa),
        "Trayectorias Monte Carlo": int(trajectories["n_trajectories"]),
        "Ruido de disparo (pA)": float(shot_noise_pa),
        "Ruido del electrómetro (pA)": float(instrument_noise_pa),
        "Estado": state,
        "Semilla de lectura": int(seed),
        "_trayectoria_x": trajectories["representative_x"],
        "_trayectoria_E": trajectories["representative_energy_ev"],
        "_eventos_x": trajectories["representative_events"],
        "_lambda_mm": trajectories["mean_free_path_mm"],
        "_electron_transmitted": trajectories["representative_transmitted"],
    }


def parameter_signature(config: dict) -> tuple:
    """Settings that must remain fixed within one acquired data set."""
    return tuple(config[key] for key in (
        "gas", "temperature_c", "brake_v", "max_v", "step_v",
        "integration_s", "electrons", "noise_scale", "seed",
    ))


