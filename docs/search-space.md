# Busqueda de particion y numerologia

## Objetivo

Encontrar la menor reserva espectral que reduzca P99 URLLC sin sacrificar de
forma innecesaria el throughput eMBB. La seleccion exige primero cumplir el SLA
URLLC con IC95 y luego aplica dominancia de Pareto.

## Malla evaluada

| Configuracion | BWP flujo corto | BWP eMBB | Numerologia |
|---|---:|---:|---|
| Baseline | 100% compartido | 100% compartido | mu=1 |
| 15/85 | 15 MHz | 85 MHz | mu=2 / mu=1 |
| 20/80 | 20 MHz | 80 MHz | mu=2 / mu=1 |
| 25/75 | 25 MHz | 75 MHz | mu=2 / mu=1 |
| 30/70 | 30 MHz | 70 MHz | mu=2 / mu=1 |
| 40/60 | 40 MHz | 60 MHz | mu=2 / mu=1 |

5/95 y 10/90 se usaron como pruebas de frontera, pero no como candidatos: con
mu=2 el flujo corto obtuvo cero recepciones. En 10 MHz el resultado se mantuvo
incluso reduciendo URLLC de 6000 a 500 paquetes/s, mientras eMBB siguio
funcionando. Esto identifica una limitacion de dominio, no un punto de
congestion comparable.

## Estrategia estadistica

- Cribado: tres semillas para todas las particiones.
- Validacion: diez semillas para baseline y 20/80.
- Ablacion: diez pares 20/80 mu=1 frente a mu=2.
- Percentiles: histogramas de 0.1 ms.
- Intervalos: t de Student al 95%.

Los resultados y la frontera de Pareto se generan automaticamente mediante
`python -m bwp_optimizer.analysis` y `python -m bwp_optimizer.plot_results`.

## Resultado

20/80 es la unica particion que queda en la frontera de Pareto en las cuatro
cargas. Domina a 15/85 y 25/75 en todos los puntos; bajo carga tambien conserva
mas throughput medio que 30/70 y 40/60. El baseline permanece como referencia,
pero tiene un P99 URLLC entre 35.5% y 36.7% mayor que 20/80.

La comparacion pareada 20/80 mu=2 menos 20/80 mu=1 confirma que la numerologia
reduce el P99: -0.620 ms [IC95 -0.912, -0.328] a 4000 paquetes/s y -0.630 ms
[IC95 -0.941, -0.319] en las demas cargas. Los intervalos excluyen cero. En
cambio, los intervalos de throughput incluyen cero, de modo que no se atribuye
una ganancia de capacidad a la numerologia.

El espacio de busqueda final queda, por tanto, acotado a particiones operativas
de 15 a 40 MHz para URLLC y selecciona 20/80 con mu=2/mu=1.
