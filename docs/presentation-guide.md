# Guia de presentacion

Esta guia convierte los resultados del proyecto en una exposicion defendible de
8 a 10 minutos. La idea central es simple: usar BWPs y numerologias distintas
como mecanismo de aislamiento radio para que un flujo corto tipo URLLC conserve
baja latencia mientras eMBB aumenta su carga.

## Mensaje de apertura

> El proyecto evalua si separar URLLC y eMBB en BWPs distintos dentro de una
> celda 5G NR reduce la latencia del servicio critico sin sacrificar de forma
> innecesaria la capacidad eMBB. La configuracion recomendada es 20/80: 20 MHz
> para el flujo corto con numerologia mu=2 y 80 MHz para eMBB con mu=1.

Evitar decir que esto certifica URLLC extremo a extremo. La forma precisa es:
se simula un flujo corto usado como proxy URLLC, medido con un SLA experimental
de P99 <= 5 ms y entrega >= 99%.

## Diagrama del escenario radio

```mermaid
flowchart TB
    subgraph Base["Baseline: BWP compartido"]
        U1["Flujo corto<br/>100 B, 6000 paq/s"] --> S["100 MHz<br/>mu=1<br/>TDMA Round-Robin"]
        E1["eMBB<br/>1252 B, carga variable"] --> S
        S --> G1["gNB 5G NR<br/>canal UMi 3GPP"]
    end

    subgraph Prop["Propuesta: BWPs separados"]
        U2["Flujo corto"] --> B1["BWP URLLC<br/>20 MHz<br/>mu=2"]
        E2["eMBB"] --> B2["BWP eMBB<br/>80 MHz<br/>mu=1"]
        B1 --> G2["gNB 5G NR<br/>mismo canal y potencia total"]
        B2 --> G2
    end
```

Lectura para explicar el diagrama: el baseline deja ambos servicios compitiendo
en el mismo BWP. La propuesta separa el recurso radio: el flujo corto recibe una
numerologia mayor y un BWP propio; eMBB conserva la mayor parte del espectro.
El ancho total, potencia, canal y topologia se mantienen constantes.

## Diagrama del pipeline reproducible

```mermaid
flowchart LR
    C["configs/campaign.json"] --> R["run_campaign.py"]
    R --> N["ns-3.48 + 5G-LENA 5.0<br/>scratch/urllc-embb-bwp"]
    N --> F["FlowMonitor<br/>flows.txt + XML"]
    F --> P["parser.py<br/>runs.csv"]
    P --> S["summary.csv<br/>medias e IC95"]
    S --> A["analysis.py<br/>comparaciones y sensibilidades"]
    S --> G["plot_results.py<br/>figuras"]
    A --> O["optimize.py<br/>recomendacion"]
    A --> D["docs/results-analysis.md"]
```

La contribucion practica no es solo correr un ejemplo: se automatizo una
campana reproducible, se agregaron IC95, comparaciones pareadas, sensibilidad a
SLA, sensibilidad a 5QI y sensibilidad al numero de UEs.

## Numeros que deben aparecer

| Punto | Resultado para mencionar |
|---|---|
| Campana completa | 234 simulaciones, 468 observaciones de servicio, 100 grupos agregados |
| Recomendacion | `split_20_80`, mu=2 para flujo corto y mu=1 para eMBB |
| Reduccion de P99 | 35.5% a 36.7% frente al baseline compartido |
| Validacion pareada | Delta P99 de -0.710 ms a carga baja y -0.770 ms en las demas cargas |
| IC95 P99 pareado | Los intervalos excluyen cero en las cuatro cargas |
| Throughput eMBB | No se afirma ganancia concluyente; los IC95 contienen cero |
| Ablacion de numerologia | mu=2 reduce P99 en 0.620 a 0.630 ms frente a mu=1 |
| Sensibilidad 5QI | 5QI 80 y 85 dieron diferencias nulas con TDMA Round-Robin |
| Sensibilidad SLA | `split_20_80` es elegido en los 12 pares de SLA factibles |
| Sensibilidad UEs | La tendencia favorece 20/80, pero con tres semillas los IC95 son amplios |

## Guion sugerido de diapositivas

