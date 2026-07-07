# Analisis de resultados

Fecha de generacion: 2026-07-07.

## Resultado ejecutivo

La configuracion recomendada tras la validacion es **split_20_80**. Permanece en la frontera de Pareto en 4/4 niveles de carga: no existe otra configuracion probada que mejore simultaneamente su P99 URLLC y su throughput eMBB medio.

Los IC95 se calculan con t de Student. La validacion usa diez semillas para shared_mu1, split_20_80; el cribado conserva tres para split_15_85, split_25_75, split_30_70, split_40_60. Las diferencias de throughput con intervalos solapados no se consideran estadisticamente concluyentes.

## Regiones de carga del baseline

| Carga eMBB [paq/s] | Entrega eMBB | P99 eMBB [ms] | Region observada |
|---:|---:|---:|---|
| 4000 | 0.9981 | 2.0 | sin congestion |
| 8000 | 0.9979 | 3.8 | sin congestion |
| 10000 | 0.9256 | 59.0 | transicion |
| 12000 | 0.7713 | 181.2 | saturada |

## Comparacion completa

Los intervalos entre corchetes son IC95 de la media. `SLA IC95` exige que el limite superior de P99 sea <= 5.0 ms y el limite inferior de entrega sea >= 0.99.

| Carga | Configuracion | P99 URLLC [ms] | Entrega URLLC | Throughput eMBB [Mbps] | Delta throughput | SLA IC95 | Pareto |
|---:|---|---:|---:|---:|---:|:---:|:---:|
| 4000 | split_15_85 | 1.867 [1.580, 2.154] | 0.99870 [0.99821, 0.99920] | 122.650 [122.650, 122.650] | +0.000 | si | no |
| 4000 | split_20_80 | 1.290 [0.955, 1.625] | 0.99899 [0.99878, 0.99920] | 122.650 [122.650, 122.650] | +0.000 | si | si |
| 4000 | split_25_75 | 1.600 [0.285, 2.915] | 0.99870 [0.99739, 1.00000] | 122.650 [122.650, 122.650] | +0.000 | si | no |
| 4000 | split_30_70 | 1.600 [0.285, 2.915] | 0.99870 [0.99739, 1.00000] | 122.650 [122.650, 122.650] | +0.000 | si | no |
| 4000 | split_40_60 | 1.367 [0.000, 2.944] | 0.99887 [0.99757, 1.00000] | 122.650 [122.650, 122.650] | +0.000 | si | no |
| 4000 | shared_mu1 | 2.000 [2.000, 2.000] | 0.99813 [0.99813, 0.99813] | 122.650 [122.650, 122.650] | +0.000 | si | no |
| 8000 | split_15_85 | 1.967 [1.680, 2.254] | 0.99863 [0.99784, 0.99943] | 245.222 [245.167, 245.277] | -0.027 | si | no |
| 8000 | split_20_80 | 1.330 [0.950, 1.710] | 0.99893 [0.99865, 0.99921] | 245.245 [245.238, 245.253] | -0.004 | si | si |
| 8000 | split_25_75 | 1.667 [0.211, 3.122] | 0.99863 [0.99703, 1.00000] | 234.756 [189.610, 279.902] | -10.493 | si | no |
| 8000 | split_30_70 | 1.667 [0.211, 3.122] | 0.99863 [0.99703, 1.00000] | 229.094 [163.700, 294.489] | -16.155 | si | no |
| 8000 | split_40_60 | 1.367 [0.000, 2.944] | 0.99887 [0.99757, 1.00000] | 215.689 [160.647, 270.730] | -29.561 | si | no |
| 8000 | shared_mu1 | 2.100 [2.100, 2.100] | 0.99792 [0.99792, 0.99792] | 245.249 [245.239, 245.259] | +0.000 | si | si |
| 10000 | split_15_85 | 1.967 [1.680, 2.254] | 0.99863 [0.99784, 0.99943] | 286.788 [247.866, 325.710] | +2.436 | si | no |
| 10000 | split_20_80 | 1.330 [0.950, 1.710] | 0.99893 [0.99865, 0.99921] | 291.491 [275.961, 307.020] | +7.139 | si | si |
| 10000 | split_25_75 | 1.667 [0.211, 3.122] | 0.99863 [0.99703, 1.00000] | 253.781 [162.676, 344.886] | -30.571 | si | no |
| 10000 | split_30_70 | 1.667 [0.211, 3.122] | 0.99863 [0.99703, 1.00000] | 235.895 [151.237, 320.554] | -48.457 | si | no |
| 10000 | split_40_60 | 1.367 [0.000, 2.944] | 0.99887 [0.99757, 1.00000] | 215.689 [160.647, 270.730] | -68.663 | si | no |
| 10000 | shared_mu1 | 2.100 [2.100, 2.100] | 0.99792 [0.99792, 0.99792] | 284.352 [284.332, 284.372] | +0.000 | si | no |
| 12000 | split_15_85 | 1.967 [1.680, 2.254] | 0.99863 [0.99784, 0.99943] | 286.788 [247.866, 325.710] | +2.436 | si | no |
| 12000 | split_20_80 | 1.330 [0.950, 1.710] | 0.99893 [0.99865, 0.99921] | 291.491 [275.961, 307.020] | +7.139 | si | si |
| 12000 | split_25_75 | 1.667 [0.211, 3.122] | 0.99863 [0.99703, 1.00000] | 253.781 [162.676, 344.886] | -30.571 | si | no |
| 12000 | split_30_70 | 1.667 [0.211, 3.122] | 0.99863 [0.99703, 1.00000] | 235.895 [151.237, 320.554] | -48.457 | si | no |
| 12000 | split_40_60 | 1.367 [0.000, 2.944] | 0.99887 [0.99757, 1.00000] | 215.689 [160.647, 270.730] | -68.663 | si | no |
| 12000 | shared_mu1 | 2.100 [2.100, 2.100] | 0.99792 [0.99792, 0.99792] | 284.352 [284.332, 284.372] | +0.000 | si | no |

