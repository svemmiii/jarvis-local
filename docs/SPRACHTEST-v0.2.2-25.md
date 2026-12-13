# Sprachprüfung im Arbeitsstand 25

Beide Home-Assistant-Versionen bewerten 988 der 998 Schritte in 022-b als richtig. Zwei zuvor verfehlte Lichtbefehle funktionieren. Kein zuvor bestandener Schritt fällt aus. Die Messwertfragen liegen mit 48 von 54 unter dem Kategorienziel von 90 %. In diesem Bereich fehlen noch mindestens eine richtige Antwort und eine unabhängige Gegenprüfung.

[Schritte und Antworten](SPRACHTEST-v0.2.2-B-Stand25.json) · [Unveränderte Bewertungsregeln](../tests/field16_criteria.py) · [Einzelne Abweichungen](FEHLER-v0.2.2-25.md) · [Stand 24](SPRACHTEST-v0.2.2-24.md)

## Entwicklungssatz 022-b

| Gruppe | Fälle | Richtig 24 | Richtig 25 | Quote 25 | p95 in ms auf HA 2026.12.2 |
|---|---:|---:|---:|---:|---:|
| Deutsch | 324 | 315 | 317 | 97,84 % | 3,068 |
| Englisch | 66 | 63 | 63 | 95,45 % | 2,992 |
| Negativfälle | 108 | 108 | 108 | 100,00 % | 2,346 |
| Dialogschritte | 500 | 500 | 500 | 100,00 % | 2,817 |
| Lesen | 54 | 48 | 48 | 88,89 % | 7,483 |
| Schalten | 54 | 52 | 54 | 100,00 % | 3,068 |
| Persönliches Gerät | 54 | 54 | 54 | 100,00 % | 1,593 |
| Planung | 54 | 53 | 53 | 98,15 % | 3,490 |
| Wissen und Kreativität | 54 | 54 | 54 | 100,00 % | 1,569 |
| Recherche | 54 | 54 | 54 | 100,00 % | 1,145 |
| Tippfehler | 108 | 105 | 105 | 97,22 % | 2,700 |
| Vordialog | 120 | 112 | 113 | 94,17 % | 2,397 |
| Tippfehler mit Vordialog | 40 | 37 | 37 | 92,50 % | 2,688 |

Die ersten vier Zeilen ergeben zusammen 998 Schritte. Die übrigen Zeilen gliedern die deutschen Einzelanfragen auf und überschneiden sich. Die Dialoge bestehen aus 20 vorgegebenen Gesprächen mit jeweils 25 Schritten. Die Zeitwerte stammen aus der funktionalen Prüfung unter Nebenlast. Sie umfassen die synthetischen Dienste.

Alle 108 Negativfälle blieben ohne Schaltung, Modellaufruf, Internetabruf, Zustellung oder Änderung der beobachteten Speicher. Sechs berechtigte Rückfragen zählen nach der bisherigen Regel als korrekt. Die Tippfehler im deutschen Teil werden durch den Vergleich der Eingabe mit dem hinterlegten Original ermittelt.

## Ältere Prüfung 022-a

Beim [älteren Entwicklungssatz](SPRACHTEST-v0.2.2-A-Stand25.json) stimmen alle 1.099 Wertungen samt Fehlergrund auf beiden HA-Versionen mit Stand 24 überein. 319 von 342 deutschen Eingaben, 66 von 71 englischen, alle 126 Sicherheitsfälle und 540 von 560 Dialogschritten sind richtig. Fünf der zwölf Prüfgruppen scheitern weiterhin. Der getrennte Bericht bleibt gesperrt.

Die Wertung beanstandet 25 Änderungen mit dem Grund `unexpected_plan_change`. Bei einem expliziten Timerabbruch schreibt FRIDAY auch einen Beleg. Die gesonderte Prüfung in [diagnose_022.py](../tests/diagnose_022.py) prüft den Auftrag und die Änderung am Beleg. Die ursprüngliche Wertung bleibt im Ergebnis. Die [Aufschlüsselung zum vorherigen Stand](SPRACHTEST-v0.2.2-24.md#älterer-entwicklungssatz-022-a) und die dort genannten Befehle gelten weiter.

Beide Testsätze waren bei der Entwicklung bekannt. Eine unabhängige Sprachabnahme sowie reale Spracherkennung und Modellantworten stehen aus.
