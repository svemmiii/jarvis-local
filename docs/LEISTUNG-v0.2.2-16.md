# Reaktionszeiten in Stand 16

Die Grenze für die zusätzliche Verzögerung von Automationen bleibt bei 50 ms. Vor der letzten Änderung am Modellübergang bestanden fünf der sechs regulären Zeitmessungen. Die Verteilung schwankt. Die Ursache des Ausreißers ist ungeklärt.

| Home Assistant | Lauf 1 | Lauf 2 | Lauf 3 |
|---|---:|---:|---:|
| 2026.11.3 | 1,738 ms | −0,455 ms | 7,041 ms |
| 2026.12.2 | 342,958 ms | 19,493 ms | 1,137 ms |

Bei dem Ausreißer auf 2026.12.2 lag das 95. Perzentil ohne FRIDAY bei 2,035 ms, mit FRIDAY bei 344,993 ms. Drei gesonderte Diagnoseläufe ergaben 56,377, 29,077 und −29,266 ms Differenz. Auch die Kontrollläufe ohne Integration schwankten. Eine Entlastung der Integration lässt sich daraus nicht ableiten.

Der höchste lokale p95 betrug 3,317 ms, mit simulierter Modelllast 24,283 ms bei einem Ziel unter 250 ms. Die zusätzliche Automationsverzögerung lag während der Dauerlast bei 1,550 ms, alle 424 Anfragen wurden angenommen. Bei Spitzenlast wurden 2.088 von 2.600 Anfragen abgewiesen. Die Grenzen für 32 Gespräche und 512 Anfragekennungen innerhalb des Schutzzeitraums blieben bestehen.

Nach der letzten Absicherung des Modellpfads bestand auf jeder Version ein weiterer regulärer Lauf. Er erfolgte parallel zu Funktionstests. Diese Einzelmessungen ersetzen die vorherige Reihe nicht. Die [Rohdaten](PRUEFLAEUFE-v0.2.2-16.json) enthalten die ursprünglichen Reihen unter `versions`, die nachgelagerten Prüfungen unter `post_guard`. Alle Messungen stammen aus dem x86-64-Labor. Der [Vergleich am Pi](Pi-Vergleich-v0.2.2.md) steht aus.
