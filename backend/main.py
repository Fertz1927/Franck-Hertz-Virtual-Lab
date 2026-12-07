from typing import Literal
from functools import wraps
import os
from threading import Lock
from decimal import Decimal
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .physics import read_point, CURRENT_RESOLUTION_PA

MAX_WORKERS = max(1, min(8, int(os.getenv('FH_MAX_WORKERS', '8')), os.cpu_count() or 1))
MAX_BATCH = max(1, min(64, int(os.getenv('FH_MAX_BATCH', '64'))))
_batch_lock = Lock()

def exclusive(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not _batch_lock.acquire(blocking=False):
            raise HTTPException(503, 'Servidor ocupado; reintenta después')
        try:
            return fn(*args, **kwargs)
        finally:
            _batch_lock.release()
    return wrapped

app = FastAPI(title='Franck-Hertz virtual', version='0.1.0')

class Config(BaseModel):
    gas: Literal['Mercurio', 'Neón'] = 'Mercurio'
    temperature_c: float = Field(180, ge=30, le=240)
    brake_v: float = Field(1.5, ge=0, le=10)
    max_v: float = Field(42, ge=0, le=90)
    step_v: Literal[0.1, 0.2, 0.5, 1.0] = 0.2
    integration_s: float = Field(1, ge=0.05, le=5)
    electrons: int = Field(1000, ge=250, le=5000)
    noise_scale: float = Field(0.2, ge=0, le=3)
    seed: int = Field(42, ge=0, le=999999)

class PointRequest(BaseModel):
    sample_count: Literal[0, 10, 25, 50, 100] = 0
    config: Config
    voltage_v: float = Field(..., ge=0, le=90)
    index: int = Field(0, ge=0, le=100000)
    offset_pa: float = Field(..., ge=0, le=700)

def as_dict(config):
    return config.model_dump() if hasattr(config, 'model_dump') else config.dict()

@app.get('/health')
def health():
    return {'status': 'ok', 'max_workers': MAX_WORKERS, 'max_batch': MAX_BATCH}

@app.post('/calibrate')
@exclusive
def calibrate(config: Config):
    c = as_dict(config)
    samples = [read_point(c, 0.0, c['seed'] + 5000 + i)['Corriente bruta (pA)'] for i in range(5)]
    return {'offset_pa': float(np.mean(samples)), 'spread': float(np.std(samples, ddof=1)), 'samples': samples}

@app.post('/voltages')
def voltages(config: Config):
    step = Decimal(str(config.step_v))
    maximum = Decimal(str(config.max_v))
    return {'voltages': [float(i * step) for i in range(int(maximum // step) + 1)]}

@app.post('/point')
@exclusive
def point(request: PointRequest):
    c = as_dict(request.config)
    if request.voltage_v > c['max_v']:
        raise HTTPException(422, 'Voltaje superior al máximo configurado')
    row = read_point(c, request.voltage_v, c['seed'] + 10000 + request.index, sample_count=request.sample_count)
    row['Corriente medida (pA)'] = round((row['Corriente bruta (pA)'] - request.offset_pa) / CURRENT_RESOLUTION_PA) * CURRENT_RESOLUTION_PA
    return row

# Adquisición por lotes: un único lote paralelo simultáneo por servidor.
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from .parallel import read_task

class BatchRequest(BaseModel):
    sample_count: Literal[0, 10, 25, 50, 100] = 0
    config: Config
    start_index: int = Field(0, ge=0, le=900)
    count: int = Field(24, ge=1, le=64)
    offset_pa: float = Field(..., ge=0, le=700)
    workers: int = Field(6, ge=1, le=8)

@app.post('/batch')
def batch(request: BatchRequest):
    c = as_dict(request.config)
    grid = voltages(request.config)['voltages']
    start = request.start_index
    if start >= len(grid):
        raise HTTPException(422, 'Índice fuera del barrido')
    tasks = [(c, v, c['seed'] + 10000 + i) for i, v in
             enumerate(grid[start:start + min(request.count, MAX_BATCH)], start)]
    if request.sample_count:
        tasks[-1] = (*tasks[-1], request.sample_count)
    workers = min(request.workers, MAX_WORKERS, len(tasks))
    if not _batch_lock.acquire(blocking=False):
        raise HTTPException(503, 'Otro lote está en ejecución; reintenta después')
    try:
        if workers == 1:
            rows = list(map(read_task, tasks))
        else:
            with ProcessPoolExecutor(max_workers=workers, mp_context=get_context('spawn')) as pool:
                rows = list(pool.map(read_task, tasks))
        for row in rows:
            row['Corriente medida (pA)'] = round((row['Corriente bruta (pA)'] - request.offset_pa) / CURRENT_RESOLUTION_PA) * CURRENT_RESOLUTION_PA
        return {'rows': rows, 'workers': workers, 'next_index': start + len(rows)}
    finally:
        _batch_lock.release()

# Recuperación bajo demanda: no modifica los datos del barrido.
class CollectiveRequest(BaseModel):
    config: Config
    voltage_v: float = Field(..., ge=0, le=90)
    index: int = Field(0, ge=0, le=100000)
    sample_count: Literal[10, 25, 50, 100] = 25

@app.post('/collective')
def collective(request: CollectiveRequest):
    c = as_dict(request.config)
    if request.voltage_v > c['max_v']:
        raise HTTPException(422, 'Voltaje superior al máximo configurado')
    seed = c['seed'] + 10000 + request.index
    if not _batch_lock.acquire(blocking=False):
        raise HTTPException(503, 'Adquisición en ejecución; reintenta después')
    try:
        row = read_point(c, request.voltage_v, seed, sample_count=request.sample_count)
        sample = row['_electron_sample']
        return {'voltage_v': request.voltage_v, 'index': request.index,
                'seed': seed, 'sample_count': len(sample), 'sample': sample,
                'transmitted_count': sum(e['transmitted'] for e in sample),
                'n_trajectories': row['Trayectorias Monte Carlo']}
    finally:
        _batch_lock.release()
