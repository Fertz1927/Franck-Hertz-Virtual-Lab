"""Benchmark del motor Franck-Hertz, sin interfaz ni HTTP."""
import argparse
import csv
import hashlib
import json
import platform
import statistics
from pathlib import Path
from time import perf_counter

import numpy as np
from .physics import read_point

CASES = {'ligera': (0.5, 1000, 0.5), 'intermedia': (0.2, 3000, 1.0), 'alta': (0.1, 5000, 3.0)}


def run_case(name, repeats):
    step, electrons, integration = CASES[name]
    config = dict(gas='Mercurio', temperature_c=180, brake_v=1.5,
                  max_v=42, step_v=step, electrons=electrons,
                  integration_s=integration, noise_scale=0.2, seed=42)
    voltages = [round(i * step, 8) for i in range(round(42 / step) + 1)]
    read_point(config, 6.8, 42)  # calentamiento, fuera de la medicion
    times, hashes = [], []
    for r in range(repeats):
        start = perf_counter()
        rows = [read_point(config, v, config['seed'] + 10000 + i)
                for i, v in enumerate(voltages)]
        elapsed = perf_counter() - start
        times.append(elapsed)
        hashes.append(hashlib.sha256(json.dumps(rows, sort_keys=True, default=float).encode()).hexdigest())
        print(f'{name}: repeticion {r+1}/{repeats}: {elapsed:.3f} s', flush=True)
    total = sum(row['Trayectorias Monte Carlo'] for row in rows)
    median = statistics.median(times)
    output = Path('benchmark_results')
    output.mkdir(exist_ok=True)
    public = [{k: v for k, v in row.items() if not k.startswith('_')} for row in rows]
    with (output / f'{name}.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(public[0]))
        writer.writeheader()
        writer.writerows(public)
    return dict(config=config, points=len(rows), trajectories=total,
                times_s=times, median_s=median, mean_point_ms=1000*median/len(rows),
                trajectories_per_s=total/median, reproducible=len(set(hashes))==1,
                sha256=hashes[0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=['all', *CASES], default='all')
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error('--repeats debe ser positivo')
    results = dict(python=platform.python_version(), numpy=np.__version__,
                   platform=platform.platform(), cases={})
    for name in CASES if args.case == 'all' else [args.case]:
        results['cases'][name] = run_case(name, args.repeats)
    path = Path('benchmark_results') / f'baseline_{args.case}.json'
    path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(results, indent=2, ensure_ascii=False))
    print(f'Resultados: {path}')


if __name__ == '__main__':
    main()
