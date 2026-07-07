# Sensibilidad al perfil QoS

## Pregunta

¿La mejora atribuida a la particion 20/80 depende de haber modelado el flujo
corto con 5QI 80, o se mantiene al usar un perfil 3GPP Delay-Critical GBR?

## Perfiles comparados

| Perfil | Tipo de recurso | Prioridad | PDB | PER | MDBV | Uso de referencia |
|---|---|---:|---:|---:|---:|---|
| 5QI 80 | Non-GBR | 68 | 10 ms | 1e-6 | N/A | Low-latency eMBB |
| 5QI 85 | Delay-Critical GBR | 21 | 5 ms | 1e-5 | 255 bytes | Distribucion electrica de alta tension y otros casos indicados por 3GPP |

Los valores corresponden a la tabla 5.7.4-1 de 3GPP TS 23.501 y al mapa de
caracteristicas incluido en 5G-LENA 5.0.

## Diseno emparejado

- Arquitecturas: BWP compartido y particion 20/80.
- Cargas eMBB: 4000, 10000 y 12000 paquetes/s.
- Tres semillas por punto, iguales para ambos perfiles.
- Mismos paquetes, posiciones, canal, potencia, numerologias y duracion.
- GBR/MBR de 5QI 85: 6.144 Mbps por flujo, incluyendo cabeceras IPv4/UDP.

La diferencia `resultado(5QI 85) - resultado(5QI 80)` estima el efecto del
perfil QoS dentro de cada arquitectura. No se mezcla esta sensibilidad con la
seleccion principal de particion, que sigue comparando solamente los casos
5QI 80 originales.

## Interpretacion

El escenario base usa `NrMacSchedulerTdmaRR`, valor predeterminado de
`NrHelper`, y cada UE transporta un solo tipo de flujo. Por eso cambiar el 5QI
no activa por si solo una politica de priorizacion entre flujos.

Las 18 corridas de sensibilidad produjeron diferencias exactamente nulas en
P99, entrega y throughput entre 5QI 80 y 5QI 85 para ambas arquitecturas y las
tres regiones de carga. En este experimento, la ganancia de 20/80 se atribuye al
aislamiento espectral y a la numerologia diferenciada, no a la etiqueta 5QI.

Esto no significa que 5QI carezca de utilidad en una red real. Una extension
posterior puede comparar TDMA RR con el scheduler QoS-aware de 5G-LENA; esa es
una pregunta distinta y debe mantenerse separada de la optimizacion de BWP.
