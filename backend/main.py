from typing import Literal
from decimal import Decimal
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .physics import read_point, CURRENT_RESOLUTION_PA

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
    config: Config
    voltage_v: float = Field(..., ge=0, le=90)
    index: int = Field(0, ge=0, le=100000)
    offset_pa: float = Field(..., ge=0, le=700)

def as_dict(config):
    return config.model_dump() if hasattr(config, 'model_dump') else config.dict()

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/calibrate')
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
def point(request: PointRequest):
    c = as_dict(request.config)
    if request.voltage_v > c['max_v']:
        raise HTTPException(422, 'Voltaje superior al máximo configurado')
    row = read_point(c, request.voltage_v, c['seed'] + 10000 + request.index)
    row['Corriente medida (pA)'] = round((row['Corriente bruta (pA)'] - request.offset_pa) / CURRENT_RESOLUTION_PA) * CURRENT_RESOLUTION_PA
    return row
