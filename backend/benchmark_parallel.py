"""Compara barridos secuenciales y multiproceso, incluyendo arranque del pool."""
import argparse
import hashlib
import json
import multiprocessing as mp
import platform
import statistics
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
from .benchmark import CASES
from .parallel import read_task


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=list(CASES), default='alta')
    parser.add_argument('--workers', type=int, nargs='+', default=[1, 2, 4, 6, 8])
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    if args.repeats < 1 or any(w < 1 for w in args.workers) or 1 not in args.workers:
        parser.error('Incluye 1 proceso y usa cantidades positivas.')
    step, electrons, integration = CASES[args.case]
    config = dict(gas='Mercurio', temperature_c=180, brake_v=1.5,
                  max_v=42, step_v=step, electrons=electrons,
                  integration_s=integration, noise_scale=0.2, seed=42)
    tasks = [(config, round(i*step, 8), 10042+i) for i in range(round(42/step)+1)]
    read_task((config, 6.8, 42))
    workers = list(dict.fromkeys(args.workers))
    times = {w: [] for w in workers}
    hashes = {w: [] for w in workers}
    for r in range(args.repeats):
        order = workers if r % 2 == 0 else workers[::-1]
        for w in order:
            start = perf_counter()
            if w == 1:
                rows = list(map(read_task, tasks))
            else:
                with ProcessPoolExecutor(max_workers=w, mp_context=mp.get_context('spawn')) as pool:
                    rows = list(pool.map(read_task, tasks, chunksize=4))
            elapsed = perf_counter()-start
            times[w].append(elapsed)
            hashes[w].append(hashlib.sha256(json.dumps(rows, sort_keys=True, default=float).encode()).hexdigest())
            print(f'{w} procesos | repeticion {r+1}/{args.repeats}: {elapsed:.3f} s', flush=True)
    reference = hashes[1][0]
    baseline_path = Path('benchmark_baseline/baseline_all.json')
    original_hash = None
    if baseline_path.exists():
        original_hash = json.loads(baseline_path.read_text())['cases'][args.case]['sha256']
    result = dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform(), case=args.case, config=config, points=len(tasks), original_sha256=original_hash, results={})
    for w in workers:
        median = statistics.median(times[w])
        result['results'][str(w)] = dict(times_s=times[w], median_s=median, speedup=statistics.median(times[1])/median, hashes=hashes[w], matches_sequential=all(h==reference for h in hashes[w]), matches_original=None if original_hash is None else all(h==original_hash for h in hashes[w]))
    path = Path('benchmark_parallel_results') / f'parallel_{args.case}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
    print(f'Resultados: {path}')


if __name__ == '__main__':
    main()
