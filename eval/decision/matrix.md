# Model karar matrisi (D9)

Üreten: `python -m tutor_eval.metrics.decision --write`. Kalite q: ortalama bir modele karşı kazanma olasılığı (Bradley–Terry). Süre saniye, maliyet $ (liste fiyatı). Pareto: başka bir model hem daha iyi hem daha hızlı/ucuz değil.

## Agent 3 (segment metni)

| model | quality | ci95 | checklist | lesson_checklist | supported_rate | contradicted | atesman_spoken | duration_ratio | median_s | p90_s | cost_per_call | error_rate | pareto_speed | pareto_cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| alibaba:qwen4-max | 0.895 | [1.473, 3.144] | 0.944 | 0.958 | 0.884 | 0 | 70.03 | 0.93 | 20.7 | 37.8 | 0.0238 | 0.0 | ✓ | ✓ |
| openai:gpt-6.1-terra | 0.858 | [1.213, 2.538] | 0.941 | 0.875 | 0.9 | 1 | 62.78 | 1.014 | — | — | 0.0168 | 0.0 |  | ✓ |
| openai:gpt-6-luna | 0.76 | [0.594, 1.824] | 0.954 | 0.938 | 0.903 | 0 | 59.75 | 1.209 | 11.7 | 23.2 | 0.0018 | 0.0 | ✓ | ✓ |
| gemini:gemini-2.5-flash | 0.686 | [0.236, 1.376] | 0.874 | 0.854 | 0.891 | 1 | 61.32 | 1.069 | 19.7 | 44.9 | 0.0213 | 0.0 |  |  |
| alibaba:deepseek-v4.1-flash | 0.665 | [0.11, 1.329] | 0.917 | 0.771 | 0.874 | 2 | 68.17 | 0.923 | 11.8 | 20.9 | 0.0062 | 0.0 |  |  |
| alibaba:qwen3.8-flash | 0.58 | [-0.3, 0.975] | 0.881 | 0.958 | 0.837 | 2 | 68.88 | 0.807 | 20.4 | 41.0 | 0.0023 | 0.0 |  |  |
| evren:gemma-4-31b | 0.398 | [-0.951, 0.046] | 0.894 | 0.854 | 0.854 | 1 | 60.65 | 0.984 | 102.9 | 260.6 | — | 0.091 |  |  |
| local:Qwen/Qwen2.5-14B-Instruct | 0.105 | [-3.221, -1.369] | 0.681 | 0.458 | 0.903 | 4 | 55.96 | 0.651 | 276.4 | 514.8 | 0.0 | 0.0 |  | ✓ |
| local:Qwen/Qwen2.5-7B-Instruct | 0.013 | [-5.254, -3.654] | 0.548 | 0.416 | 0.893 | 5 | 58.57 | 0.678 | 285.2 | 888.4 | 0.0 | 0.016 |  |  |

## Agent 2 (senaryo)

| model | quality | ci95 | checklist | p16_duration_ok | p17_worked_example | median_s | p90_s | cost_per_call | error_rate | pareto_speed | pareto_cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| alibaba:deepseek-v4.1-flash | 0.916 | [1.616, 3.965] | 0.929 | 0.892 | 0.984 | 20.3 | 36.2 | 0.008 | 0.0 | ✓ | ✓ |
| alibaba:qwen4-max | 0.728 | [0.278, 1.829] | 0.94 | 1.0 | 1.0 | 34.5 | 64.3 | 0.0291 | 0.0 |  |  |
| openai:gpt-6-luna | 0.706 | [0.23, 1.631] | 0.964 | 0.983 | 1.0 | 15.0 | 15.0 | 0.0025 | 0.0 | ✓ | ✓ |
| alibaba:qwen3.8-flash | 0.688 | [0.151, 1.465] | 0.952 | 1.0 | 1.0 | 28.0 | 37.9 | 0.0024 | 0.0 |  | ✓ |
| openai:gpt-6.1-terra | 0.684 | [0.031, 1.501] | 0.976 | 1.0 | 1.0 | — | — | 0.0212 | 0.0 |  |  |
| gemini:gemini-2.5-flash | 0.503 | [-0.887, 0.848] | 0.905 | 1.0 | 0.903 | 38.2 | 57.2 | 0.0271 | 0.0 |  |  |
| evren:gemma-4-31b | 0.405 | [-1.335, 0.237] | 0.964 | 1.0 | 1.0 | 130.7 | 233.5 | — | 0.0 |  |  |
| local:Qwen/Qwen2.5-14B-Instruct | 0.079 | [-3.539, -1.698] | 0.621 | 0.638 | 0.724 | 509.1 | 1094.5 | 0.0 | 0.111 |  | ✓ |
| local:Qwen/Qwen2.5-7B-Instruct | 0.048 | [-4.052, -2.397] | 0.619 | 0.333 | 0.903 | 268.6 | 366.8 | 0.0 | 0.0 |  |  |

