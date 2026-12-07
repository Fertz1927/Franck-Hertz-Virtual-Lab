"""Check that optional trajectory sampling preserves the measurement."""
from .physics import read_point, GASES


def main():
    tests = 0
    for gas, temp in [('Mercurio', 180), ('Neón', 80)]:
        config = dict(gas=gas, temperature_c=temp, brake_v=1.5, max_v=42,
                      step_v=0.1, integration_s=3, electrons=5000,
                      noise_scale=0.2, seed=42)
        for voltage in (0, 6.8, 20, 42):
            seed = 10042 + round(voltage * 10)
            baseline = read_point(config, voltage, seed)
            for n in (10, 25, 50, 100):
                row = read_point(config, voltage, seed, sample_count=n)
                sample = row.pop('_electron_sample')
                assert row == baseline
                assert len(sample) == n
                assert sample[0]['events_x'] == baseline['_eventos_x']
                assert sample[0]['transmitted'] == baseline['_electron_transmitted']
                for i, e in enumerate(sample):
                    assert e['id'] == i
                    assert e['events_x'] == sorted(e['events_x'])
                    assert all(0 <= x < 1 for x in e['events_x'])
                    expected = e['initial_energy_ev'] + max(0, voltage-GASES[gas]['contact']) - len(e['events_x'])*GASES[gas]['energy']
                    assert abs(expected-e['final_energy_ev']) < 1e-10
                    assert e['transmitted'] == (e['final_energy_ev'] >= config['brake_v'])
                tests += 1
    print(f'OK: {tests} comparaciones, sin cambios en las mediciones.')

if __name__ == '__main__':
    main()
