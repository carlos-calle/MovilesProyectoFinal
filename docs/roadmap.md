# Hoja de ruta

## Fase 1 — Base reproducible

- [x] Seleccionar ns-3.48 y 5G-LENA 5.0.
- [x] Fijar commits de ambas dependencias.
- [x] Crear escenario URLLC/eMBB con dos BWPs.
- [x] Crear configuracion de campana y varias semillas.
- [x] Extraer throughput, entrega, jitter y distribucion de retardo.
- [x] Implementar seleccion bajo restricciones URLLC.
- [x] Completar smoke test end-to-end en el equipo.

## Fase 2 — Calibracion experimental

- [x] Verificar que las cargas produzcan una region sin congestion, una de
  transicion y una saturada.
- [x] Revisar modelos de trafico y SLA contra literatura/3GPP; se documento que
  5QI 80 es un proxy y no un perfil URLLC estricto.
- [x] Ejecutar tres corridas de calibracion y calcular IC95 con t de Student.
- [x] Ampliar baseline y 20/80 a diez corridas por punto para la validacion
  final.
- [x] Confirmar que la comparacion mantiene constantes potencia, ancho de banda
  total, topologia y canal.

## Fase 3 — Contribucion final

- [x] Incorporar busqueda por malla de particion, seleccion automatica y
  ablacion pareada de numerologia.
- [x] Comparar la configuracion recomendada contra el baseline compartido.
- [x] Medir la frontera de Pareto P99 URLLC/throughput eMBB.
- [x] Realizar analisis de sensibilidad a numero de UEs y umbral SLA; la carga
  ya se evalua en cuatro regiones.
- [x] Repetir la comparacion con 5QI 85 Delay-Critical GBR y semillas
  emparejadas.
- [ ] Comparar TDMA Round-Robin con el scheduler QoS-aware de 5G-LENA.

## Fase 4 — Presentacion

- [x] Congelar configuracion final y regenerar todos los resultados.
- [x] Documentar supuestos, limitaciones y versiones.
- [x] Preparar diagrama de arquitectura, guion de presentacion y demostracion
  reproducible.
- [x] Ensayar respuestas sobre BWP, numerologia, QoS, FlowMonitor y modelo
  3GPP TR 38.901.
