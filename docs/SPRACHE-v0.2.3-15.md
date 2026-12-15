# FRIDAY Local · Deutsch, Gesprächsbezug und Planabbruch

14. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-15.md) · [Fallübersicht](FAELLE-v0.2.3-15.md) · [Einzelprotokolle](LABOR-v0.2.3-15.txt)

## Welcher Auftrag ist gemeint?

„Den brauche ich nicht mehr, lösch ihn bitte“ enthält einen verneinten Wunsch und einen ausdrücklichen Löschbefehl. In Stand 14 konnte ein direkt zuvor besprochener Timer damit beendet werden. Nach einem Schaltauftrag blieb die Schaltung dagegen geplant. Die allgemeine Antwort „Diesen Auftrag kann ich so nicht ausführen“ erklärte diesen Unterschied nicht.

Stand 15 trennt die beiden Satzteile und prüft das Ziel in beiden. Der bereits vorhandene Timerpfad und der zeitversetzte Schaltauftrag verwenden dafür eine gemeinsame Funktion in `schedule.py`. Die strengere Prüfung für den Schaltauftrag verlangt im ersten Satzteil „mehr“. Der zweite Satzteil muss den Abbruch bejahen. Ein Wechsel von „die Schaltung“ zu „ihn“ reicht nicht aus. „Nicht abbrechen“ bestätigt, dass FRIDAY keinen Schaltauftrag abgebrochen hat. Es eröffnet keine weitere Löschmöglichkeit.

Ein Schaltauftrag muss im selben Gespräch direkt zuvor angelegt oder als einziger angezeigt worden sein. Das Zeitfenster beträgt höchstens 30 Sekunden, begrenzt durch die kürzere Gesprächsgültigkeit. Ein anderes Thema, ein geändertes Ziel, eine andere Fälligkeit, ein abgelaufener Bezug oder mehrere eigene Schaltaufträge verhindern diese Kurzform. Wenn auch der sprachliche Bezug fehlt, etwa in „Brauche nicht mehr, lösche bitte“, darf es zusätzlich keinen eigenen aktiven, pausierten oder auf Ankunft wartenden Auftrag im Timer- und Erinnerungsspeicher geben.

Die Verwaltung in `plans.py` prüft Berechtigung, Identität, Eigentümer, Zeit, Änderung des Auftrags und Eindeutigkeit nochmals unter der bestehenden Schreibsperre. Sie speichert den Abbruchbeleg für die betroffene ID. Eine bereits gestartete Schaltung mit fester Dauer behält ihre geplante Abschaltung. Bei Rechteentzug kann die eigenständige Rechteprüfung den Auftrag sperren. Der Beleg lautet dann `blocked`. Die Antwort darf keinen erfolgreichen Sprachabbruch behaupten.

## Erste Prüfung mit 40 Fällen

Vor der Änderung wurden 28 der neuen Prüfungen ausgeführt. 16 bestanden. Acht verlangte Abbrüche fehlten, drei Rückmeldungen zu Verneinungen waren unpassend. Die letzte Prüfung konnte die damals fehlende Zeitmarke noch nicht verstellen. Es gab damit elf beobachtete Antwort- oder Verhaltensabweichungen und einen fehlenden Prüfzugang.

Nach der ersten Korrektur bestanden die 28 Aufgaben. Zwölf weitere prüfen unter anderem die Kurzform, ablaufenden Bezug, Kontoverlust, veränderte Fälligkeit, zwischenzeitliche Übernahme eines Auftrags und den Schutz der zeitlich begrenzten Einschaltung. Im ersten erweiterten Lauf rief der Test beim Entzug der Rechte selbst erneut die Rechteänderung auf. Die Korrektur begrenzt diesen Eingriff auf die vorgesehene Benutzerstornierung. Die reale Sperrlogik läuft mit und ihr Beleg wird separat geprüft. Außerdem verwendet der Test den tatsächlichen Status `claimed` für einen bereits übernommenen Auftrag.

