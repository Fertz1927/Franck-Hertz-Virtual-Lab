# Laboratorio Virtual de Franck-Hertz

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Three.js](https://img.shields.io/badge/Frontend-Three.js-black)
![Monte Carlo](https://img.shields.io/badge/Simulation-Monte%20Carlo-orange)
![Status](https://img.shields.io/badge/Status-Deployed-success)

## 1. Descripción del proyecto

El Laboratorio Virtual de Franck-Hertz es una aplicación web interactiva desarrollada para simular el experimento de Franck-Hertz mediante métodos computacionales de Monte Carlo.

El proyecto tiene como objetivo reproducir las características fundamentales del experimento, permitiendo estudiar la cuantización de los niveles de energía atómicos mediante la interacción entre electrones acelerados y átomos de un gas.

La aplicación integra un motor de simulación física desarrollado en Python, una interfaz web interactiva, visualización tridimensional, herramientas de adquisición de datos y métodos de análisis numérico.

Su diseño busca combinar el rigor físico, la reproducibilidad computacional y la accesibilidad educativa en un único entorno experimental virtual.

## 2. Demostración en línea

El laboratorio se encuentra desplegado públicamente mediante Render y puede utilizarse directamente desde un navegador web, sin necesidad de instalar dependencias.

**Acceso al laboratorio:** [https://franck-hertz-lab.onrender.com/lab/]

**Repositorio:** https://github.com/Fertz1927/Franck-Hertz-Virtual-Lab

> El servicio utiliza alojamiento gratuito. Después de un periodo de inactividad, el servidor puede requerir un tiempo adicional para iniciar.

## 3. Fundamento físico

El experimento de Franck-Hertz, realizado originalmente en 1914 por James Franck y Gustav Hertz, proporcionó evidencia experimental de la existencia de niveles discretos de energía en los átomos.

En el experimento, los electrones emitidos por un cátodo son acelerados mediante una diferencia de potencial y atraviesan una región que contiene un gas.

Durante su desplazamiento, los electrones pueden transferir energía a los átomos mediante colisiones inelásticas cuando alcanzan la energía necesaria para producir una excitación atómica.

Este fenómeno genera una estructura aproximadamente periódica de máximos y mínimos en la corriente registrada por el colector.

La separación entre mínimos consecutivos permite estimar la energía de excitación característica del gas:

`E_exc ≈ e · ΔV`

Cuando la energía se expresa en electronvoltios, su valor numérico coincide con la separación de potencial expresada en voltios.

### Gases disponibles

| Gas | Energía de excitación de referencia |
|---|---:|
| Mercurio (Hg) | 4,90 eV |
| Neón (Ne) | 18,60 eV |

## 4. Modelo computacional

El motor físico utiliza un método de Monte Carlo para simular estadísticamente el transporte de electrones a través del gas.

El modelo considera:

- Distribución de energía inicial de los electrones.
- Aceleración mediante una diferencia de potencial.
- Potencial de contacto.
- Dependencia de las propiedades del gas con la temperatura.
- Presión y densidad de partículas.
- Camino libre medio.
- Distribución exponencial de las distancias entre eventos de colisión.
- Probabilidad de excitación atómica dependiente de la energía.
- Pérdidas discretas de energía por colisiones inelásticas.
- Potencial de frenado.
- Probabilidad de transmisión hacia el colector.

La corriente eléctrica se estima a partir de la fracción de electrones simulados que consiguen alcanzar el colector.

### Instrumentación virtual

Para aproximar el comportamiento de un sistema experimental de adquisición, se incorporan:

- Corriente de offset.
- Ruido de disparo.
- Ruido del electrómetro.
- Resolución instrumental.
- Incertidumbre numérica de Monte Carlo.
- Calibración de corriente.
- Semillas aleatorias configurables.

El uso de semillas deterministas permite reproducir las mediciones bajo una misma configuración computacional.

## 5. Funcionalidades principales

### Adquisición experimental

- Configuración de los parámetros físicos del experimento.
- Barrido automático del voltaje acelerador.
- Adquisición de mediciones individuales.
- Modos de adquisición rápida y convencional.
- Calibración instrumental.
- Pausa y reanudación del barrido.
- Registro de incertidumbres.
- Exportación de resultados en formato CSV.

### Visualización tridimensional

La aplicación incorpora una representación tridimensional del montaje experimental mediante Three.js.

La visualización permite observar:

- Cátodo y sistema de emisión electrónica.
- Rejilla aceleradora.
- Colector.
- Átomos del gas.
- Desplazamiento de los electrones.
- Eventos de excitación atómica.
- Evolución de la energía electrónica.
- Diferentes perspectivas de cámara.

### Modos de visualización

**Modo individual**

Permite estudiar la trayectoria de un electrón representativo y observar la evolución de su energía durante el recorrido.

**Modo colectivo**

Permite visualizar simultáneamente conjuntos de 10, 25, 50 o 100 electrones, incluyendo la selección de una trayectoria individual dentro del conjunto.

La visualización colectiva utiliza muestras del modelo físico sin modificar las mediciones de corriente ni la secuencia aleatoria de la simulación principal.

### Herramientas de análisis

- Curva de corriente en función del voltaje acelerador.
- Cursores interactivos.
- Identificación manual y automática de mínimos.
- Regresión lineal de las posiciones de los mínimos.
- Estimación de la energía de excitación.
- Error estándar de la pendiente.
- Coeficiente de determinación R².
- Error relativo respecto al valor de referencia.
- Representación de incertidumbres.

## 6. Arquitectura del sistema

El proyecto utiliza una arquitectura híbrida que separa el cálculo científico de la representación gráfica.

### Backend

Desarrollado en Python mediante:

- NumPy.
- FastAPI.
- Uvicorn.
- ProcessPoolExecutor.

El backend se encarga de ejecutar el modelo físico, administrar las semillas aleatorias, calcular las mediciones, realizar la calibración y distribuir el procesamiento de los barridos.

### Frontend

Desarrollado mediante:

- HTML5.
- CSS3.
- JavaScript.
- Three.js.

El frontend administra la interfaz experimental, las gráficas, las herramientas de análisis y las animaciones tridimensionales.

### Flujo de procesamiento

```text
Usuario
   |
   v
Interfaz web (HTML / CSS / JavaScript)
   |
   | Solicitudes HTTP / JSON
   v
API REST (FastAPI)
   |
   v
Motor físico Monte Carlo
   |
   +-- Calibración instrumental
   +-- Simulación de electrones
   +-- Procesamiento paralelo
   +-- Cálculo de incertidumbres
   |
   v
Resultados experimentales
   |
   +-- Curvas de corriente
   +-- Visualización 3D
   +-- Análisis numérico
   +-- Exportación CSV
```

La separación entre adquisición y animación permite ejecutar las mediciones sin depender de la duración de las representaciones visuales.

## 7. Estructura del proyecto

```text
Franck-Hertz-Virtual-Lab/
│
├── backend/
│   ├── __init__.py
│   ├── physics.py
│   ├── main.py
│   ├── parallel.py
│   ├── benchmark.py
│   ├── benchmark_parallel.py
│   ├── smoke_test.py
│   └── test_collective.py
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── apparatus3d.js
│   └── analysis.js
│
├── benchmark_final/
├── serve_frontend.py
├── requirements.txt
├── requirements-production.txt
├── render.yaml
├── README.md
└── LICENSE
```

La estructura anterior destaca los componentes principales de la versión web. El repositorio conserva adicionalmente archivos de documentación y etapas anteriores del desarrollo.

## 8. Optimización computacional

Debido al coste computacional de las simulaciones de Monte Carlo, se implementaron diferentes estrategias de optimización:

- Vectorización de operaciones mediante NumPy.
- Almacenamiento en caché de propiedades físicas del gas.
- Procesamiento paralelo mediante múltiples procesos.
- Agrupación de mediciones en lotes.
- Reducción del número de solicitudes HTTP.
- Desacoplamiento entre adquisición y animación.
- Muestreo determinista para la visualización colectiva.

### Configuraciones de referencia

| Configuración | Mediciones | Trayectorias por punto | Total de trayectorias |
|---|---:|---:|---:|
| Ligera | 85 | 500 | 42.500 |
| Intermedia | 211 | 3.000 | 633.000 |
| Alta | 421 | 12.000 | 5.052.000 |

### Resultados de rendimiento local

Las pruebas de rendimiento se realizaron en un MacBook Air con procesador Apple M1 y 8 GB de memoria RAM.

Para la configuración de alta resolución se obtuvieron los siguientes resultados en una de las campañas de benchmarking:

| Procesos | Tiempo mediano | Aceleración |
|---:|---:|---:|
| 1 | 23,43 s | 1,00x |
| 6 | 5,86 s | 4,00x |
| 8 | 5,37 s | 4,36x |

Estos resultados representan una reducción aproximada del 77,1 % en el tiempo de procesamiento utilizando ocho procesos.

Las mediciones de esta campaña se realizaron antes del ajuste final de sincronización de la visualización colectiva.

### Rendimiento de la versión final

En las pruebas locales de la interfaz web, después del ajuste de sincronización, se obtuvieron los siguientes tiempos medianos:

| Modo | Tiempo |
|---|---:|
| Individual | 8,36 s |
| Colectivo (100 electrones) | 8,62 s |

La incorporación de la visualización colectiva produjo un incremento aproximado del 3,1 % en el tiempo de adquisición durante estas pruebas.

Los tiempos corresponden al entorno local de desarrollo y no deben interpretarse como mediciones de rendimiento del servidor público.

## 9. Reproducibilidad numérica

Uno de los objetivos del proyecto fue garantizar que las optimizaciones computacionales no modificaran los resultados del modelo físico.

Para ello se realizaron comparaciones entre ejecuciones secuenciales y paralelas mediante funciones hash SHA-256 aplicadas a los resultados numéricos.

Las pruebas locales confirmaron la conservación de los resultados de referencia bajo las configuraciones evaluadas.

También se verificó que la incorporación del modo colectivo no alterara las mediciones generadas por el motor físico.

La reproducibilidad depende de mantener las mismas condiciones iniciales, parámetros, semillas y un entorno computacional compatible.

## 10. Validación del modelo físico

Para evaluar el comportamiento del modelo se realizó un barrido de alta resolución utilizando mercurio.

### Parámetros de simulación

| Parámetro | Valor |
|---|---:|
| Gas | Mercurio |
| Temperatura | 180 °C |
| Potencial de frenado | 1,5 V |
| Voltaje máximo | 42 V |
| Paso de voltaje | 0,1 V |
| Tiempo de integración | 3 s |
| Parámetro de electrones | 5.000 |
| Nivel de ruido | 0,2 |
| Semilla aleatoria | 42 |
| Mediciones | 421 |
| Trayectorias totales | 5.052.000 |

### Resultados

Mediante la identificación de los mínimos de corriente y el ajuste lineal de sus posiciones se obtuvo:

| Magnitud | Resultado |
|---|---:|
| Energía de excitación de referencia | 4,9000 eV |
| Energía de excitación estimada | 4,9452 eV |
| Error estándar de la pendiente | 0,0107 eV |
| Error relativo | 0,9232 % |
| Coeficiente de determinación R² | 0,99997 |

Estos resultados muestran que el modelo reproduce la estructura periódica característica de la curva de Franck-Hertz.

La energía de excitación de referencia es un parámetro de entrada del modelo. Por tanto, este resultado constituye una validación interna de la simulación y del procedimiento de análisis, no una medición experimental independiente de dicha energía.

El error estándar reportado corresponde al ajuste lineal y no representa la totalidad de las incertidumbres físicas del modelo.

## 11. Instalación y ejecución local

### Requisitos

- Python.
- Git.
- Navegador web moderno.
- Conexión a Internet para los recursos externos utilizados por la interfaz.

### Clonar el repositorio

```bash
git clone https://github.com/Fertz1927/Franck-Hertz-Virtual-Lab.git

cd Franck-Hertz-Virtual-Lab
```

### Crear un entorno virtual

```bash
python3 -m venv .venv
```

En macOS y Linux:

```bash
source .venv/bin/activate
```

En Windows:

```powershell
.venv\Scripts\activate
```

### Instalar las dependencias

```bash
python -m pip install --upgrade pip

pip install -r requirements-production.txt
```

### Ejecutar la aplicación

```bash
python -m uvicorn serve_frontend:app --host 127.0.0.1 --port 8000
```

Abrir en el navegador:

```text
http://127.0.0.1:8000/lab/
```

### Documentación de la API

FastAPI proporciona documentación interactiva de los servicios disponibles:

```text
http://127.0.0.1:8000/docs
```

## 12. Configuración recomendada para una primera simulación

Para realizar una prueba rápida del laboratorio virtual se recomienda utilizar:

| Parámetro | Valor |
|---|---:|
| Gas | Mercurio |
| Temperatura | 180 °C |
| Voltaje de frenado | 1,5 V |
| Voltaje máximo | 42 V |
| Paso de voltaje | 0,5 V |
| Tiempo de integración | 0,5 s |
| Parámetro de electrones | 1.000 |
| Nivel de ruido | 0,2 |
| Semilla | 42 |
| Modo de adquisición | Rápido |

Esta configuración genera 85 mediciones y un total de 42.500 trayectorias de Monte Carlo.

## 13. Despliegue en producción

La aplicación se encuentra desplegada mediante un servicio web de Render.

### Comando de construcción

```bash
pip install -r requirements-production.txt
```

### Comando de inicio

```bash
python -m uvicorn serve_frontend:app --host 0.0.0.0 --port $PORT
```

### Variables de entorno

| Variable | Valor |
|---|---:|
| FH_MAX_WORKERS | 1 |
| FH_MAX_BATCH | 8 |
| PYTHON_VERSION | 3.11.11 |
| OPENBLAS_NUM_THREADS | 1 |
| OMP_NUM_THREADS | 1 |
| WEB_CONCURRENCY | 1 |

La configuración de producción limita el procesamiento paralelo y el tamaño de los lotes para adaptar la aplicación a los recursos disponibles en el alojamiento gratuito.

### Validación funcional

La primera versión pública superó las pruebas funcionales de:

- Acceso mediante URL pública.
- Carga de la visualización tridimensional.
- Configuración de los procesos disponibles.
- Calibración instrumental.
- Adquisición rápida.
- Visualización individual.
- Visualización colectiva.
- Detección de mínimos y regresión.
- Exportación CSV.
- Acceso desde otro dispositivo.

## 14. Limitaciones del modelo

El laboratorio constituye una representación computacional simplificada del experimento de Franck-Hertz.

Entre sus principales limitaciones se encuentran:

- Transporte electrónico predominantemente unidimensional.
- Representación simplificada de las interacciones electrón-átomo.
- Uso de energías de excitación características preestablecidas.
- Ausencia de una descripción cuántica microscópica completa.
- Representación aproximada de los efectos instrumentales.
- Dependencia de la precisión estadística respecto al número de trayectorias.
- Recursos computacionales limitados en el servidor público.

La representación tridimensional tiene una finalidad educativa y no constituye una reconstrucción microscópica exacta de las trayectorias electrónicas reales.

El simulador está concebido como una herramienta complementaria para la enseñanza, el análisis y la experimentación computacional.

## 15. Trabajo futuro

Las posibles extensiones del proyecto incluyen:

- Integración de MLflow para el seguimiento de experimentos.
- Registro automatizado de parámetros, métricas y resultados.
- Implementación de trayectorias electrónicas multidimensionales.
- Incorporación de modelos de colisión más detallados.
- Comparación con datos experimentales reales.
- Optimización del rendimiento en servidores remotos.
- Validación cuantitativa de la reproducibilidad en producción.
- Ampliación de las herramientas de análisis estadístico.

## 16. Autores

Proyecto desarrollado con asistencia de OpenAI, dirigido por:

- Sebastián Fernández Téllez.
- Eduardo Ferrer.

**Universidad:** Universidad del Valle

**Programa académico:** Física

**Asignatura:** Física Fundamental V

**Año:** 2026

## 17. Referencias

1. Franck, J., & Hertz, G. (1914). Über Zusammenstöße zwischen Elektronen und den Molekülen des Quecksilberdampfes und die Ionisierungsspannung desselben. Verhandlungen der Deutschen Physikalischen Gesellschaft, 16, 457–467.

2. Metropolis, N., & Ulam, S. (1949). The Monte Carlo Method. Journal of the American Statistical Association, 44(247), 335–341.

3. NumPy Documentation. https://numpy.org/doc/

4. FastAPI Documentation. https://fastapi.tiangolo.com/

5. Three.js Documentation. https://threejs.org/docs/

6. Python — Concurrent Futures. https://docs.python.org/3/library/concurrent.futures.html

## 18. Licencia

Consultar el archivo [LICENSE] incluido en el repositorio.

---

**Laboratorio Virtual de Franck-Hertz — Versión 1.0.0**

Física experimental · Simulación Monte Carlo · Computación científica · Visualización interactiva