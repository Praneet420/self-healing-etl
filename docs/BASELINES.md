# Baseline systems (Airflow and NiFi)

The thesis compares the self-healing orchestrator against **Apache Airflow** and **Apache NiFi** under a **shared workload** and **standardized fault-injection protocol** (eight scenarios; controlled instance counts). This document states how those baselines are positioned relative to this repository so results are interpretable.

## What this repository contains

- **Integration-oriented code** for Airflow-style extension points: `integration/platform_adapters.py` (operators, hooks, plugin sketch).
- **Evaluation and benchmarking UI**: `dashboard/pages/benchmarking.py`, `evaluation/research_evaluation_framework.py`, `thesis/evaluation_framework.py`.
- **Chaos and fault-injection tests**: `tests/chaos_tests/`, `data/simulated_faults/`.

The baseline tools themselves (Airflow scheduler/webserver, NiFi canvas/flow) are **external products**. The thesis runs used **version-pinned** installations on the **same hardware** as the proposed system, with **parity controls** for CPU, memory caps, and workload scripts (see thesis appendices on baseline parity and protocols).

## How to read the comparison

- **Throughput and ARS**: Reported as headline improvements versus each baseline under the same injected faults; significance stated in the thesis abstract and results chapter.
- **MTTR**: Compared per baseline; the abstract notes a clear reduction versus Airflow and **no statistically significant** MTTR difference versus NiFi.
- **Your orchestrator vs “the tool”**: Airflow and NiFi runs reflect **their native** scheduling/flow execution; the proposed system uses the **MAPE-K-style** control loop implemented in `core/` and `pipeline/`. Differences are architectural, not merely parameter tuning.

## Reproducing baseline runs

Reproduction requires installing Airflow and NiFi to the **versions** documented in the thesis, deploying the **same pipeline specification** and **fault schedule**, and collecting metrics at the **instrumentation points** defined in the methodology chapter. This repo does not bundle full Airflow/NiFi clusters; use the thesis **appendix on baseline parity** and **fault injection implementation** as the authoritative procedure.
