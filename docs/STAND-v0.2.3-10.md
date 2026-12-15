# FRIDAY Local v0.2.3 · Arbeitsstand 10

14. Dezember 2026 · Interne Testversion · [Sprachbericht](SPRACHE-v0.2.3-10.md) · [Prüfprotokolle](LABOR-v0.2.3-10.txt) · [Abnahmematrix](MATRIX-v0.2.3-10.md) · [Home Assistant Green und Rücksicherung](GREEN-v0.2.3-10.md)

**Ergebnis der Sprachentwicklung.** Aus 14 von 25 bestandenen Aufgaben der bisherigen Nachprobe wurden 25 von 25. Die zwei generierten Reihen enthalten weiterhin 74 bzw. 62 offene Schritte. Tippfehler in Schaltaufträgen fallen besonders auf. Diese Reihen sind auf die geprüften Geräte und Dialogaufgaben beschränkt. Keine Freigabe zur Veröffentlichung, für Autonomie oder v0.3.0.

## Änderungen gegenüber Stand 09

- Neue typisierte Restzeitfrage in [timer_questions.py](../custom_components/friday_local/timer_questions.py). Das Lesen in [schedule.py](../custom_components/friday_local/schedule.py) ist von der Anlage getrennt. Der neue Pfad prüft die Sichtbarkeit unter der Auftragssperre. Auch bestehende Referenzoperationen verlangen die Zugehörigkeit zur aktuell offenen, sichtbaren Menge. Es gibt keine automatische Auswahl eines anderen Timers bei Verlust des Gesprächsbezugs.
- [live_questions.py](../custom_components/friday_local/live_questions.py) trennt den Namen einer Lampe von umgebenden Fragewörtern. Die zusätzliche Rechtschreibkorrektur für Eigenschaften setzt eine ausdrücklich erkannte Lampe voraus. [spoken.py](../custom_components/friday_local/spoken.py) prüft in Schaltwünschen höfliche Zusätze gegen die Namen im Katalog. [light_phrases.py](../custom_components/friday_local/light_phrases.py) behandelt kleine Folgeänderungen. Die Referenz und die wirksamen Rechte werden weiterhin geprüft.
- [55 Timerprüfungen](../tests/test_v023_timer_return.py) und [79 Lichtprüfungen](../tests/test_v023_light_wording.py) ergänzen Hauptsuite und Green-Vorprüfung. Der neue [Sprachgenerator](../tools/probe_de_10.py) bleibt getrennt auswertbar. Der optionale Green-Test hat jetzt 970 Vorprüfungen statt 836. Keine Änderungen an der GitHub-Pipeline, der Standardanrede, den Speicherformaten oder den Geschwindigkeits-, Ressourcen- und Sicherheitsgrenzen.

## Prüfungen der letzten Fassung

Linux x86-64, Python 3.14.10, temporäre HA-Testwohnungen. Reale HA-Prozesse mit künstlichen Geräten. Die Funktionsprüfungen liefen teilweise parallel, die Reihen überschneiden sich. Die englischen Bestandsfälle bleiben enthalten. Die englischen Summen aus pytest sind zur Rückverfolgung unverändert übernommen.

| Prüfung | Beobachtung |
|---|---|
| Hauptlauf Core 2026.12.2 mit sechs Prozessen | 2748 passed, 2118 warnings in 359.96s. Status bestanden. Reaktionsprüfung getrennt. |
| Abdeckung einschließlich Zweigen | 91,17 % bei mindestens 90 %. Gemeinsame Prüfung von access.py, admin.py und config_flow.py bei 100 % bestanden. |
| Core 2026.11.3 mit zwei Prozessen | 929 passed, 858 warnings in 203.32s. Auswahl aus allen test_v023-Dateien, probe_personal_023, test_v022_job_dialog und test_v022_final. Die zweite vollständige Hauptsuite steht aus. |
| Bekannte Nachprobe | 2026.12.2 mit 25 passed, 30 warnings in 12.82s. 2026.11.3 mit 25 passed, 30 warnings in 13.47s. |
| Lokaler Modelladapter | 2026.12.2 mit 45 passed, 50 warnings in 22.48s. 2026.11.3 mit 45 passed, 50 warnings in 22.31s. Die erwarteten Modellantworten kommen vom lokalen HTTP-Testserver. Keine Gemma-Inferenz. |
| Green-App im x86-Labor | Vorprüfung und separater Neuladetest mit 970 und 1 Erfolgen. Gesamtstatus bestanden. Die Prüfsoftware kontrolliert den Fingerabdruck vor und nach den Tests. Kein physischer Green und kein ARM64-Build. |
| Update von 0.2.2, Neustart und Rücksicherung | bestanden. Siehe upgrade10b im Protokoll für gespeicherte Einstellungen, gelöschte Notiz und unerwartete Sendungen. |
| Statisch und Auswertung | Ruff, Mypy für model.py und Gitleaks-Verzeichnisprüfung bestanden. Rechnerische Auswertungsprüfung mit 26 passed in 0.22s. |

