# FRIDAY Local v0.2.3 · Arbeitsstand 09

14. Dezember 2026 · Interne Testversion · [Sprachbericht und offene Fälle](SPRACHE-v0.2.3-09.md) · [Prüfprotokolle](LABOR-v0.2.3-09.txt) · [Abnahmematrix](MATRIX-v0.2.3-09.md) · [Green und Rücksicherung](GREEN-v0.2.3-09.md)

**Ergebnis.** Die regulären Tests der Integration sind auf Core 2026.12.2 bestanden. Bei der zusätzlichen deutschen Nachprobe bleiben elf von 25 Aufgaben offen. Die unbekannte Sprachqualität, die Interpretation durch ein echtes Modell, die physischen Geräte und die Hardwareabnahme sind offen. Keine Freigabe zur Veröffentlichung oder für v0.3.0.

## Referenz und Änderungen

Die [ursprüngliche Basis](BASIS-v0.2.3.md) ist v0.2.2, Commit `771be8e8ce2ae84c0916022406fc8a380fe3dfb9`. Der Ausgangsstand 08 wurde aus dem vollständigen Quellarchiv mit SHA-256 `8aee055ed693bec7c8c4a9f873b7b195ee22be5c316d9d2e5d994d06d4235659` entpackt. Komponentenfingerabdruck von Stand 09 nach `tools/check_pi.py` ist `48b468649a04af0787d688acafde8c734e7c05989fae8988c3b1143b66facefa`. Das Manifest bleibt bei 0.2.3. Keine geänderten Berechtigungsregeln, neuen Speicherformate, geänderten Grenzwerte oder Änderungen an der CI. Die beiden neuen Prüfprogramme in tools entstanden nach dem Packen des Hauptlaufs und wurden gesondert ausgeführt. Die getestete Integration und die Haupttests sind unverändert.

- **R23-02/03/08.** In `router.sensor_reply` verdrängte eine Zustandsfrage den vorhandenen Schaltbezug. Die Funktion darf ihn jetzt für dieselbe bestätigte Lampe erhalten. Die Operation selbst wird verworfen. `live_questions.lamp_properties` trennt das benannte Objekt von den erfragten Eigenschaften. `abilities.live_level` prüft die Werte gemeinsam aus einem aktuellen Zustand. `light_phrases.small_step` führt kleine Folgeänderungen über die vorhandenen relativen Gerätefunktionen aus.
- **R23-01/03/19.** Im Interpreter war bei einer absoluten Helligkeit nur eine benannte Lampe zugelassen. `interpreter.brightness_hint` kann die zuvor gesteuerte Lampe binden. Bei einem relativen Wunsch müssen Richtung und einzelne Referenz mit der unabhängigen lokalen Auswertung übereinstimmen. Der Interpreter bestimmt weder Schrittgröße noch Dienst. Der Verlauf wird dafür nicht übertragen. Ein Modellvorschlag löst eine Frage aus. `control_proposal.revised_percent` ersetzt bei einer eindeutigen absoluten Korrektur nur den vorgeschlagenen Wert. Die Frist bleibt bei höchstens 30 Sekunden und wird durch Korrekturen nicht verlängert.
- **A23-06/11/30.** Der Zeitpunkt einer neuen Rückfrage wird im offenen Gesprächszustand vermerkt. Eine vor der Frage empfangene Eingabe darf keine nachträgliche Zustimmung werden. Die Prüfung umfasst vor dem Aufruf auch den Fall einer zwischenzeitlich anderen Helligkeit bei einem relativen Vorschlag. Geprüfte negative Fälle ohne unautorisierte oder doppelte Schaltungen. Die Beobachtung gilt nur für die nachgestellten Fälle.
- **R23-10/20.** Die Nachprobe enthält auch Misserfolge. Der separate Versuch mit früherer Zuordnung von Restzeitfragen dient der Ursachenprüfung und wurde nicht in diese Fassung übernommen. Die normale Suite bleibt unverändert streng. Die zusätzlichen Sprachaufgaben sind ausführbar und mit Hashwerten dokumentiert.

## Laborprüfung

Linux x86-64, Python 3.14.10, temporäre Home-Assistant-Testwohnungen, keine Produktionsinstallation. Funktionale Prüfungen liefen teilweise parallel. Die Reihen überschneiden sich und werden nicht zusammengerechnet.

