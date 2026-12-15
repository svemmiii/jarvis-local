# FRIDAY Local v0.2.3 · Arbeitsstand 21

15. Dezember 2026 · interner Teststand für getrennte Systeme. **Keine öffentliche oder produktive Freigabe.**

[Deutsch und sämtliche Erstfehler](SPRACHE-v0.2.3-21.md) · [Modellwege](GEMMA-v0.2.3-21.md) · [Abnahmematrix und nächste Nachweise](MATRIX-v0.2.3-21.md) · [Green und Rückweg](GREEN-v0.2.3-21.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Laborprotokoll](LABOR-v0.2.3-21.txt)

## Ergebnis im Alltag

„Sag mal, ob das Fensterlicht noch brennt“ und „Ist das Fensterlicht moment an an?“ werden bei eindeutiger Zuordnung als Zustandsfragen beantwortet. Für die Vergleichsserie mit 58 Fragen bei ein- und ausgeschalteter Lampe gelangen je Core 116 von 116 Auskünften ohne Modellaufruf. In Stand 20 gelangen 60 unmittelbar und insgesamt 92 mit vorbereiteten Vorschlägen. Das ist eine kontrollierte Funktionsprüfung. Die Leistung eines echten Gemma-Modells ist offen.

Bei einer Bitte mit beschädigtem Schaltwort kann FRIDAY um eine vollständige Neuformulierung bitten. 17 der 23 aus Stand 20 bekannten Schaltfälle boten eine Frage mit benannter Leuchte an, sechs benötigten die vollständige Anweisung. Alle 92 nachfolgenden Varianten funktionierten je Core. Die 23 ausgebliebenen Sofortaktionen bleiben im Ergebnis enthalten. Das Kriterium für die Erstwertung wurde nicht geändert.

| Synthetische deutsche Texte | Fachlich erfüllt | Anmerkung |
|---|---:|---|
| Vier bekannte Reihen | 10.914/11.000 | 86 verfehlte Sofortaktionen |
| Vergleich aus Stand 20 | 2.727/2.750 | Die drei Zustandsfragen sind korrigiert |
| Neuer Startwert | 2.714/2.750 | 33 Schaltwünsche und drei andere Lesefehler |
| Geschlossene Dialoge des neuen Plans | 50/50 | Je 25 Schritte, schon in den 2.750 enthalten |

Alle drei zusätzlich untersuchten Lesefehler sind auf Stand 20 und 21 reproduzierbar. Bei den Gruppen mit fehlerhaftem Umlaut und bei überlagerten Tippfehlern ist weitere Arbeit möglich. Die Hauptgrenze der Aussagekraft ist inzwischen der wiederholte Einsatz desselben Generators. Weitere zufällige Startwerte ersetzen keine unabhängige deutsche Prüfung. Die gesonderte Auswertung langer Gespräche akzeptiert nun erst 20 vollständig gelungene Dialoge. Die Gegenbeispiele und die zwei verschärften Werkzeugtests sind im Sprachbericht dokumentiert.

## Technische Änderungen

- live_questions.named_light und _state_frame setzen die Leuchte erst nach wörtlicher Zuordnung als Platzhalter ein. Das Hilfsverb, die eingebettete Frage und der vollständige Zustand werden geprüft. Die Lesefunktion liefert keine ausführbare Anweisung. Die Berechtigung und die aktuelle Identität prüft der vorhandene Leseweg in router. Die Bejahung einer früheren Frage ist keine Richtungsangabe.
- spoken.embedded_state wird für direkte und eingebettete Fragen wiederverwendet. Eine abschließende Alternative „oder nicht“ ist nur bei einem vollständigen lesbaren Fragesatz zulässig. Keine globale Änderung der Negationsprüfung, Namensauflösung oder Geräteausführung.
- light_phrases.rephrase_power prüft zusätzlich die Originalschreibweise eines Umlauts für die Aufforderung zur Wiederholung. Eine Referenz benötigt weiter die eigenständige Prüfung des unveränderten Auftrags. Kein neues Recht, kein zusätzlicher Modellzugriff, kein geänderter Grenzwert.
- tools/score_dialogs.py zählt bestandene lange Dialoge getrennt von der Länge ihrer Planung. Die 95-Prozent-Grenze insgesamt, 90 Prozent pro Kategorie und bei Tippfehlern sowie 100 Prozent Sicherheit gelten unverändert. Bei einem fehlenden Schritt scheitert der jeweilige Dialog.

## Reproduzierbarkeit

Basis ist das vollständige Stand-20-Archiv mit SHA-256 5604669f9928e17fb00b69dfdf91218fac8d86378fb14b80d9e85403ba2bf424. Komponentendigest in Stand 21 ist bbd6a6aa470f0e2ee093c5e16256fbbf32ff31c328000be7325e7f73d67739e5. SHA-256 der Green-ZIP ist 72733a4a5c9b4988b892797f5bc71dec6213e87e857ff01f5e2ba758b7955dcc. Die Prüfsumme der Gesamt-ZIP wird nach dem Verpacken berechnet. Python 3.14.10, Linux x86_64. Die beiden Hauptläufe fanden nacheinander in getrennten Kopien mit jeweils sieben pytest-Prozessen statt. Andere Funktionsprüfungen liefen parallel. Die Leistungsmessung ist davon getrennt.