## Sensibilidad al umbral SLA

Cada configuracion debe cumplir el par de umbrales usando IC95 en las cuatro cargas. `P99 minimo requerido` es el mayor limite superior observado; `entrega maxima soportada` es el menor limite inferior.

| Configuracion | P99 minimo requerido [ms] | Entrega maxima soportada |
|---|---:|---:|
| split_20_80 | 1.710 | 0.99865 |
| shared_mu1 | 2.100 | 0.99792 |
| split_15_85 | 2.254 | 0.99784 |
| split_40_60 | 2.944 | 0.99757 |
| split_25_75 | 3.122 | 0.99703 |
| split_30_70 | 3.122 | 0.99703 |

En la malla de 20 pares de SLA, existen configuraciones factibles en 12. La seleccion es split_20_80 en todos esos casos.
`split_20_80` soporta de forma conservadora P99 >= 1.710 ms y objetivos de entrega <= 0.99865 en las cuatro cargas. Un objetivo de 99.9% no queda respaldado por estos IC95.

## Sensibilidad al numero de UEs

Se mantienen las tasas por flujo y se varia el total de UEs entre 4, 6 y 8, repartidos por igual entre URLLC y eMBB. Cada delta usa las mismas tres semillas para 20/80 y el baseline de igual tamano.

| UEs | Carga por flujo | Delta P99 URLLC [ms] (IC95) | Delta throughput eMBB [Mbps] (IC95) |
|---:|---:|---:|---:|
| 4 | 4000 | -0.600 [-1.891, +0.691] | +0.000 [+0.000, +0.000] |
| 4 | 8000 | -0.667 [-2.101, +0.768] | +0.000 [+0.000, +0.000] |
| 4 | 10000 | -0.667 [-2.101, +0.768] | +0.000 [+0.000, +0.000] |
| 4 | 12000 | -0.633 [-2.211, +0.944] | +0.000 [+0.000, +0.000] |
| 6 | 4000 | -0.667 [-2.101, +0.768] | +0.000 [+0.000, +0.000] |
| 6 | 8000 | -0.733 [-2.311, +0.844] | -0.009 [-0.045, +0.028] |
| 6 | 10000 | -0.733 [-2.311, +0.844] | +2.859 [-70.405, +76.122] |
| 6 | 12000 | -0.733 [-2.311, +0.844] | +2.859 [-70.405, +76.122] |
| 8 | 4000 | -0.700 [-1.991, +0.591] | +0.026 [+0.026, +0.026] |
| 8 | 8000 | -0.667 [-2.101, +0.768] | +35.021 [-38.261, +108.303] |
| 8 | 10000 | -0.667 [-2.101, +0.768] | +35.021 [-38.261, +108.303] |
| 8 | 12000 | -0.667 [-2.101, +0.768] | +35.021 [-38.261, +108.303] |

La reduccion de P99 es concluyente en 0/12 combinaciones de numero de UEs y carga. Al mantener la tasa por flujo, aumentar UEs tambien aumenta la carga agregada; esta es una prueba de escalamiento, no de densidad aislada.

## Validacion pareada baseline/20-80

Cada diferencia se calcula entre corridas con el mismo `RngRun`; un IC95 que no contiene cero indica evidencia de cambio. Los deltas son `20/80 - baseline`, por lo que un delta P99 negativo es favorable.

