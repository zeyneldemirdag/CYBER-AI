# Decision Router Dashboard Guide

## Purpose

The dashboard presents Sprint-28 decision-router outputs as a static, read-only analyst-support view.

## What the Router Shows

- model agreement
- routed risk
- confidence
- uncertainty
- analyst review requirement

## How Analysts Should Use It

- start from high-confidence cards
- inspect uncertain cases
- compare model disagreement
- validate entity and raw log context
- never treat router output as confirmed compromise

## How Not to Use It

- not automated blocking
- not attribution
- not APT confirmation
- not final incident verdict
- not SIEM/SOAR replacement

## Main Metrics

F1 summarizes binary classification balance on available benchmark predictions. High-confidence precision measures precision within high-confidence routed cases. Abstention rate shows how often the router chooses uncertainty instead of a confident model signal. Calibration describes probability reliability when validation predictions are available.

## Limitations

The current dashboard uses synthetic controlled benchmarks and available report exports. It does not provide production calibration, confirmed compromise, APT detection, actor attribution, or automated response.
