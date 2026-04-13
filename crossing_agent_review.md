# Revision de Crossing_agent

## Estado
No es adecuado para optimizar los pesos reales de AgenteTresEnRaya en su forma actual.

## Hallazgos
1. La funcion de fitness usa una formula sintetica fija y no mide rendimiento en partidas reales.
2. El cromosoma no representa el diccionario de pesos_eval del agente de 3 en raya.
3. El modulo ejecuta entrenamiento al importarse, lo que introduce efectos laterales no deseados.
4. La mutacion principal hace swap de posiciones, pero no altera valores de forma controlada para este problema.
5. No hay persistencia estandar de pesos en JSON para recuperar mejores individuos.

## Recomendacion
Mantener el archivo como referencia historica y usar un pipeline dedicado en:
- ga_tictactoe_engine.py
- ga_tictactoe_evaluator.py
- train_ga_weights.py
- compare_baseline_vs_ga.py

Este pipeline si optimiza pesos_eval con torneos reales contra presets balanceado, defensivo y agresivo.