| Prüfung | Beobachtung |
|---|---|
| Hauptlauf 2026.12.2 | 2.614 bestanden, 1.981 Warnungen in 324,12 s. Fünf Prozesse aus dem entpackten Testarchiv. Temporäre Verzeichnisse erfolgreicher Fälle wurden entfernt. Die Reaktionsprüfungen liefen getrennt. |
| Abdeckung | 91,21 % einschließlich Zweigen bei mindestens 90 %. access.py, admin.py und config_flow.py jeweils 100 %. |
| 2026.11.3 | 524 ausgewählte Regressionen in 78,57 s bestanden, darunter alle 200 neuen Fälle. Zwei Pfadwarnungen der Laborumgebung. Die aus Stand 07 übernommene Umgebung hat eine Rückzugswarnung für av 19.0.0. Kein Audio verarbeitet. Ein kompletter zweiter Hauptlauf steht aus. |
| Modelladapter | 45 von 45 pro Core-Version mit lokalem HTTP-Testserver, getrennt von der Hauptsuite. Das tatsächliche Modell wurde nicht geladen. |
| Zusätzliche Nachprobe | 14 bestanden, 11 fehlgeschlagen in 6,31 s. Getrennter Timer-Versuch mit fünf bestandenen von sechs Prüfungen. |
| Green-App im x86-Labor | Fingerabdruck vor und nach den Tests geprüft. 836 von 836 Vorprüfungen in 218,22 s und separater Neuladetest in 2,10 s bestanden. Kein ARM64-Build oder physischer Green-Nachweis. |
| Installation und Wiederherstellung | Neuinstallation, Installation über 0.2.2, Neustart und Rücksicherung des vorherigen Testzustands mit echten HA-Prozessen bestanden. 0 unerwartete Sendungen. Gelöschter Testeintrag blieb entfernt, vorhandene Präferenz erhalten. |
| Statisch | Ruff, Mypy für model.py und lokale Gitleaks-Verzeichnisprüfung bestanden. Kein Online-Lauf von GitHub Actions, kein Upload. |

## Offene Abnahme

Für die Kriterien gelten unverändert die bisherigen Grenzwerte. Es gab in diesem Block keine erneute 2.600-Anfragen-Spitzenlast, Messung von CPU und RAM auf dem Green oder 72-Stunden-Prüfung. Keine Aussage über Live-Beschleunigung gegenüber v0.2.2 oder die Dauer der GitHub-Prüfung. Zulassungs-, Warteschlangen- und Überlasttests bleiben Bestandteil des Projekts. Das vollständige externe Prüfverfahren einschließlich realer Hardware, Spracherkennung und Sprachausgabe, Gebrauchsqualität, Diagnosen, TV, Zustellung und Modell bleibt erforderlich. Die [Anleitung](GREEN-v0.2.3-09.md) enthält den Rückweg. Der Quellstand ist für die getrennte Testumgebung vorgesehen.

## Getrennte Reaktionsmessungen

Nach Ende der anderen Testprozesse wurden die HA-Versionen nacheinander mit tests/test_responsiveness.py geprüft. FRIDAY_LATENCY_AA=1 ergänzt den Vergleich mit einer zweiten Referenz. Jede Zahlengruppe zeigt den p95 in Millisekunden für **Referenz / Vergleich / Differenz**. A/B misst mit FRIDAY, A/A vergleicht zwei Referenzen bei entladener Integration. Je Modus umfasst die Messung 240 Takte, 240 Zustandsereignisse und 48 Automationsereignisse. Maßgeblich ist für jede Messgröße die zusätzliche Verzögerung von höchstens 50 ms.

| Lauf | Core | Vergleich | Takt | Zustand | Automation |
|---|---|---|---|---|---|
| A | 2026.12.2 | A/B | 6,235 / 41,746 / 35,511 | 6,227 / 41,761 / 35,535 | 17,727 / 51,596 / 33,869 |
| A | 2026.12.2 | A/A | 67,254 / 1,134 / -66,120 | 68,446 / 1,135 / -67,311 | 78,588 / 1,820 / -76,768 |
| A | 2026.11.3 | A/B | 1,190 / 1,368 / 0,179 | 1,205 / 1,215 / 0,010 | 1,725 / 1,785 / 0,060 |
| A | 2026.11.3 | A/A | 1,175 / 1,114 / -0,061 | 1,147 / 1,114 / -0,032 | 3,862 / 1,678 / -2,184 |
| B | 2026.12.2 | A/B | 1,098 / 30,156 / 29,058 | 1,147 / 30,173 / 29,026 | 1,668 / 19,255 / 17,587 |
| B | 2026.12.2 | A/A | 1,203 / 1,151 / -0,052 | 1,138 / 1,139 / 0,001 | 3,685 / 2,593 / -1,092 |
| B | 2026.11.3 | A/B | 1,105 / 2,558 / 1,453 | 1,112 / 2,413 / 1,301 | 1,836 / 3,769 / 1,933 |
| B | 2026.11.3 | A/A | 1,560 / 1,110 / -0,450 | 1,538 / 1,134 / -0,404 | 2,156 / 1,772 / -0,383 |
| C | 2026.12.2 | A/B | 1,088 / 1,518 / 0,430 | 1,084 / 1,378 / 0,294 | 1,666 / 3,544 / 1,879 |
| C | 2026.12.2 | A/A | 15,935 / 1,146 / -14,789 | 15,945 / 1,129 / -14,816 | 30,864 / 1,751 / -29,113 |
| C | 2026.11.3 | A/B | 1,084 / 30,087 / 29,003 | 1,103 / 34,640 / 33,536 | 1,954 / 39,417 / 37,463 |
| C | 2026.11.3 | A/A | 1,079 / 1,148 / 0,069 | 1,096 / 1,166 / 0,069 | 1,778 / 3,288 / 1,509 |

- fin12a mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 10.90s
- fin11a mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 10.85s
- fin12b mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 10.26s
- fin11b mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 9.82s
- fin12c mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 9.96s
- fin11c mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 9.85s

Alle Messungen bleiben dokumentiert. Unterschiedliche Ausgangswerte und frühere Grenzüberschreitungen in Stand 07 begrenzen die Vergleichbarkeit. Negative Differenzen belegen keine Beschleunigung. Die formale Abnahme auf einem getrennten Green bleibt offen.
