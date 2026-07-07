# Preguntas y respuestas para la defensa

## 1. Cual es el paradigma 5G del proyecto?

El proyecto usa Bandwidth Parts y numerologias diferenciadas de 5G NR. La idea
es aislar trafico con requisitos distintos: un flujo corto sensible a latencia
en un BWP pequeno con mu=2, y eMBB en un BWP mayor con mu=1.

## 2. Cual es la contribucion concreta?

Una metodologia reproducible para seleccionar la particion BWP bajo objetivos
contrapuestos. Se implemento el escenario, la campana, el parser, los IC95, la
seleccion Pareto y varias sensibilidades: numerologia, 5QI, SLA y numero de UEs.

## 3. Por que no basta con decir que 20/80 tiene mejor media?

Porque con pocas semillas una media puede ser enganosa. Por eso se usa IC95 y
comparacion pareada por `RngRun`. La reduccion de P99 si es concluyente; la
ganancia de throughput no se afirma porque sus IC95 contienen cero.

## 4. Por que se recomienda 20/80?

Porque queda en la frontera de Pareto en las cuatro cargas, cumple el SLA
experimental con IC95 conservadores y reduce el P99 del flujo corto entre 35.5%
y 36.7% frente al baseline compartido. Ademas, la validacion pareada da deltas
de P99 negativos cuyos IC95 excluyen cero.

## 5. Que significa que sea Pareto-eficiente?

Que, entre las configuraciones probadas en esa carga, no hay otra que tenga a la
vez menor P99 URLLC y mayor throughput eMBB. Si una configuracion mejora una
metrica pero empeora otra, queda como trade-off; si otra la supera en ambas,
queda dominada.

## 6. Por que en 8000 paquetes/s aparece `shared_mu1` como mejor media factible?

Porque el selector por carga prioriza throughput entre configuraciones que
cumplen el SLA. En 8000 paquetes/s el baseline tiene una media de throughput
apenas mayor, pero la diferencia es de solo 0.004 Mbps y no es relevante frente
a la reduccion de P99 de 2.1 ms a 1.330 ms. La recomendacion global sigue siendo
20/80 por Pareto y validacion pareada.

## 7. Esto demuestra URLLC real?

No en sentido estricto. El proyecto usa un flujo corto como proxy URLLC y un SLA
experimental de P99 <= 5 ms y entrega >= 99%. No se certifica 99.999% ni una
cadena extremo a extremo completa.

## 8. Por que se uso 5QI 80 si 3GPP lo clasifica como low-latency eMBB?

Porque el ejemplo base de 5G-LENA usa ese perfil para trafico de baja latencia.
Para no ocultar esa limitacion, se agrego una sensibilidad con 5QI 85
Delay-Critical GBR. Bajo el scheduler TDMA Round-Robin y un flujo por UE, cambiar
5QI 80 a 85 no modifico P99, entrega ni throughput.

## 9. Entonces el 5QI no importa?

No se puede concluir eso en general. En este escenario especifico, con
`NrMacSchedulerTdmaRR`, el scheduler no ordena recursos por prioridad 5QI. Con
un scheduler QoS-aware, multiples flujos por UE o colas mas complejas, el 5QI
podria tener efecto.

## 10. Por que mu=2 ayuda a latencia?

En NR, una numerologia mayor implica mayor separacion de subportadora y slots
mas cortos. Eso puede reducir el tiempo de espera de planificacion. La ablacion
mantiene 20/80 fijo y cambia solo mu=1 a mu=2 para el flujo corto; el P99 baja
aproximadamente 0.620 a 0.630 ms.

## 11. Por que no reservar mas espectro para URLLC, por ejemplo 40/60?

Reservar mas espectro no necesariamente mejora el P99 en este escenario y puede
reducir capacidad eMBB. 20/80 ofrece el mejor balance: baja latencia y conserva
la mayor parte del espectro para eMBB.

## 12. Por que 5/95 y 10/90 no estan en la comparacion final?

Se probaron como limites exploratorios, pero el flujo corto obtuvo cero
recepciones incluso reduciendo su tasa en 10 MHz. Eso se interpreta como limite
operativo del dominio simulado, no como punto comparable de rendimiento.

## 13. Que variables se mantuvieron constantes?

Ancho total de 100 MHz, frecuencia central alrededor de 3.5 GHz, potencia total
de 35 dBm, canal 3GPP UMi, topologia, semilla emparejada y modelo de trafico del
flujo corto. Entre configuraciones cambia la particion BWP, la numerologia y la
carga eMBB declarada.

## 14. Por que se usa t de Student?

Porque el numero de semillas es pequeno. La t de Student es mas apropiada que
asumir normalidad con varianza conocida. Ademas, la comparacion principal usa
diez semillas para baseline y 20/80.

## 15. Por que FlowMonitor y no trazas paquete a paquete?

FlowMonitor permite obtener throughput, entrega, retardo y histogramas de forma
estable. La limitacion es que los percentiles se aproximan con bins de 0.1 ms.
Una mejora futura seria agregar trazas paquete a paquete para percentiles con
mayor resolucion.

## 16. La sensibilidad de UEs demuestra que funciona con mas densidad?

Demuestra una sensibilidad de escalamiento, no densidad aislada. Al subir de 4 a
8 UEs se mantiene la tasa por flujo, asi que tambien sube la carga agregada. La
tendencia favorece 20/80, pero con tres semillas los IC95 son amplios.

## 17. Que significa la sensibilidad SLA?

La seleccion se repite con varios pares de umbrales de P99 y entrega. En los 12
pares factibles, `split_20_80` sigue siendo la recomendacion. No hay soporte
conservador para un objetivo de 99.9% de entrega con estos IC95.

## 18. Por que no se uso GPU?

ns-3 y 5G-LENA son simuladores de eventos discretos que corren en CPU. TensorFlow
o Sionna pueden beneficiarse de GPU para aprendizaje o simulacion fisica
diferente, pero este proyecto no depende de eso.

## 19. Cual seria la mejora futura mas fuerte?

Comparar `NrMacSchedulerTdmaRR` contra un scheduler QoS-aware de 5G-LENA,
incorporar movilidad vehicular o trafico M2M, y probar reconfiguracion dinamica
de BWP en lugar de seleccion offline.

## 20. Como resumirias el resultado en una frase?

En este escenario 5G NR, separar servicios con 20 MHz/mu=2 para el flujo corto y
80 MHz/mu=1 para eMBB reduce de forma concluyente la latencia P99 frente al BWP
compartido, sin evidencia de una penalizacion concluyente de throughput eMBB.
