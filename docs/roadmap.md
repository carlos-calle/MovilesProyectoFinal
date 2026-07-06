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

- [ ] Verificar que las cargas produzcan una region sin congestion, una de
  transicion y una saturada.
- [ ] Revisar modelos de trafico y SLA contra literatura/3GPP.
- [ ] Aumentar el numero de corridas y calcular intervalos de confianza.
- [ ] Confirmar que la comparacion mantiene constantes potencia, ancho de banda
  total, topologia y canal.

## Fase 3 — Contribucion final

- [ ] Incorporar busqueda automatica de particion y numerologia.
- [ ] Comparar la configuracion recomendada contra el baseline compartido.
- [ ] Medir la frontera de Pareto P99 URLLC/throughput eMBB.
- [ ] Realizar analisis de sensibilidad a numero de UEs, carga y umbral SLA.

## Fase 4 — Presentacion

- [ ] Congelar configuracion final y regenerar todos los resultados.
- [ ] Documentar supuestos, limitaciones y versiones.
- [ ] Preparar graficas, diagrama de arquitectura y demostracion reproducible.
- [ ] Ensayar respuestas sobre BWP, numerologia, QoS, FlowMonitor y modelo
  3GPP TR 38.901.