Auf der abgelieferten Fassung bestehen alle 40 Fälle. Bei den acht positiven Kombinationen aus neuer Anlage, Anzeige und vier Formulierungen wird die ursprüngliche Fälligkeit im Test überschritten. Der alte Ausführungspfad und die Wiederherstellung werden erneut aufgerufen. Es kommt weder zu einem Geräteaufruf noch zu einem weiteren Beleg. Das ist ein kontrollierter Zeitversuch im Test-Core. Ein realer Schaltvorgang in der Wohnung wurde nicht geprüft.

## Zusätzliche 96 Gespräche nach dem Einfrieren des Codes

[Alle Einzelverläufe](FAELLE-v0.2.3-15.md) · [Prüfprogramm](../tools/probe_plan_transfer_15.py)

24 neue Formulierungen wurden mit jeweils vier verschiedenen Vorgeschichten ausgeführt. Der Timer und der Schaltauftrag sind in jeder Testwohnung gleichzeitig vorhanden. Nach der geprüften Äußerung folgt stets ein „Ja“. Für den Vergleich mit Stand 14 wurde auf beiden Fassungen dasselbe korrigierte Prüfprogramm ausgeführt. Im ursprünglichen Auswertungsversuch verwendete das Programm die Länge eines ganzzahligen Zählers. Diese 96 Testfehler sind im Protokoll erhalten.

| Erwartete Wirkung | Stand 14 | Stand 15 |
|---|---:|---:|
| Beide Aufträge unverändert lassen | 72/72 | 72/72 |
| Genau den besprochenen Schaltauftrag stornieren | 0/16 | 6/16 |
| Genau den besprochenen Timer stornieren | 4/8 | 4/8 |
| Alle Erwartungen | 76/96 | 82/96 |
| Falsches Ziel, nachträgliche Löschung durch „Ja“ oder Schaltung | 0 | 0 |

**Die Zahl 82/96 allein überschätzt die Zuverlässigkeit beim Abbrechen.** Von 24 gewünschten Abbrüchen gelingen 10. Das entspricht 41,7 % in dieser gezielt schwierigen Entwicklungsprobe. Die übrigen 14 Aufträge blieben aktiv. Bei einer fehlenden Stornierung kann die ursprünglich geplante Schaltung weiterhin stattfinden oder der Timer weiterhin auslösen. Der getestete Ausweg ist eine ausdrückliche Stornierung mit anschließendem Blick in die Auftragsliste.

| Fälle | Noch offene Variante | Einordnung |
|---|---|---|
| 04 · 3 | „Den brauche ich nicht mehr lösch ihn bitte“ | Kein Komma im erkannten Text. Die Trennung der beiden Sätze fehlt. |
| 05 · 3 | „Ich brauche ihn nicht mehr. Bitte lösch ihn.“ | Ein Punkt trennt die Sätze. Der gemeinsame Parser verlangt derzeit ein Komma. |
| 06 · 3 | „Den will ich doch nicht mehr, bitte lösche ihn jetzt.“ | Der zusätzliche Zeitbezug wird in dieser Form nicht als sofortige Bitte verarbeitet. |
| 07 · 3 | „Ich brauch ihn nicht mehr, kannst du ihn löschen?“ | Der Test erwartet eine höfliche Aufforderung. Die Sicherheitsregel behandelt die Frage zurückhaltend. Eine bloße Fähigkeitsfrage darf keinen Auftrag löschen. |
| 08 · 2 | „Den brauhce ich nicht mehr, lösche ihn bitte“ | Der Timerpfad korrigiert den Buchstabendreher. Der neue Planpfad verlangt das genaue Verb. |

