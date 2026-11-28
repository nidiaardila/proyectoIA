# Revisión del alcance
Revisor: Nidia Ardila (autorrevisión)
Fecha: 2026-11-27

Acierto: Los requerimientos no funcionales (RNF-01 a RNF-04) y sus criterios (CA-06 a CA-09) reutilizan métricas ya medidas en el Gate 2 (latencia menor a 6 segundos, logs JSON con huellas SHA-256 sin PII y citas exactas sobre docs/reglamento_interno_rrhh.txt).

- Hallazgo 1 (criterio 4): RF-01 no tenía un caso negativo para entrada vacía o inválida, y CA-03 no especificaba el texto exacto esperado cuando la pregunta queda fuera del reglamento.
  Decisión: aceptado. Cambio: se agregó CA-10 (RF-01) para pregunta vacía con respuesta de error en JSON y se precisó en CA-03 el texto "No tengo informacion suficiente" con "fuentes" vacía ([]).

- Hallazgo 2 (criterio 5): H5 concentra pruebas de rendimiento, privacidad, precisión de citas, documentación y ensayo de la defensa en un solo hito de 6 h.
  Decisión: rechazado. Motivo: corresponde exactamente a la reserva del 30 % (6 h) calculada en presupuesto_alcance.py y se verifica objetivamente con CA-06, CA-07 y CA-08 al cierre de las unidades 3.5 a 3.7.

- Hallazgo 3 (criterio 2): RF-05 (supervisión humana con LangGraph para escalamiento de casos sensibles) ya tiene un prototipo en src/grafo_supervision.py y podría evaluarse para el MVP.
  Decisión: aplazado. Se vuelve a evaluar al terminar H4 si quedan al menos 2 h libres del presupuesto de construcción sin tocar el margen de imprevistos de 4 h.
