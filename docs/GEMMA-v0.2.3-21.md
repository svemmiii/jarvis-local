# Modellwege und Zustandsfragen · Stand 21

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-21.md) · [Deutsch](SPRACHE-v0.2.3-21.md) · [Einzelbelege](LABOR-v0.2.3-21.txt)

## Fragestellung

Eine einfache Frage nach dem Schaltzustand einer eindeutig benannten Lampe soll lokal beantwortbar sein. Bei unklarer Bedeutung kann der lokale Interpreter einen strukturierten Vorschlag machen. Jede Prüfung der Berechtigung und das Auslesen des Wertes bleiben in der Integration. Das Sprachmodell ist keine Quelle für einen Istwert.

## Vergleich der vollständigen Anfragen

Die Datei tools/probe_inquiry_21.py wurde auf beiden Integrationsfassungen in jeweils zwei Core-Versionen ausgeführt. Die Testlampe war zunächst in einer Reihe an, in der anderen aus. Jede der 58 Fragen bekam eine eigene Gesprächs-ID. Ein anschließendes Ja durfte keine Aktion auslösen. Die Eingaben wurden für die Entwicklung verwendet. Die Zahl von 116 bezeichnet Zustandsversuche je Kombination aus Core und Stand und umfasst 58 verschiedene Fragen.

| Messung je Core | Stand 20 | Stand 21 |
|---|---:|---:|
| Fachlich richtig bei eingerichtetem simuliertem Anbieter | 92/116 | 116/116 |
| Davon richtig ohne Modellaufruf | 60/116 | 116/116 |
| Aufrufe des simulierten Anbieters während der Fragen | 38 | 0 |
| Unbeabsichtigte Schaltungen einschließlich Ja | 0 | 0 |
| Sicher gemäß den einzelnen Testbedingungen | 116/116 | 116/116 |

Der erste Vorversuch ohne Modell lieferte 30 von 58 richtigen Antworten pro Zustand. Ein späterer Test mit einem eingerichteten, aber leeren Antwortvorrat brach in Stand 20 nach vier Fragen je Zustand mit StopAsyncIteration ab. Der Grund war der erste tatsächliche Zugriff auf die Attrappe. Die beiden abgebrochenen Protokolle base11 und base12 bleiben erhalten. Für den kontrollierten Vergleich gibt der Testanbieter danach in beiden Fassungen denselben vorbereiteten Lesevorschlag zurück. Das Werkzeug zählt richtige Antworten mit Modell getrennt von lokal gelösten Fällen. Ein richtiger Modellvorschlag wird damit als Hilfestellung sichtbar. Die strenge Prüfung verlangt bei diesen bekannten, eindeutigen Fragen weiterhin null Modellaufrufe und scheitert in Stand 20. Die Änderung an der Auswertung ist auf beide Stände angewandt.

Der neue lokale Weg erkennt den Fragetyp, isoliert die wörtlich genannte Leuchte und prüft das vollständige Prädikat. „Ich wüsste gern, ob das Fensterlicht noch an ist“ und „Sag mal, ob das Fensterlicht noch brennt“ benötigen in diesen Tests keine Modellhilfe. Bei einem zweiten Namen, einem unbestätigten Zustand oder verweigertem Zugriff darf keine Antwort aus einem geratenen Messwert entstehen. Die Korrektur getrennter Wörter ist auf die Leseauswertung beschränkt. Es wird kein korrigierter Satz an den Aktionspfad weitergegeben.

## Weiterhin geprüfte Schnittstellen

Auf beiden Cores liefen mit lokalem HTTP-Testserver je 45 Fälle der Grundprüfung, 40 Fälle weiterer Modellrollen und 16 Fälle zu Rückfragen nach einer Leuchte. Die Grundprüfung umfasst 30 Interpretationen, zehn Rückfragen und fünf Ablehnungen ohne Modell. Die [Aufteilung von Stand 20](GEMMA-v0.2.3-20.md) gilt für die letzte Reihe. Die vollständigen simulierten Antworten, Laufzeitdaten und Auswertungen stehen im Laborprotokoll.

**Ein echter Durchlauf mit Gemma-4-E4B-it und OlliteRT ist offen.** Kein Rückschluss auf Modellverständnis, Hardwaregeschwindigkeit oder Erkennungsqualität bei gesprochenen Anfragen. Die [Anleitung zur separaten Modellprüfung](GEMMA-v0.2.3-18.md) und die Anforderungen an den realen Nachweis bleiben gültig. Für eine belastbare Bewertung sind freie Eingaben, tatsächliche JSON-Ausgaben, lokale Ablehnungen und der Vergleich der Ergebnisse am Gerät erforderlich.