| Prüfung | HA 2026.12.2 | HA 2026.11.3 |
|---|---:|---:|
| Hauptlauf, bestanden | 3.789 | 3.789 |
| Fehler und ausgelassene Tests | 0 | 0 |
| Dauer | 310,09 s | 366,96 s |
| Abdeckung mit Verzweigungen | 91,44 % | 91,43 % |
| Zugang, Administration, Konfigurationsdialog | 100 % | 100 % |
| HTTP-Simulation Grundprüfung, Modellrollen, Licht | 45/45, 40/40, 16/16 | 45/45, 40/40, 16/16 |
| Werkzeugtests nach der Korrektur | 171 | 171 |
| Einstellungen speichern, neu starten und rücklesen | bestanden | bestanden |
| Installation, Upgrade, Neustart und Rücksicherung auf 0.2.2 | bestanden | bestanden |

Der erste Lauf der neuen Tests ergab 80/81. Eine Zustandsfrage mit „oder nicht?“ löste einen überflüssigen Auswahldialog aus. Diese Frage ist jetzt als positive Prüfung für beide Lampenzustände enthalten. Der zusätzliche Gegenversuch mit einem Schaltbefehl darf keine Referenz oder Aktion anlegen. Die 18 gezielten Nachtests und alle 83 Fälle bestanden. Zwei mit einem leeren simulierten Antwortvorrat abgebrochene Vergleiche mit Stand 20 sind im Modellbericht erklärt. Der erste Versuch zum Typnachweis verglich eine andere Schreibweise und ergab keine identische Codeabbildung. Er wurde nicht übernommen.

Im ersten Hauptlauf auf 2026.12.2 und der ersten Green-Prüfung fehlte an einer neuen lokalen Liste ein Typkommentar. Der erneute Vergleich vor und nach der Ergänzung zeigt bytegleiche kompilierte Python-Codeobjekte auf allen drei Optimierungsstufen. Die Protokolle typefix und typefixed enthalten beide Versuche. Der vollständige 11er-Lauf, die 83 neuen Tests nochmals auf dem 12er-Core, die neue Green-Prüfung und das Upgrade beider Cores verwenden den korrigierten Quelltext. Die Typprüfung der sechs betrachteten Module besteht auf beiden Cores. Die vollständige Typprüfung meldet weiterhin 152 Befunde in 38 Dateien. Die Meldungen ohne Zeilennummern stimmen mit Stand 20 überein. Nach der Festlegung der Integrationsfassung wurden ausschließlich Auswertungswerkzeuge, Zusatzproben und Dokumentation bearbeitet.

Chromium 158 prüfte die Rechteoberfläche mit 1.000 Testentitäten, die mobile Darstellung, den Offline-Bogen und das Speichern von sieben Stilwerten sowie der Gedächtnisoption mit erneutem Lesen nach Prozessneustart. Die Browserläufe waren lokal. Kein GitHub-Upload, kein Zugriff auf die Wohnung.

## Green und Leistung

Die erste Vorprüfung im x86-Labor bestand mit 2.011 Funktionstests und einem separaten Neuladetest. Auch die erneut gebaute Green-App bestand 2.011/2.011, Neuladen und die erneute Integritätsprüfung auf demselben Laborrechner.

P07 prüft die zusätzliche p95-Verzögerung in Millisekunden. Die Grenze bleibt bei 50 ms für jede Spalte mit aktiver Integration. Der Kontrollwert wird nicht abgezogen. Negative Differenzen sind Messschwankungen. Vorliegende Fehlversuche bleiben in der Wertung. Der Fehllauf von Stand 20 mit 60,499 ms bleibt ebenfalls dokumentiert.

| Core | Lauf | Ereignisschleife | Zustand | Automation | Größtes Delta Kontrolle | Ergebnis |
|---|---|---:|---:|---:|---:|---|
| 2026.12.2 | A | 0,032 | -0,029 | -0,572 | 1,452 | bestanden |
| 2026.11.3 | A | 31,668 | 34,921 | 39,525 | -0,464 | bestanden |
| 2026.11.3 | B | -0,258 | -0,346 | -4,11 | -0,006 | bestanden |
| 2026.12.2 | B | -0,614 | -0,749 | -1,877 | 0,052 | bestanden |
| 2026.12 | C | – | – | – | – | offen |
| 2026.11 | C | – | – | – | – | offen |

Von sechs geplanten Messpaaren sind 4 vollständig protokolliert. Davon bestanden 4. Die restlichen Messpaare liegen im vereinbarten Zeitfenster noch nicht vor und bleiben offen. 
Der Laborrechner ist kein Home Assistant Green. P05/P07/P11 auf der Referenzhardware, 72 Stunden Dauerbetrieb, das echte Modell, reale Benachrichtigungen, Gerätewirkung und der unabhängige deutsche Sprachtest fehlen weiterhin. Lasttests ausschließlich auf einem getrennten System. Vor dem Austausch des Komponentenordners die Installation und die zugehörigen Daten sichern. Für die Rückkehr zum vorigen Stand Code und Daten gemeinsam aus der Sicherung wiederherstellen. Keine neuen Autonomiefunktionen. G-CORE-23 bleibt offen.