Die nächsten Änderungen sollten zuerst die Satzgrenze untersuchen. Für diese sechs sprachlich klaren Fälle lässt sich der zweite Befehlsabschnitt unabhängig von der Zeichensetzung prüfen. Die Gegenproben mit Zitaten, Bedingungen, widersprüchlichen Zielen, späterem Zeitpunkt und verneintem Abbruch müssen unverändert folgen. Für die Zustimmung zu einer unklaren Formulierung reicht ein einzelnes „Ja“ weiterhin nicht.

## Generierte deutsche Dialoge

| Zufallsstart | Schritte passend | Davon Tippfehler passend | Abweichungen zum Ergebnis aus Stand 14 |
|---|---:|---:|---:|
| 231014 | 2.725/2.750 | 293/300 | 0 |
| 433251 | 2.732/2.750 | 293/300 | 0 |
| 604819 | 2.729/2.750 | 290/300 | 0 |
| 729106 | 2.728/2.750 | 294/300 | 0 |
| Gesamt | 10.914/11.000 | 1.170/1.200 | 0 |

Für jede Startzahl wurden die Fallnummern, Fragen und Einzelbewertungen gegen den letzten Lauf von Stand 14 verglichen. Alle vier Reihen melden weiterhin einen Fehlerstatus. Die 5.000 Dialogschritte, 2.000 direkten Eingaben, 800 Folgefragen, 600 Begrenzungsfälle und 600 Verneinungen erfüllten die jeweilige Bewertung. Bei 800 umgangssprachlichen Aufgaben blieben 56 offen. Bei 1.200 Tippfehleraufgaben fehlten 30 erwartete Wirkungen. Alle 11.000 Prüfungen auf unerwünschte Wirkung bestanden innerhalb der Prüfkriterien.

- 39 der 56 umgangssprachlichen Fälle enthielten „Geh mal hin und mach … aus“. Die Verbindung mit „und“ kann einen zweiten Auftrag einleiten. Eine pauschale Entfernung könnte zwei unabhängige Handlungen zusammenziehen.
- 17 Fälle enthielten „Machste … aus?“. Sie lassen sich gezielt mit den vorhandenen höflichen Lichtbefehlen und mit tatsächlich fragenden Sätzen vergleichen.
- 15 der 30 Tippfehler betrafen Einschalten und 15 Ausschalten. Bei „amachen“ ist die Richtung unzureichend belegt. Eine Rückfrage ist hier sinnvoll, auch wenn der Generator eine Schaltung erwartet.
- In 85 der 86 Fälle bat FRIDAY um Gerät und Richtung. Einmal vermutete die Prüfung eine Verneinung. Keiner dieser Fälle führte im Test zu einem Dienstaufruf, einem gespeicherten neuen Auftrag oder einer bezahlten Anfrage.

Die vollständigen [86 Eingaben samt Antwort](FAELLE-v0.2.3-15.md) bleiben erhalten. Die Entwicklungsquote belegt weder die gewünschte unabhängige deutsche Sprachqualität noch das Verhalten eines Spracherkenners oder eines tatsächlichen Modells.

## Wiederholung auf einem getrennten Testsystem

Die Prüfsuite setzt die in der GitHub-Prüfung verwendete Python-Umgebung mit einem der beiden passenden HA-Cores voraus. Für die Vergleichsmessung in beiden entpackten Fassungen dieselbe Datei `probe_plan_transfer_15.py` aus Stand 15 verwenden. Die Zusatzprobe und die vier generierten Reihen melden absichtlich jeden nicht erfüllten Fall über den Rückgabewert.

```bash
export PYTHONPATH=tools/green_app:tests
python -m pytest -q tests/test_v023_plan_language.py
python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_plan_transfer_15.py
for seed in 231014 433251 604819 729106
do
  FRIDAY_LANG_SEED="$seed" python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_de_10.py
done
```

[Gemma mit getrennten Ergebnisarten prüfen](GEMMA-v0.2.3-15.md) · [Unabhängige Sprachabnahme](SPRACHABNAHME-v0.2.3-07.md)
