# Desarrollo del simulador Franck-Hertz en 3D

## Objetivo

Crear un laboratorio web interactivo donde se observe en tres dimensiones el tubo de Franck-Hertz y se midan las caídas periódicas de corriente al variar el voltaje acelerador. La experiencia debe dejar que el usuario infiera la energía de excitación usando medidas de los datos, con ruido e imperfecciones visibles.

## Requisitos funcionales

- Montaje 3D orbitable y ampliable: tubo de vidrio en corte transparente, cátodo emisor, rejilla aceleradora, colector, vapor atómico y trayectorias electrónicas.
- La cámara 3D debe responder a la selección del gas, temperatura, potencial de frenado, voltaje instantáneo y fase de avance del haz.
- Gráfica de corriente colectora frente a voltaje acelerador, adquisición por puntos, barras de incertidumbre y lectura de valores por hover.
- Lecturas manuales con dos cursores/voltajes y diferencia calculada; no mostrar automáticamente la energía de excitación configurada.
- Tabla exportable CSV con datos medidos y estado instrumental.
- Controles para gas, temperatura, voltaje de frenado, límite y paso del barrido, integración, número de electrones, ruido y semilla reproducible.
- Estados observables: régimen nominal, densidad baja/alta, ruido excesivo y descarga/saturación.

## Requisitos físicos

1. Energía adquirida aproximada: `E = max(Va - Vcontacto + dispersión, 0)` en eV.
2. Umbral de excitación: mercurio 4.90 eV; neón 18.60 eV en el modelo didáctico. Documentar los valores y sus fuentes antes de la entrega final.
3. La densidad relativa del vapor varía con la temperatura mediante una aproximación de Clausius-Clapeyron; reducir la temperatura disminuye la probabilidad de colisión.
4. Las colisiones inelásticas sustraen paquetes discretos de energía. La probabilidad de transmisión al colector depende de la energía residual frente al potencial de frenado.
5. El ruido combina dispersión energética y fluctuación estadística/instrumental. Un mayor tiempo de integración debe reducir la fluctuación sin cambiar la media física.
6. Por encima del umbral de descarga la lectura entra en saturación y deja de ser válida para inferir la separación de niveles.

## Diseño tridimensional

- Eje X: dirección del haz; eje Y/Z: sección transversal del tubo.
- Envolvente cilíndrica de vidrio translúcido para mantener los electrodos visibles.
- Cátodo como placa emisora al extremo izquierdo; rejilla de alambres perpendicular al haz; colector al extremo derecho.
- Átomos como puntos distribuidos en el volumen gaseoso. La abundancia visual responde a la temperatura, sin presentarse como conteo cuantitativo de partículas reales.
- Haz como trayectorias doradas. Los marcadores rosados indican colisiones excitantes; su número aumenta con el voltaje instantáneo.
- Orbitación, zoom y hover mediante la cámara Plotly. Mantener etiquetas y unidades visibles.
- Código 3D en funciones separadas del cálculo de la curva para facilitar evolución y rendimiento.

## Fases de trabajo

### Fase 0 - Alcance y base reproducible

- Confirmar mercurio como configuración inicial y dejar neón como alternativa.
- Mantener parámetros y unidades centralizados.
- Preparar dependencias y una instrucción de arranque local.

### Fase 1 - Motor físico

- Implementar dispersión de energía, oportunidades de colisión, pérdidas inelásticas y transmisión frente al potencial de frenado.
- Generar barridos deterministas con semilla y añadir ruido dependiente del tiempo de integración.
- Hacer que densidad baja borre los mínimos y que la descarga marque los datos afectados.

### Fase 2 - Montaje 3D

- Modelar cilindro de vidrio, electrodos, nube de átomos y múltiples trayectorias electrónicas.
- Sincronizar voltaje, temperatura, gas y fase del haz con la escena.
- Añadir leyenda, etiquetas, cámara inicial y orbitación/zoom.

### Fase 3 - Instrumentación y práctica

- Conectar controles, gráfica, incertidumbre, cursor de voltaje y tabla de adquisición.
- Implementar exportación CSV y restablecimiento/reproducibilidad.
- Guiar la secuencia de calibración, barrido, medición de intervalos y prueba de los límites.

### Fase 4 - Validación

- Confirmar que los mínimos nominales tengan separación próxima al voltaje equivalente a la energía de excitación.
- Comparar régimen nominal con baja temperatura, alta temperatura, alto ruido y saturación.
- Revisar que el tiempo de integración cambie la dispersión, no el valor promedio.
- Revisar escala, legibilidad, cámara y rendimiento de la escena 3D.

### Fase 5 - Entregables

- Documento de soporte: contexto histórico, montaje, ecuaciones implementadas, perturbaciones, manual y límites de validez.
- Manual paso a paso para operar el modelo 3D y medir los mínimos.
- Guion de sustentación de 40 minutos con demostración en vivo y ruptura deliberada de supuestos.
- Revisión final contra los lineamientos y la rúbrica del curso.

## Criterios de aceptación

- El usuario puede orbitar y acercar la vista 3D y reconocer los cuatro elementos principales del tubo.
- Cambiar voltaje y temperatura altera las trayectorias/colisiones y la curva según el modelo.
- El barrido presenta oscilaciones periódicas en condiciones nominales y las pierde cuando hay pocas colisiones.
- Los datos tienen ruido reproducible y exportable.
- La inferencia de la energía se realiza a partir de intervalos medidos por el usuario.
- El simulador identifica saturación y no presenta esos puntos como mediciones válidas.