## Agent 1 (konu paketi)

| model | runs_ok | p43_violations | overview_mains | cycles | unmeasured_mains | longest_correct_rate | solver_source | median_s | p90_s | cost_per_call | error_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| alibaba:deepseek-v4.1-flash | 18/18 | 6 | 3 | 0 | 10 | 0.58 | 0.981 | 53.1 | 64.8 | 0.0179 | 0.0 |
| alibaba:qwen3.8-flash | 18/18 | 0 | 2 | 0 | 10 | 0.55 | 0.988 | 71.9 | 105.5 | 0.0045 | 0.0 |
| alibaba:qwen4-max | 18/18 | 1 | 3 | 2 | 3 | 0.51 | 0.992 | 93.2 | 111.1 | 0.0654 | 0.0 |
| evren:gemma-4-31b | 18/18 | 5 | 3 | 0 | 13 | 0.5 | 1.0 | 256.1 | 341.8 | — | 0.053 |
| gemini:gemini-2.5-flash | 18/18 | 8 | 5 | 0 | 9 | 0.53 | 1.0 | 87.5 | 108.2 | 0.0541 | 0.0 |
| local:Qwen/Qwen2.5-14B-Instruct | 16/18 | 11 | 2 | 0 | 24 | 0.35 | 0.929 | 864.1 | 1554.6 | 0.0 | 0.514 |
| local:Qwen/Qwen2.5-7B-Instruct | 17/18 | 31 | 0 | 2 | 68 | 0.12 | 0.814 | 834.8 | 1551.4 | 0.0 | 0.296 |
| openai:gpt-6-luna | 18/18 | 3 | 0 | 0 | 1 | 0.4 | 1.0 | 43.9 | 43.9 | 0.0047 | 0.0 |
| openai:gpt-6.1-terra | 18/18 | 0 | 0 | 0 | 2 | 0.23 | 0.99 | — | — | 0.0488 | 0.0 |

## Tek modelli yapılandırma

| model | quality_agent3 | quality_agent2 | topic_wait_s | lesson_wait_s | wait_s | cost_per_lesson |
|---|---|---|---|---|---|---|
| alibaba:qwen4-max | 0.895 | 0.728 | 93.2 | 72.3 | 165.5 | 0.2135 |
| openai:gpt-6.1-terra | 0.858 | 0.684 | — | — | — | 0.154 |
| openai:gpt-6-luna | 0.76 | 0.706 | 43.9 | 38.2 | 82.1 | 0.0162 |
| gemini:gemini-2.5-flash | 0.686 | 0.503 | 87.5 | 83.1 | 170.6 | 0.1877 |
| alibaba:deepseek-v4.1-flash | 0.665 | 0.916 | 53.1 | 41.2 | 94.3 | 0.0569 |
| alibaba:qwen3.8-flash | 0.58 | 0.688 | 71.9 | 69.0 | 140.9 | 0.0184 |
| evren:gemma-4-31b | 0.398 | 0.405 | 256.1 | 391.3 | 647.4 | — |
| local:Qwen/Qwen2.5-14B-Instruct | 0.105 | 0.079 | 864.1 | 1023.9 | 1888.0 | 0.0 |
| local:Qwen/Qwen2.5-7B-Instruct | 0.013 | 0.048 | 834.8 | 1157.0 | 1991.8 | 0.0 |

## Öneriler (plandaki kurallar)

- default: alibaba:qwen4-max
- quality_floor: 0.805
- fast: alibaba:qwen4-max
- cheap: openai:gpt-6.1-terra
- cheap_unpriced: []
- domestic: evren:gemma-4-31b
- local: local:Qwen/Qwen2.5-14B-Instruct

## Agent 3 kırılımı (Bradley–Terry)

| model | sayısal | sözel | kısa kaynak | uzun kaynak |
|---|---|---|---|---|
| alibaba:qwen4-max | 1.621 | 2.104 | 2.9 | 1.746 |
| openai:gpt-6.1-terra | 0.759 | 2.125 | 2.3 | 1.454 |
| openai:gpt-6-luna | 1.831 | 0.903 | 1.304 | 0.903 |
| alibaba:deepseek-v4.1-flash | 0.525 | 0.601 | 0.919 | 0.436 |
| gemini:gemini-2.5-flash | 0.66 | 0.683 | 0.601 | 0.7 |
| alibaba:qwen3.8-flash | 0.097 | 0.338 | -1.35 | 0.674 |
| evren:gemma-4-31b | -0.687 | -0.227 | -0.932 | -0.315 |
| local:Qwen/Qwen2.5-14B-Instruct | -1.71 | -2.457 | -2.764 | -1.713 |
| local:Qwen/Qwen2.5-7B-Instruct | -3.096 | -4.07 | -2.978 | -3.885 |

sayısal: 80 karşılaştırma, sözel: 162 karşılaştırma, kısa kaynak: 70 karşılaştırma, uzun kaynak: 172 karşılaştırma
