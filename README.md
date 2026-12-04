# Laboratorio virtual Franck-Hertz 3D

Primera versión interactiva del simulador de Franck-Hertz. Presenta el tubo y el haz electrónico en una escena 3D orbitable, además del barrido de corriente, controles experimentales y exportación de datos.

## Ejecutar localmente

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

La cámara 3D se puede orbitar arrastrando el ratón y acercar con la rueda. En el panel lateral se ajustan gas, temperatura, potencial de frenado, barrido, integración y ruido. Para la práctica, identifica los mínimos en la curva y mide sus separaciones con los campos de lectura; el resultado físico no se muestra automáticamente.