| Slide | Titulo | Mensaje principal | Figura sugerida |
|---:|---|---|---|
| 1 | Titulo y problema | URLLC y eMBB tienen objetivos contrapuestos: baja latencia vs alto throughput. | Ninguna o diagrama simple |
| 2 | Paradigma 5G usado | 5G NR permite BWPs y numerologias distintas para aislar servicios. | Diagrama del escenario radio |
| 3 | Pregunta de investigacion | Que particion reduce P99 URLLC sin degradar innecesariamente eMBB. | Tabla breve de variables |
| 4 | Escenario de simulacion | ns-3.48, 5G-LENA 5.0, canal UMi 3GPP, un gNB y UEs estaticos. | Pipeline reproducible |
| 5 | Diseno experimental | Baseline compartido vs particiones 15/85 a 40/60, cuatro cargas y varias semillas. | `pareto_tradeoff.png` |
| 6 | Criterio de seleccion | Primero cumplir SLA conservador con IC95; despues mirar Pareto y throughput. | `sla_sensitivity.png` |
| 7 | Resultado principal | 20/80 queda en Pareto en 4/4 cargas y reduce P99 de forma concluyente. | `paired_validation.png` |
| 8 | Trade-off eMBB | La ganancia de throughput no es concluyente; la contribucion fuerte es latencia. | `baseline_comparison.png` |
| 9 | Por que funciona | La ablacion muestra que mu=2 aporta alrededor de 0.63 ms de reduccion de P99. | `numerology_ablation.png` |
| 10 | Controles de robustez | 5QI 85 no cambia resultados con RR; UEs y SLA respaldan la recomendacion con matices. | `qos_sensitivity.png` y `ue_sensitivity.png` |
| 11 | Limitaciones | No es URLLC certificado, usa trafico sintetico y scheduler Round-Robin. | Ninguna |
| 12 | Cierre | 20/80 es una configuracion simple, reproducible y estadisticamente defendible para aislar servicios. | Resumen de numeros |

## Guion oral corto

1. "El problema es la coexistencia: eMBB intenta consumir capacidad y el flujo
   critico necesita baja latencia. Si ambos comparten el mismo recurso, el
   retardo del flujo corto puede quedar condicionado por la carga de banda
   ancha."
2. "El paradigma 5G que exploto es BWP con numerologias diferenciadas. No estoy
   proponiendo cambiar el simulador; estoy evaluando una politica de particion
   radio reproducible."
3. "Compare un BWP unico de 100 MHz contra particiones separadas, manteniendo
   constante el ancho total, la potencia, el canal y la topologia."
4. "La seleccion no se hizo mirando una corrida aislada. Use varias semillas,
   intervalos de confianza con t de Student y validacion pareada por `RngRun`."
5. "La configuracion final es 20/80. En la validacion pareada, el P99 del flujo
   corto baja alrededor de 0.71 a 0.77 ms frente al baseline, y el IC95 excluye
   cero en todas las cargas."
6. "No afirmo una mejora concluyente de throughput. En eMBB hay casos con mejor
   media, pero los intervalos contienen cero. La conclusion fuerte es que 20/80
   reduce latencia sin una penalizacion estadisticamente clara en throughput."
7. "La ablacion demuestra que la numerologia mu=2 explica una parte importante
   de esa mejora. Al mantener 20/80 fijo y cambiar solo mu, el P99 baja cerca de
   0.63 ms."
8. "Tambien hice controles: con 5QI 85 Delay-Critical GBR el resultado no cambia
   porque el scheduler usado es TDMA Round-Robin; y al variar UEs la tendencia
   sigue favoreciendo 20/80, aunque con intervalos amplios."
9. "La conclusion es que separar servicios con BWP 20/80 y numerologia mayor
   para el flujo corto es una estrategia sencilla, reproducible y defendible
   para mejorar latencia en este escenario."

## Que no conviene afirmar

- No decir: "esto demuestra URLLC real de 99.999%".
- No decir: "20/80 aumenta throughput eMBB de forma concluyente".
- No decir: "5QI 80 es URLLC estricto".
- No decir: "la sensibilidad de UEs prueba densidad aislada"; al mantener la
  tasa por flujo, tambien cambia la carga agregada.
- No decir: "5 y 10 MHz son peores en rendimiento"; fueron limites de dominio
  no comparables porque el flujo corto no recibio paquetes.

## Cierre recomendado

> La contribucion final es una metodologia reproducible de seleccion de BWPs
> para coexistencia URLLC/eMBB. En el escenario simulado, 20/80 con mu=2 para el
> flujo corto reduce de forma concluyente el P99 frente al baseline compartido,
> conserva el SLA experimental bajo IC95 y evita afirmar mejoras de throughput
> que los datos no respaldan.
