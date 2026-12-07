"""Procesamiento independiente de puntos, conservando orden y semillas."""
from .physics import read_point


def read_task(task):
    config, voltage, seed = task
    return read_point(config, voltage, seed)
