# Validacion inicial

Fecha: 2026-07-05.

## Entorno validado

- Ubuntu 24.04.
- ns-3.48, commit `d2add90b452d600cfb4859baed8e9ea633519447`.
- 5G-LENA 5.0, commit `47a3adc263f773556eaadac5a5341458dbc61c47`.
- Perfil `default`, modulo `nr`, sin SU-MIMO/Eigen.
- Compilacion y ejecucion sin GPU.

## Smoke test

Escenario de dos UEs, dos BWPs de 50 MHz, mu=2 para URLLC y mu=1 para eMBB,
con 500 paquetes/s por flujo durante una ventana util de 200 ms.

| Servicio | Entrega | Throughput | Retardo medio | P99 aproximado |
|---|---:|---:|---:|---:|
| URLLC | 100/100 | 0.512 Mbps | 0.887 ms | 0.9 ms |
| eMBB | 100/100 | 5.120 Mbps | 1.734 ms | 2.7 ms |

## Prueba integrada del orquestador

Se ejecuto una muestra del baseline compartido con seis UEs, carga URLLC de
6000 paquetes/s por flujo y carga eMBB de 4000 paquetes/s por flujo. El parser,
la agregacion CSV, la grafica y el selector terminaron correctamente.

Resultado preliminar de esa unica muestra:

- P99 URLLC aproximado: 2.0 ms.
- Entrega URLLC: 0.998125.
- Throughput eMBB agregado: 122.650 Mbps.

Estos valores prueban el funcionamiento del pipeline, pero **no son resultados
finales**: falta ejecutar todas las configuraciones, cargas y semillas antes de
extraer conclusiones.

## Campana de desarrollo completa

Se ejecutaron las 12 combinaciones de cuatro particiones y tres cargas con una
semilla por punto. A carga alta, el baseline compartido obtuvo P99 URLLC de
2.1 ms y throughput eMBB de 284.339 Mbps; la particion 20/80 obtuvo 1.0 ms y
304.269 Mbps, respectivamente. Es una señal util para calibrar el estudio, pero
todavia no constituye evidencia estadistica porque cada punto tiene una sola
corrida.
