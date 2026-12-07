"""Procesamiento independiente de puntos, conservando orden y semillas."""
from .physics import read_point


def read_task(task):
    config, voltage, seed, *sample = task
    return read_point(config, voltage, seed, sample_count=sample[0] if sample else 0)
