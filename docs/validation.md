# Validacion de la calibracion

Fecha: 2026-07-06.

## Entorno validado

- Ubuntu 24.04.
- ns-3.48, commit `d2add90b452d600cfb4859baed8e9ea633519447`.
- 5G-LENA 5.0, commit `47a3adc263f773556eaadac5a5341458dbc61c47`.
- Perfil `default`, modulo `nr`, sin SU-MIMO/Eigen.
- Compilacion y ejecucion en CPU, sin GPU.

## Smoke test

Escenario de dos UEs, dos BWPs de 50 MHz, mu=2 para el flujo corto y mu=1
para eMBB, con 500 paquetes/s por flujo durante una ventana util de 200 ms.

| Servicio | Entrega | Throughput | Retardo medio | P99 aproximado |
|---|---:|---:|---:|---:|
| Flujo corto | 100/100 | 0.512 Mbps | 0.887 ms | 0.9 ms |
| eMBB | 100/100 | 5.120 Mbps | 1.734 ms | 2.7 ms |

## Campana de calibracion

Se completaron 234 simulaciones: 128 para la busqueda y validacion de BWP,
40 para la ablacion de numerologia, 18 para la sensibilidad 5QI 80/85 y 48 para
la sensibilidad de escalamiento con 4 y 8 UEs. Cada ejecucion produjo texto, XML
de FlowMonitor y log sin errores. El postprocesamiento genero 468 observaciones
de servicio y 100 grupos agregados.

El cribado usa tres semillas para las cinco particiones. La validacion amplia
el baseline y 20/80 a diez semillas por carga; la ablacion de numerologia usa
diez semillas emparejadas. Las sensibilidades QoS y numero de UEs conservan
tres semillas porque funcionan como controles de robustez, no como el nucleo de
validacion estadistica.

La carga intermedia agregada despues de la primera calibracion captura el cambio
de regimen del baseline:

| Carga eMBB [paq/s] | Entrega eMBB | P99 eMBB [ms] | Region |
|---:|---:|---:|---|
| 4000 | 0.9981 | 2.0 | Sin congestion |
| 8000 | 0.9979 | 3.8 | Sin congestion |
| 10000 | 0.9257 | 59.0 | Transicion |
| 12000 | 0.7713 | 181.2 | Saturacion |

## Resultado principal

La particion 20/80 es la recomendacion tras la validacion:

- Es Pareto-eficiente en 4/4 niveles de carga.
- Tiene la mejor media factible de throughput en 3/4 cargas.
- Reduce el P99 medio del flujo corto entre 35.5% y 36.7% frente al BWP
  compartido.
- Cumple el SLA experimental de P99 <= 5 ms y entrega >= 99% incluso al usar
  los limites conservadores de los IC95.

En 8000 paquetes/s, el baseline obtiene 245.249 Mbps y 20/80 obtiene 245.245
Mbps: la diferencia de 0.004 Mbps es despreciable, mientras el P99 del flujo
corto baja de 2.1 ms a 1.330 ms. En transicion y saturacion, 20/80 obtiene una
media de 291.491 Mbps frente a 284.352 Mbps del baseline; su IC95 de throughput
[275.961, 307.020] Mbps contiene el valor del baseline, por lo que esa diferencia
no debe presentarse como estadisticamente concluyente.

En cambio, los IC95 de P99 URLLC no se solapan: 20/80 obtiene [0.950, 1.710] ms
frente a 2.100 ms constantes del baseline en cargas de 8000 a 12000 paquetes/s.
La evidencia de reduccion de latencia es, por tanto, mucho mas fuerte que la de
incremento de throughput.

El analisis pareado por `RngRun` confirma esta lectura: el delta P99 20/80 menos
baseline es -0.710 ms [IC95 -1.045, -0.375] a carga baja y -0.770 ms
[IC95 -1.150, -0.390] en las demas cargas. Los intervalos excluyen cero. El
delta de throughput a carga alta es +7.139 Mbps [IC95 -8.385, 22.662], por lo
que no es concluyente. La entrega URLLC mejora de forma pequena pero consistente
y su IC95 pareado tambien excluye cero en las cuatro cargas.

Los valores completos y sus intervalos estan en `docs/results-analysis.md`.

## Busqueda fina y ablacion de numerologia

La malla valida incluye 15/85, 20/80, 25/75, 30/70 y 40/60. Las particiones
5/95 y 10/90 se trataron como pruebas de frontera y se excluyeron de la
comparacion porque el flujo corto obtuvo cero recepciones incluso al reducir su
tasa en 10 MHz; esto establece un limite operativo del escenario, no una
medicion comparable de rendimiento.

20/80 domina a 15/85 y 25/75 en las cuatro cargas: ofrece menor P99 URLLC y
throughput eMBB igual o mayor. Tambien supera el throughput medio de 30/70 y
40/60 bajo carga, sin perder el cumplimiento del SLA.

