from .physics import read_point

if __name__ == '__main__':
    config = dict(gas='Mercurio', temperature_c=180, brake_v=1.5,
                  electrons=250, integration_s=1.0, noise_scale=0.2,
                  max_v=42, step_v=0.2, seed=42)
    result = read_point(config, 6.8, 42)
    assert result == read_point(config, 6.8, 42)
    print({k: v for k, v in result.items() if not k.startswith('_')})
    print('Prueba de reproducibilidad correcta.')
