# Optimizacion URLLC/eMBB en 5G NR

Proyecto final de Comunicaciones Moviles para estudiar la coexistencia de trafico
URLLC y eMBB mediante *Bandwidth Parts* (BWPs) y numerologias diferenciadas en
5G NR.

## Pregunta de investigacion

¿Que particion de ancho de banda y combinacion de numerologias reduce la
latencia del servicio URLLC sin degradar innecesariamente el throughput eMBB?

La linea base usa un unico BWP compartido. Las alternativas separan ambos
servicios en dos BWPs y exploran distintas proporciones de espectro. La
configuracion recomendada se elige bajo restricciones explicitas de latencia y
entrega URLLC.

## Tecnologia

- ns-3.48 y 5G-LENA 5.0.
- Modelo de canal 3GPP TR 38.901 UMi.
- Dos flujos UDP: URLLC con paquetes cortos y eMBB con carga de banda ancha.
- FlowMonitor para throughput, retardo, jitter, tasa de entrega e histogramas
  con resolucion de 0.1 ms.
- Python para ejecutar campanas, agregar resultados, seleccionar configuraciones
  y generar figuras.

No se requiere GPU. Los scripts usan un solo proceso y el perfil de desarrollo
por defecto para funcionar en equipos con memoria limitada. Para la campana
final puede usarse `BUILD_PROFILE=release JOBS=2 ./scripts/bootstrap_5g_lena.sh`.
El soporte SU-MIMO basado en Eigen se desactiva porque no forma parte de la
pregunta de investigacion y aumenta considerablemente el costo de compilacion.

## Inicio rapido

```bash
./scripts/bootstrap_5g_lena.sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python -m bwp_optimizer.run_campaign --config configs/campaign.json --jobs 2
python -m bwp_optimizer.analysis
python -m bwp_optimizer.plot_results
python -m bwp_optimizer.optimize
```

Para una comprobacion rapida de toda la matriz usando una sola corrida por
punto:

```bash
python -m bwp_optimizer.run_campaign --runs-per-point 1
```

Si una campana se interrumpe, `--resume` reutiliza las salidas completas y
continua sin repetirlas. `analysis` genera la comparacion contra el baseline,
los intervalos de confianza del 95% y el informe `docs/results-analysis.md`.
La metodologia de la comparacion 5QI 80/85 se documenta en
`docs/qos-sensitivity.md`; la malla de particiones y la ablacion de numerologia,
en `docs/search-space.md`.

El postprocesamiento tambien repite la seleccion sobre veinte pares de umbrales
SLA y genera `sla_sensitivity.png`. La sensibilidad de escalamiento compara 4,
6 y 8 UEs con semillas emparejadas y tasas por flujo constantes.

Para preparar la exposicion final se incluyen `docs/presentation-guide.md`,
`docs/demo-reproducible.md` y `docs/defense-qa.md`.

`--jobs 2` ejecuta dos puntos independientes en paralelo. Es la configuracion
validada para este equipo; aumentar el valor consume mas CPU y memoria y no es
necesario para reproducir los resultados.

El primer comando descarga las versiones compatibles del simulador, genera el
escenario a partir del ejemplo oficial `cttc-nr-demo`, reemplaza el segundo
perfil por un flujo eMBB no-GBR y ejecuta una prueba corta.

## Estructura

```text
configs/             Matriz de experimentos reproducible
docs/                Propuesta, metodologia y documentos de referencia
external/            ns-3/5G-LENA local (ignorado por Git)
scripts/             Instalacion, preparacion y prueba rapida
src/bwp_optimizer/   Campanas, parser, analisis y optimizador
tests/               Pruebas unitarias del postprocesamiento
results/             Datos procesados y figuras generadas
```

## Alcance actual

El proyecto compara un BWP compartido con BWPs separados, barre cinco
particiones operativas entre 15/85 y 40/60, varia cuatro niveles de carga y
aisla el efecto de la numerologia mediante semillas emparejadas. La mejor
configuracion se selecciona con restricciones URLLC y dominancia de Pareto. Los
percentiles P95/P99/P99.9 se estiman con el histograma de FlowMonitor usando
bins de 0.1 ms; deben presentarse como aproximaciones con esa resolucion, no
como mediciones continuas exactas.

La configuracion recomendada es 20/80 con mu=2 para URLLC y mu=1 para eMBB.
Frente al baseline, reduce el P99 URLLC entre 35.5% y 36.7%; la comparacion
pareada confirma que esa reduccion es concluyente en las cuatro cargas. No se
afirma una ganancia concluyente de throughput eMBB porque sus IC95 incluyen
cero.

La busqueda principal usa 5QI 80 y un SLA experimental de 5 ms/99% como proxy
de trafico URLLC. 3GPP clasifica 5QI 80 como low-latency eMBB, por lo que el
proyecto incorpora una sensibilidad controlada con 5QI 85 Delay-Critical GBR.
Esta comparacion permite separar el efecto del perfil QoS del efecto de aislar
los servicios mediante BWPs; ninguno de los dos casos debe presentarse como una
certificacion URLLC extremo a extremo.

## Reproducibilidad

Las versiones del simulador estan fijadas en `scripts/bootstrap_5g_lena.sh`. Los
resultados finales deben generarse con varias corridas y reportar media,
desviacion, IC95 y parametros completos. No se versionan binarios ni resultados
masivos porque pueden regenerarse.
