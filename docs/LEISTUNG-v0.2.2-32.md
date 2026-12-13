# Reguläre Zeitprüfung · Arbeitsstand 32

**Alle sechs regulären Zeitläufe bestanden auf dem isolierten Linux-Testsystem.** Höchste beobachtete Zusatzverzögerung 6,557 ms bei Automationen, Grenzwert 50 ms. Das ist eine Funktionsprüfung der endgültigen Codefassung auf x86-64. Die verbindliche Leistungsbewertung für das Zielgerät steht aus.

Nach Abschluss der Hauptsuite liefen die unveränderten drei Tests aus [test_responsiveness.py](../tests/test_responsiveness.py) ohne Coverage seriell, dreimal pro HA-Version. Währenddessen wurden keine weiteren Leistungstests gestartet. Python 3.14.10, CPU-Zuordnung 0 und 1. Pro Phase werden 240 Taktmessungen, 240 Zustandsereignisse und 48 Automationsereignisse erfasst. Angegeben sind p95-Zeiten in ms. Die drei Differenzen vergleichen jeweils den aktiven Lauf mit der zugehörigen Referenz. Negative Differenzen zeigen Streuung. Die letzte Spalte bezieht sich auf den Test mit 10.000 Zielen.

| HA | Lauf | Takt Δ | Zustand Δ | Automation ohne | Automation mit | Automation Δ | 10.000 Ziele p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 5,556 | 4,956 | 1,714 | 8,271 | 6,557 | 1,880 |
| 2026.11.3 | 2 | 1,957 | 2,887 | 2,618 | 1,965 | -0,653 | 1,870 |
| 2026.11.3 | 3 | 2,346 | 1,534 | 1,997 | 7,253 | 5,256 | 2,140 |
| 2026.12.2 | 1 | -4,894 | -6,582 | 14,980 | 1,861 | -13,119 | 7,600 |
| 2026.12.2 | 2 | 0,310 | 0,389 | 2,078 | 2,673 | 0,594 | 1,940 |
| 2026.12.2 | 3 | 1,458 | 1,575 | 1,806 | 4,976 | 3,170 | 1,790 |

Alle sechs Prüfungen mit 8.000 Freigaben und alle vier Indexgrößen je Durchlauf bestanden. Die CPU-Messung innerhalb eines Aufrufs ist keine Aussage über den Leerlaufverbrauch. In der separaten Kapazitätsprüfung bestanden zusätzlich pro Version 30/30 Prüfungen mit 640 reinen Lesezugriffen, 96 Modellgesprächen und einer einzelnen Schaltung an der simulierten Leuchte. Die Prüfungen überschneiden sich mit der Hauptsuite.

## Einordnung

Es wurden keine weiteren Optimierungen der Ereignisschleife vorgenommen. Die Laboroptimierung ist abgeschlossen. Die vollständige Spitzenreihe wurde in diesem Stand nicht erneut durchgeführt. Die [früheren Fehlversuche](LEISTUNG-v0.2.2-31.md) bleiben erhalten. In Stand 31 bestanden 4/6 reguläre und 2/3 Spitzenläufe. Der reguläre Automationswert erreichte 93,628 ms. Der aktuelle Erfolg bei regulärer Last erlaubt keine Aussage, dass diese Schwankung dauerhaft behoben sei.

[Alle Messungen und Testkennungen](PRUEFLAEUFE-v0.2.2-32.json) · [Grenzen und Docker-Testablauf](PI-DOCKER-v0.2.2-32.md) · [Ressourcen und Langzeitprüfung](PRUEFUNG.md)

Der Pi-Test enthält unverändert 2.600 Anfragen pro Spitze und prüft drei Spitzenläufe. Ein Durchlauf mit kontrollierter Ablehnung wird im historischen Vergleich weiterhin als Fehler protokolliert. Eine gesonderte fachliche Bewertung setzt die nachweislich erschöpfte zuständige Kapazität, sichere Abweisung ohne Nachholung, verfügbare lokale Funktionen und anschließende Erholung voraus. Die üblichen Zeit-, RAM-, CPU-, Sicherheits- und Lebenszyklusgrenzen bleiben verbindlich.