La ablacion pareada mantiene fija la particion 20/80 y cambia solo la
numerologia URLLC de mu=1 a mu=2. Con diez semillas, mu=2 reduce el P99 en
0.620 ms [IC95 0.328, 0.912] a carga 4000 y en 0.630 ms
[IC95 0.319, 0.941] en las demas cargas. El efecto de latencia es concluyente
en 4/4 cargas. La diferencia de throughput no es concluyente: a carga alta es
+12.772 Mbps [IC95 -0.155, 25.699]. Por tanto, la evidencia permite atribuir
una parte medible de la mejora de P99 a la numerologia, pero no afirmar que
mu=2 incremente el throughput.

## Control experimental confirmado

Entre configuraciones se mantienen constantes:

- 100 MHz de ancho de banda total entre 3.45 y 3.55 GHz.
- 35 dBm de potencia total, distribuida proporcionalmente por ancho de banda.
- Un gNB, seis UEs en la campana principal, posiciones y semilla emparejadas
  por numero de corrida.
- Canal 3GPP UMi, fading ThreeGpp, sin shadowing y misma topologia.
- Tamano y tasa del flujo corto; solo varia la carga eMBB declarada.

## Sensibilidad al numero de UEs

Se repitio la comparacion baseline/20-80 con 4 y 8 UEs, y se reutilizaron las
corridas 1-3 de la campana principal para el punto de 6 UEs. En todos los casos
los UEs se reparten por igual entre URLLC y eMBB, y se mantiene la tasa por
flujo; por tanto, esta prueba aumenta tambien la carga agregada y debe leerse
como sensibilidad de escalamiento, no como densidad aislada.

El delta medio de P99 URLLC favorece a 20/80 en las 12 combinaciones de carga y
numero de UEs, con reducciones entre 0.600 ms y 0.733 ms frente al baseline del
mismo tamano. Sin embargo, los IC95 con tres semillas contienen cero en todos
los puntos, por lo que esta sensibilidad respalda la direccion de la tendencia
pero no reemplaza la validacion pareada de diez semillas en el caso principal de
6 UEs. Los deltas de throughput eMBB son nulos o tienen intervalos amplios, asi
que tampoco se presentan como ganancias concluyentes.

La tabla completa esta en `results/processed/ue_sensitivity.csv` y la figura en
`results/figures/ue_sensitivity.png`.

## Sensibilidad 5QI 80/85

Se repitieron el baseline compartido y la particion 20/80 en las cargas 4000,
10000 y 12000 paquetes/s, con las mismas tres semillas. Para 5QI 85 se uso el
perfil Delay-Critical GBR y una tasa GBR/MBR de 6.144 Mbps por flujo, incluyendo
los 28 bytes de cabeceras IPv4/UDP observados por FlowMonitor.

| Arquitectura | Carga | Delta P99 85-80 | Delta entrega 85-80 | Delta throughput eMBB 85-80 |
|---|---:|---:|---:|---:|
| Compartido | 4000 | 0.000 ms | 0.000000 | 0.000 Mbps |
| Compartido | 10000 | 0.000 ms | 0.000000 | 0.000 Mbps |
| Compartido | 12000 | 0.000 ms | 0.000000 | 0.000 Mbps |
| 20/80 | 4000 | 0.000 ms | 0.000000 | 0.000 Mbps |
| 20/80 | 10000 | 0.000 ms | 0.000000 | 0.000 Mbps |
| 20/80 | 12000 | 0.000 ms | 0.000000 | 0.000 Mbps |

El escenario utiliza `NrMacSchedulerTdmaRR`, valor predeterminado de 5G-LENA,
y un flujo por UE. Por tanto, cambiar el 5QI no modifica la politica de reparto
del scheduler. El resultado confirma que la mejora 20/80 observada depende del
aislamiento por BWP y la numerologia, no de la etiqueta 5QI. No demuestra que
ambos perfiles sean equivalentes bajo un scheduler QoS-aware.

## Alcance estadistico y QoS

Los IC95 usan t de Student. Diez semillas reducen de forma importante la
incertidumbre de baseline/20-80, aunque el throughput de 20/80 en saturacion
mantiene variabilidad suficiente para impedir afirmar una ganancia concluyente.
Los candidatos descartados y las sensibilidades QoS/UE conservan tres semillas
porque cumplen una funcion de cribado y robustez, no de validacion final. La
ablacion de numerologia usa diez pares y permite aislar ese factor con mayor
confianza.

La busqueda principal usa 5QI 80 como proxy URLLC y la sensibilidad incorpora
5QI 85 Delay-Critical GBR. Ninguno constituye por si solo una validacion URLLC
extremo a extremo; el SLA de 5 ms/99% sigue siendo una definicion experimental
del proyecto.
