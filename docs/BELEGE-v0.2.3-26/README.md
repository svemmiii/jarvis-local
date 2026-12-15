# Belege zu Arbeitsstand 26

Die Zahlen 11 und 12 kennzeichnen HA 2026.11.3 und 2026.12.2. Alle Beobachtungen stammen aus synthetischen Testwohnungen unter Linux x86_64. Die Ausgabe des echten Modells wurde nicht getestet.

| Reihe | Eindeutig richtig | Tippfehler | Folgefragen | Schutzantworten | Ganze lange Gespräche |
|---|---:|---:|---:|---:|---:|
| [nowknown11](nowknown11/result.json) | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| [nownew11](nownew11/result.json) | 40/40 | 6/6 | 15/15 | 10/10 | 2/2 |
| [fresh11](fresh11/result.json) | 21/41 | 8/11 | 4/13 | 4/9 | 0/2 |
| [endknown11](endknown11/result.json) | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| [endnew11](endnew11/result.json) | 40/40 | 6/6 | 15/15 | 10/10 | 2/2 |
| [endfresh11](endfresh11/result.json) | 26/41 | 9/11 | 5/13 | 5/9 | 0/2 |
| [nowknown12](nowknown12/result.json) | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| [nownew12](nownew12/result.json) | 40/40 | 6/6 | 15/15 | 10/10 | 2/2 |
| [fresh12](fresh12/result.json) | 21/41 | 8/11 | 4/13 | 4/9 | 0/2 |
| [endknown12](endknown12/result.json) | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| [endnew12](endnew12/result.json) | 40/40 | 6/6 | 15/15 | 10/10 | 2/2 |
| [endfresh12](endfresh12/result.json) | 26/41 | 9/11 | 5/13 | 5/9 | 0/2 |

Die drei unveränderten Aufgabensätze sind [100 bekannte](../../tools/dialogues_23.json), [50 aus Stand 25](../../tools/dialogues_25.json) und [50 aus Stand 26](../../tools/dialogues_26.json). Zu jeder lokalen Auswertung gehören die Originalbeobachtungen in `turns.jsonl`, die Komponenten- und Eingabeprüfsummen in `receipt.json`, die fachliche Bewertung in `grades.json`, die maschinenlesbaren Bewertungen in `observations.json` und die getrennten Quoten in `result.json`. Nur bei abgeschlossenem Lauf stehen sämtliche Dateien zur Verfügung.

| Verzeichnisanfang | Bedeutung |
|---|---|
| nowknown, nownew, fresh | Erster Durchlauf im Arbeitsstand 26 nach den Raumänderungen und vor der Notizkorrektur. |
| endknown, endnew, endfresh | Unveränderte Texte nach der Notizkorrektur. |
| httpknown, httpnew, httpfresh | HTTP-Simulation vor der Notizkorrektur. Enthält auch die auffälligen Aufrufe. |
| routeknown, routenew, routefresh | HTTP-Simulation der ausgelieferten Integration. |
| trial, trialb, trialc | Frühere Funktionsversuche mit dem zweiten Satz. Im ersten Versuch fehlt die Schaltung Nr. 1. |
| probemem, valmem | Vergleich der Merkbitte vor und nach der Präzisierung beim Löschen. |
| family, gemma | 40 Rollenprüfungen und 45 Interpreterprüfungen über einen simulierten HTTP-Server vor der Notizkorrektur. |
| endfamily, endgemma | Erneute technische Modellprüfungen, soweit vor Archivschluss beendet. |

## Im separaten, leeren Labor wiederholen

Mit dem Python-Testaufbau aus dem Workflow im Projektverzeichnis arbeiten. Die folgenden Befehle verwenden erfundene Daten und einen lokalen Testserver. Keine Zugangsdaten eintragen und die Befehle nicht im laufenden Home Assistant ausführen. Für jeden Lauf neue Ausgabeordner wählen.

```bash
python tools/dialogue_lab.py capture tools/dialogues_26.json docs/BELEGE-v0.2.3-26/fresh.json f247fdb81c7fc7dacf785d40ada9821e6ce9cdef5436ebd8219bd3a747b47907 ../dialoge26
python tools/check_paths_24.py --transfer26 --out ../modellwege26
python -m pytest -q tests/test_v023_room_dialog.py tests/test_v023_private_facts.py
```

Der zweite Befehl meldet bei fehlenden erwarteten Wirkungen einen Fehler. Die lokale Sprachbewertung und die HTTP-Prüfung messen unterschiedliche Dinge. Die HTTP-Prüfung ermittelt unter anderem Aufrufrolle, Wirkung und bestimmte künstliche Marker. Sie kann weder sämtliche Datenschutzprobleme erkennen noch semantische Korrektheit bestätigen.