| Carga | Pares | Delta P99 URLLC [ms] (IC95) | Delta throughput eMBB [Mbps] (IC95) |
|---:|---:|---:|---:|
| 4000 | 10 | -0.710 [-1.045, -0.375] | +0.000 [+0.000, +0.000] |
| 8000 | 10 | -0.770 [-1.150, -0.390] | -0.004 [-0.016, +0.008] |
| 10000 | 10 | -0.770 [-1.150, -0.390] | +7.139 [-8.385, +22.662] |
| 12000 | 10 | -0.770 [-1.150, -0.390] | +7.139 [-8.385, +22.662] |

La reduccion de P99 es concluyente en las cuatro cargas.
El aumento de entrega URLLC tambien es concluyente en las cuatro cargas.
El cambio de throughput no es concluyente en ninguna carga; sus IC95 contienen cero salvo el caso trivial de igualdad exacta a 4000.

## Ablacion de numerologia en 20/80

Se mantiene la particion 20/80 y se calcula `mu2 - mu1` con semillas emparejadas. Un delta P99 negativo indica que mu=2 reduce el retardo.

| Carga | Pares | Delta P99 mu2-mu1 [ms] (IC95) | Delta throughput eMBB [Mbps] (IC95) |
|---:|---:|---:|---:|
| 4000 | 10 | -0.620 [-0.912, -0.328] | +0.000 [+0.000, +0.000] |
| 8000 | 10 | -0.630 [-0.941, -0.319] | +3.529 [-1.788, +8.846] |
| 10000 | 10 | -0.630 [-0.941, -0.319] | +12.772 [-0.155, +25.699] |
| 12000 | 10 | -0.630 [-0.941, -0.319] | +12.772 [-0.155, +25.699] |

El efecto de numerologia sobre P99 es concluyente en: 4000, 8000, 10000, 12000.

## Sensibilidad al perfil QoS 5QI

Esta prueba cambia solamente el perfil del flujo corto: 5QI 80 Non-GBR frente a 5QI 85 Delay-Critical GBR. Se conservan las mismas semillas, trafico, topologia, potencia y asignacion de BWP.

| Arquitectura | Carga | P99 5QI80 [ms] | P99 5QI85 [ms] | Delta P99 [ms] | Throughput eMBB 5QI80 | Throughput eMBB 5QI85 | Delta [Mbps] |
|---|---:|---:|---:|---:|---:|---:|---:|
| shared_mu1 | 4000 | 2.000 | 2.000 | +0.000 | 122.650 | 122.650 | +0.000 |
| shared_mu1 | 10000 | 2.100 | 2.100 | +0.000 | 284.365 | 284.365 | +0.000 |
| shared_mu1 | 12000 | 2.100 | 2.100 | +0.000 | 284.365 | 284.365 | +0.000 |
| split_20_80 | 4000 | 1.333 | 1.333 | +0.000 | 122.650 | 122.650 | +0.000 |
| split_20_80 | 10000 | 1.367 | 1.367 | +0.000 | 287.223 | 287.223 | +0.000 |
| split_20_80 | 12000 | 1.367 | 1.367 | +0.000 | 287.223 | 287.223 | +0.000 |

El mayor cambio absoluto observado es 0.000 ms en P99 y 0.000 Mbps en throughput eMBB. Esta sensibilidad permite separar el efecto del identificador QoS del efecto estructural de aislar servicios en BWPs.

No se observo ningun cambio en P99, entrega o throughput. Con el scheduler TDMA Round-Robin por defecto y un flujo por UE, cambiar unicamente el 5QI no modifica la asignacion de recursos; la ganancia 20/80 se atribuye al aislamiento por BWP y a la numerologia.

## Lectura de la recomendacion

- `split_20_80` reduce el P99 URLLC medio entre 35.5% y 36.7% frente al baseline compartido.
- Cumple el SLA URLLC de forma conservadora en 4/4 cargas.
- A carga saturada, las diferencias de throughput entre semillas son grandes; debe priorizarse la frontera de Pareto y no una diferencia pequena de medias.

## Limitaciones que deben declararse

- Los candidatos descartados y la sensibilidad QoS conservan tres semillas; la validacion de baseline/20-80 usa diez.
- Los percentiles provienen de histogramas de FlowMonitor con bins de 0.1 ms.
- La busqueda principal usa 5QI 80 (low-latency eMBB) como proxy y la sensibilidad usa 5QI 85; ninguno certifica URLLC extremo a extremo por si solo.
- El SLA de 5 ms/99% es una restriccion experimental del proyecto, no una afirmacion universal para todos los casos de uso URLLC.
