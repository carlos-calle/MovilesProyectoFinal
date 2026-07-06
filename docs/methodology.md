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
2. Dos BWPs 20/80, 30/70 y 40/60.
3. Tres niveles de carga eMBB.
4. Tres corridas por punto como minimo durante desarrollo; aumentar para la
   campana final.

## Criterio de seleccion

Entre configuraciones que cumplen el limite de P99 y entrega URLLC,
se selecciona la de mayor throughput eMBB. La memoria final debe incluir un
analisis de sensibilidad del umbral y no ocultar configuraciones inviables.
