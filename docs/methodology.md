# Metodologia experimental

## Variable independiente principal

- Modo compartido o separado.
- Porcentaje de ancho de banda reservado a URLLC.
- Numerologia de cada BWP.
- Carga ofrecida eMBB.
- Semilla/corrida de simulacion.

## Variables controladas

- Frecuencia central total: 3.5 GHz.
- Ancho de banda total: 100 MHz.
- Numerologias iniciales: mu=2 (60 kHz) para URLLC y mu=1 (30 kHz)
  para eMBB, compatibles con el escenario FR1 estudiado.
- Potencia total: 35 dBm.
- Scheduler: `NrMacSchedulerTdmaRR`, valor predeterminado de 5G-LENA.
- Un gNB y seis UEs estaticos en escenario UMi.
- Paquetes URLLC de 100 bytes.
- Paquetes eMBB de 1252 bytes.

## Metricas

- Throughput recibido por servicio.
- Retardo medio y percentiles aproximados P95/P99/P99.9 por servicio.
- Jitter medio.
- Tasa de entrega de paquetes.
- Perdidas.
- Costo eMBB de proteger URLLC.

Los percentiles y el porcentaje de paquetes antes de 5 ms se obtienen de
histogramas de FlowMonitor con bins de 0.1 ms. Una ampliacion futura puede
incorporar trazas packet-a-packet si se requiere mayor resolucion.

## Comparaciones

1. BWP unico, misma numerologia.
2. Dos BWPs con busqueda por malla: 15/85, 20/80, 25/75, 30/70 y
   40/60.
3. Cuatro niveles de carga eMBB: sin congestion, transicion y saturacion.
4. Tres corridas por punto para el cribado inicial de 20/80, 30/70 y 40/60.
5. Diez corridas por punto para validar el baseline y 20/80, los dos candidatos
   relevantes de la frontera de Pareto.
6. Ablacion 20/80 con mu=1 y mu=2 usando diez semillas emparejadas.
7. Sensibilidad al numero de UEs: 4, 6 y 8 terminales, repartidos por igual
   entre servicios, con tres semillas emparejadas para baseline y 20/80.

Se probaron 5 y 10 MHz como limites inferiores exploratorios para el BWP mu=2.
Ambos produjeron cero recepciones URLLC incluso al reducir la tasa de trafico;
se excluyen del dominio comparable del simulador. 15 MHz es el menor ancho que
opera correctamente con los parametros del escenario.

## Criterio de seleccion

Entre configuraciones que cumplen el limite de P99 y entrega URLLC usando los
limites conservadores del IC95, se compara la media de throughput eMBB. La
recomendacion global considera ademas la frontera de Pareto: minimizar P99
URLLC y maximizar throughput eMBB. La memoria final no debe ocultar
configuraciones inviables ni diferencias con intervalos ampliamente solapados.

## Tratamiento estadistico

- Media, desviacion muestral e intervalo de confianza del 95% por punto.
- IC95 calculado con t de Student porque el numero de semillas es pequeno.
- Para el SLA se usa el limite superior del IC95 de P99 y el limite inferior
  del IC95 de entrega.
- Tres semillas se usan para cribado y sensibilidad QoS. La comparacion final
  baseline/20-80 usa diez para reducir la incertidumbre en saturacion.
- La sensibilidad de UEs usa las corridas 1-3 en los tres tamanos. Se mantiene
  la tasa por flujo, por lo que aumentar UEs tambien aumenta la carga agregada.

## Sensibilidad del SLA

La seleccion se repite con una malla de P99 maximo de 1.5, 1.75, 2, 3 y 5 ms,
y entrega minima de 99%, 99.5%, 99.8% y 99.9%. Una configuracion solo se
considera factible si el limite superior del IC95 de P99 y el limite inferior
del IC95 de entrega cumplen el par de umbrales en las cuatro cargas. Esto evita
que la recomendacion dependa de un unico SLA elegido a posteriori.

## Perfil QoS y alcance del termino URLLC

La calibracion usa paquetes CBR de 100 bytes, 6000 paquetes/s y el bearer 5QI
80 del ejemplo base de 5G-LENA. La tabla 5.7.4-1 de 3GPP TS 23.501 clasifica
5QI 80 como Non-GBR low-latency eMBB, no como Delay-Critical GBR. Por eso se
trata como un proxy URLLC controlado por un SLA experimental de P99 <= 5 ms y
entrega >= 99%, no como prueba de conformidad URLLC extremo a extremo.

La sensibilidad QoS compara 5QI 80 con 5QI 85, un perfil Delay-Critical GBR
compatible con paquetes cortos. Para 5QI 85 se configuran GBR y MBR de downlink
con la tasa IP ofrecida completa: 6000 paquetes/s por (100 bytes de payload +
28 bytes IPv4/UDP) por 8 bits = 6.144 Mbps por flujo.

La comparacion se focaliza en el baseline compartido y la particion recomendada
20/80, usando semillas emparejadas en las regiones sin congestion, transicion y
saturacion. Todo lo demas permanece constante. Asi se reporta el impacto del
perfil QoS por separado del efecto de los BWPs.

Como TDMA Round-Robin no usa la prioridad 5QI para ordenar UEs y existe un flujo
por UE, esta sensibilidad no representa un estudio de scheduling QoS-aware. Su
objetivo es comprobar que la recomendacion de BWP no depende de la etiqueta QoS.
