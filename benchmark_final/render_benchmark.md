# Benchmark remoto — Franck–Hertz Virtual Lab

**Fecha:** 8 de diciembre de 2026. **Entorno:** Render gratuito.

## Metodología

Tiempo de adquisición web reportado por el usuario, tres ejecuciones exitosas por configuración. Parámetros comunes: Hg, 180 °C, frenado 1,5 V, máximo 42 V, ruido 0,2, semilla 42, modo rápido y visualización individual.

| Perfil | Paso (V) | Integración (s) | Electrones/s | Puntos | Trayectorias por punto | Total |
|---|---:|---:|---:|---:|---:|---:|
| Baja | 0,5 | 0,5 | 1000 | 85 | 500 | 42500 |
| Alta | 0,1 | 3 | 5000 | 421 | 12000 | 5052000 |

## Resultados

| Perfil | Procesos | Lote máximo | Tiempos (s) | Media (s) | Mediana (s) | Desv. muestral (s) | Solicitudes previstas |
|---|---:|---:|---|---:|---:|---:|---:|
| baja | 1 | 8 | 9.95, 9.56, 10.26 | 9.92 | 9.95 | 0.35 | 11 |
| baja | 2 | 8 | 36.20, 36.76, 36.14 | 36.37 | 36.20 | 0.34 | 11 |
| alta | 1 | 8 | 238.99, 229.48, 243.16 | 237.21 | 238.99 | 7.01 | 53 |
| alta | 2 | 8 | 365.64, 375.44, 357.11 | 366.06 | 365.64 | 9.17 | 53 |
| alta | 1 | 16 | 248.93, 246.00, 245.83 | 246.92 | 246.00 | 1.74 | 27 |

## Interpretación

Con lotes de 8, el speedup (mediana de un proceso dividida por la de dos) es 0,2749 en baja resolución y 0,6536 en alta resolución. La eficiencia convencional S/2 es 13,74 % y 32,68 %, respectivamente. Dos procesos incrementaron el tiempo mediano en 263,82 % y 52,99 %. Con un proceso, el lote máximo de 16 incrementó la mediana en 2,93 % respecto al lote de 8. La diferencia pequeña no demuestra significancia estadística.

La competencia por CPU y el coste de creación y comunicación de procesos son hipótesis, no causas verificadas. Los benchmarks locales del backend no son directamente equivalentes a los tiempos de adquisición web remota.

## Incidencia y limitaciones

Se observó un HTTP 520 intermitente antes de completar las series, con respuesta HTML interpretada como JSON. No se confirmó su causa ni la configuración exacta del intento fallido. No se incluye en las estadísticas de tiempos exitosos ni se estima una tasa de fallos. No se verificaron independientemente los CSV, el tamaño efectivo de los lotes ni el número de solicitudes. No se dispone de perfilado de CPU/RAM. No se probaron lotes de 32 o 64.

## Decisión de producción

Se recomienda mantener `FH_MAX_WORKERS=1` y `FH_MAX_BATCH=8`, la configuración con menor mediana entre las evaluadas. Se conserva la implementación paralela para entornos locales y servidores con mayores recursos. Los datos originales se encuentran en `render_benchmark.json`.