## Frühere Versuche und verbleibende Grenzen

Bei der Ausgangsprüfung der Timer bestanden 23 von 55. Nach der ersten Änderung waren es 54. Der fehlenden Erinnerungszustellung in der Testwohnung wurde vor einem weiteren Lauf ein simuliertes Ziel zugeordnet. 55 von 55 bestanden. Bei den ersten zusätzlichen Lichttests stieg das Ergebnis von 31 auf 54 von 54. Der Widerruf wird in der letzten Fassung ausdrücklich durch eine Sperre ausgelöst. Die folgenden 25 Fälle ergaben zunächst 23 und nach der Anpassung für vertauschte Endbuchstaben 25 Treffer.

Eine unerwünschte Korrektur von „sieht“ fand sich erst in der breiteren Prüfung. Vor dem Schutz dieses Worts ergab der Hauptlauf 1 failed, 2747 passed, 2113 warnings in 385.87s mit 91,19 % Abdeckung. Die Auswahl für 2026.11.3 ergab 1 failed, 928 passed, 858 warnings in 169.40s. Die frühere Green-Vorprüfung und der Reload erreichten 969 und 1 Erfolge. Die Fehlversuche und die beiden isolierten Reproduktionen bleiben im Protokoll. Die Testanforderung wurde beibehalten.

Ausgangspunkt war die vollständige ZIP von Stand 09 mit SHA-256 `028149f383a306169035b42e5d25fa04a6085cf4c221a0caed946b08ef942fda`. Der Komponentenfingerabdruck der letzten Fassung nach check_pi.py lautet `64a9b8fe24db296be4b89d90d4f50fe47042a44ad823cd7b3acdd4417efc3930`. Das Manifest der Integration bleibt auf 0.2.3. Nur Prüfberichte und Dokumentation wurden nach Erstellen des Haupttestarchivs ergänzt.

Die 2.600-Anfragen-Spitzenlast und 72-Stunden-Dauerprüfung wurden in diesem Block nicht wiederholt. Hardwareverbrauch, Sprachqualität unter realen Bedingungen, Modellverhalten und Zustellung sind weiterhin offen. Die persönliche Anrede bleibt wie vereinbart Gegenstand der Praxisprüfung. Kein GitHub-Upload, keine Änderung an einer produktiven Installation.

## Getrennte Reaktionsmessungen

Nach Ende der anderen Testprozesse wurden die HA-Versionen nacheinander mit tests/test_responsiveness.py geprüft. FRIDAY_LATENCY_AA=1 ergänzt den Vergleich mit einer zweiten Referenz. Jede Zahlengruppe zeigt den p95 in Millisekunden für **Referenz / Vergleich / Differenz**. A/B misst mit FRIDAY, A/A vergleicht zwei Referenzen bei entladener Integration. Je Modus umfasst die Messung 240 Takte, 240 Zustandsereignisse und 48 Automationsereignisse. Maßgeblich ist für jede Messgröße die zusätzliche Verzögerung von höchstens 50 ms.

| Lauf | Core | Vergleich | Takt | Zustand | Automation |
|---|---|---|---|---|---|
| A | 2026.12.2 | A/B | 1,076 / 1,235 / 0,159 | 1,079 / 1,145 / 0,066 | 1,655 / 1,703 / 0,048 |
| A | 2026.12.2 | A/A | 56,073 / 1,115 / -54,957 | 56,120 / 1,102 / -55,018 | 70,853 / 2,392 / -68,461 |

- fin12a mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 12.09s

Alle Messungen bleiben dokumentiert. Unterschiedliche Ausgangswerte und frühere Grenzüberschreitungen in den Ständen 07 und 08 begrenzen die Vergleichbarkeit. Negative Differenzen belegen keine Beschleunigung. Die formale Abnahme auf einem getrennten Green bleibt offen.
