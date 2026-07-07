# Demo reproducible

Esta demo esta pensada para una defensa oral. La campana completa ya debe estar
ejecutada antes de presentar; durante la exposicion conviene regenerar analisis,
figuras y recomendacion, no volver a correr las 234 simulaciones desde cero.

## Demo corta en vivo

Desde la raiz del proyecto:

```bash
source .venv/bin/activate
python -m pytest -q
python -m bwp_optimizer.analysis
python -m bwp_optimizer.plot_results
python -m bwp_optimizer.optimize
```

Que debe verse:

- Las pruebas unitarias deben terminar con `12 passed`.
- `analysis` debe regenerar `results/processed/comparison.csv` y
  `docs/results-analysis.md`.
- `plot_results` debe listar ocho figuras:
  `latency_throughput.png`, `pareto_tradeoff.png`,
  `baseline_comparison.png`, `paired_validation.png`, `qos_sensitivity.png`,
  `numerology_ablation.png`, `sla_sensitivity.png` y `ue_sensitivity.png`.
- `optimize` debe cerrar con:
  `Recomendacion Pareto: split_20_80`.

## Demo si piden reproducir la campana

Si el profesor pide mostrar que la campana es retomable:

```bash
source .venv/bin/activate
python -m bwp_optimizer.run_campaign --resume --jobs 2
python -m bwp_optimizer.analysis
python -m bwp_optimizer.plot_results
python -m bwp_optimizer.optimize
```

`--resume` reutiliza las salidas completas existentes. Si todos los resultados
ya estan generados, el comando solo re-parsea los archivos y reconstruye los CSV
procesados. Para una ejecucion desde cero, eliminar `results/raw/` y ejecutar la
misma orden; eso toma bastante mas tiempo y no conviene hacerlo durante la
presentacion.

## Demo rapida de integridad

Estos comandos sirven para responder rapidamente si los resultados estan
completos:

```bash
find results/raw -type f -name flows.txt | wc -l
wc -l results/processed/runs.csv results/processed/summary.csv
rg -n -i "assert|abort|fatal|segmentation|error" results/raw -g "*.log" -g "stderr*"
```

Valores esperados:

- `234` archivos `flows.txt`.
- `469` lineas en `runs.csv`: 468 observaciones + cabecera.
- `101` lineas en `summary.csv`: 100 grupos + cabecera.
- El ultimo `rg` no debe imprimir coincidencias. Si retorna codigo 1, significa
  que no encontro patrones; en este caso eso es correcto.

## Figuras que conviene abrir

| Figura | Uso en la defensa |
|---|---|
| `results/figures/paired_validation.png` | Evidencia principal: delta P99 20/80 menos baseline con IC95 |
| `results/figures/pareto_tradeoff.png` | Muestra por que 20/80 queda en frontera de Pareto |
| `results/figures/numerology_ablation.png` | Aisla el efecto de usar mu=2 para el flujo corto |
| `results/figures/sla_sensitivity.png` | Demuestra que la recomendacion no depende de un unico SLA elegido a mano |
| `results/figures/qos_sensitivity.png` | Explica por que 5QI no cambia bajo TDMA Round-Robin |
| `results/figures/ue_sensitivity.png` | Muestra tendencia al escalar UEs, con la cautela de IC95 amplios |

## Secuencia recomendada para mostrar archivos

1. Abrir `configs/campaign.json` para ensenar la matriz experimental.
2. Abrir `docs/results-analysis.md` para mostrar el resumen ejecutivo.
3. Abrir `results/figures/paired_validation.png` para defender la conclusion
   estadistica.
4. Ejecutar `python -m bwp_optimizer.optimize` para mostrar la recomendacion
   reproducible.

## Si algo falla durante la demo

- Si falta `.venv`, crearla con `python3 -m venv .venv` y reinstalar:

  ```bash
  source .venv/bin/activate
  pip install -r requirements.txt
  pip install -e .
  ```

- Si falta `external/nr/ns3`, ejecutar:

  ```bash
  ./scripts/bootstrap_5g_lena.sh
  ```

- Si la campana se corto, reanudar:

  ```bash
  python -m bwp_optimizer.run_campaign --resume --jobs 2
  ```

La defensa no depende de internet ni de GPU. ns-3/5G-LENA corre en CPU.
