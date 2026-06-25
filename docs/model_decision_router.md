# Model Decision Router and Confidence Calibration

## Purpose

Earlier sprints show that no single model is globally dominant. Static embedding is strong overall but can carry identity-memorization risk. Temporal memory can help in shared-entity and hard-negative contexts, but it struggles under unseen-entity cold-start conditions. Sprint-28 adds a decision layer that reports model agreement, disagreement, confidence, and analyst-review requirements instead of forcing one model to win.

## Inputs

The router consumes standardized MLP, static embedding, and temporal memory prediction reports from earlier benchmark sprints where available.

## Calibration

Calibration is validation-only. If validation predictions are unavailable, calibration is safely skipped and raw probabilities are used with a documented limitation. Test predictions are never used to fit calibration.

## Model Agreement

The router computes pairwise agreement, all-model agreement, probability spread, and disagreement reasons such as static-high/temporal-low, graph-high/MLP-low, cold-start disagreement, and uncertain near-threshold behavior.

## Routing Rules

Operational routing uses observable context: cold-start status, entity seen/unseen flags, telemetry source, probability spread, temporal sequence availability, and identity-risk flags. Diagnostic mode may also label retrospective protocol contexts, but scenario IDs and stage hints are not used as operational model inputs.

## Confidence Levels

Confidence can be high, medium, low, or uncertain. High confidence requires model agreement, probability distance from threshold, low disagreement, and no major cold-start or artifact warning.

## SOC Decision Cards

SOC decision cards summarize routed probability, selected signal, agreement/disagreement, uncertainty reasons, analyst checks, cold-start status, and prohibited claims.

## Interpretation

The router may improve over the best single model, match it with better uncertainty handling, underperform it, or be inconclusive due to missing predictions or limited scale.

## Limitations

- synthetic benchmark
- limited scale
- prediction availability dependent
- not production
- not APT detection
- not confirmed compromise
- not full TGN/TGAT

## Sprint-29 Options

- dashboard integration
- larger hard-negative benchmark
- real SIEM/Wazuh/Splunk validation
- canonical TGN-like implementation
- final technical report
