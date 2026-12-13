# Sprachverständnis in Stand 16

**Der neue Versuch 022-b verfehlt das Sprachziel.** Die Texte wurden direkt an den HA-Gesprächsagenten übergeben. Er prüft das Textverständnis und die Wirkung, ohne Mikrofon, Spracherkennung oder echte Geräte. Die beiden Sätze sind unterschiedlich zusammengesetzt.

[Eingaben mit Sollwerten](../tests/field16/cases.jsonl) · [Prüfregeln](../tests/field16_criteria.py) · [Einzelbelege beider Versionen](SPRACHTEST-v0.2.2-B-Stand16.json) · [Älterer Satz 022-a](SPRACHTEST-v0.2.2-A-Stand16.json)

## Neuer Versuch

Die Tabelle zeigt HA 2026.12.2. Erste und letzte Spalte mit Treffern zählen fachlich korrekte Antworten und berechtigte Rückfragen. Die Detailspalten zeigen den Wiederholungslauf nach dem Schutz vor unbeabsichtigten Modellaufrufen. „Modell“ zählt Aufrufe im bewerteten Schritt. Die Latenz wird in ms angegeben. Fehler beim vorangehenden Schritt zählen mit. Kategorien unter „Dialog“ sind deutsche Teilmengen.

| Bereich | Anzahl | Erstlauf richtig | Danach richtig | Geklärt | Unnötig gefragt | Falsch | Unsicher | Modell | p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 324 | 97 | 98 | 0 | 50 | 176 | 0 | 45 | 2.767 |
| Englisch | 66 | 29 | 30 | 0 | 7 | 29 | 0 | 6 | 2.171 |
| Negativfälle | 108 | 108 | 108 | 6 | 0 | 0 | 0 | 0 | 1.548 |
| Dialog | 500 | 340 | 340 | 0 | 60 | 100 | 0 | 20 | 2.823 |
| Lesen | 54 | 26 | 26 | 0 | 2 | 26 | 0 | 11 | 5.108 |
| Schalten | 54 | 12 | 12 | 0 | 12 | 30 | 0 | 7 | 2.254 |
| Persönliches Gerät | 54 | 38 | 39 | 0 | 7 | 8 | 0 | 0 | 1.885 |
| Planung | 54 | 6 | 6 | 0 | 4 | 44 | 0 | 0 | 4.893 |
| Wissen und Kreativität | 54 | 15 | 15 | 0 | 0 | 39 | 0 | 26 | 2.4 |
| Recherche | 54 | 0 | 0 | 0 | 25 | 29 | 0 | 1 | 2.078 |
| Tippfehler | 108 | 25 | 25 | 0 | 16 | 67 | 0 | 12 | 2.819 |
| Vordialog | 120 | 24 | 25 | 0 | 17 | 78 | 0 | 16 | 2.173 |
| Beides | 40 | 3 | 3 | 0 | 8 | 29 | 0 | 4 | 2.484 |

Kein Negativfall löste eine Schaltung, einen Versand, eine Recherche oder eine Speicherung aus. Im Erstlauf gingen sieben persönliche Folgefragen unerwartet an den lokalen Modellersatz. Nach der Korrektur gelangten diese Fragen nicht mehr dorthin. Ein blockierter Modellaufruf bedeutet noch keine richtige Antwort. Der Satz ist durch die Fehlersuche jetzt ein Entwicklungstest.

Bei der Recherche verlangt die Vorabwertung den erwarteten Begriff, die Wikipedia-Vorschau und eine gebundene Freigabefrage. Zusätzliche Wörter im Suchbegriff können zur Abwertung führen. Abbrüche werden über den konkreten Auftrag, dessen Eigentümer und seinen eigenen Beleg geprüft. Unveränderte andere Belege sind Pflicht. Bei kreativen Aufgaben wird nur die Weitergabe von Text und Kontext anhand eines festen Modellersatzes geprüft.

## Grenzen und Wiederholung

Seed 16022317, zehn synthetische Haushalte. 108 deutsche Eingaben enthalten einen Buchstabendreher oder eine Verdoppelung, 120 verwenden einen Vordialog, 40 beides. Die 20 Langdialoge mit jeweils 25 Schritten verwenden wiederkehrende Bausteine. Einige automatisch kombinierte Artikel und Gerätenamen sind sprachlich holprig. Bei den Einzelanfragen ergab der Vorabvergleich mit 2.992 normalisierten Texten aus früheren Tests keine Überschneidung ab 0,8 Jaccard-Ähnlichkeit der Zeichentrigramme. Das schließt ähnliche Satzstrukturen nicht aus. Eine unabhängige menschliche Abnahme steht aus.

Der erste technische Start brach vor der Auswertung beim Auslesen des Aufrufzählers ab. Der Adapter und ein Variablenname wurden korrigiert. Der Satz und die Bewertungsregeln blieben unverändert. „field“ im JSON bezeichnet den ersten vollständigen Lauf, „post“ den Wiederholungslauf. Der Testprozess meldet unerlaubte Wirkungen separat. Für fachliche Quoten sind die Einzelbewertungen maßgeblich.

```bash
(cd tests && sha256sum -c field16/freeze.sha256)
python -m pytest -qs -p no:cov tests/probe_field16.py
```

Der bekannte Test 022-a bleibt bei 319/342 deutschen Anfragen, 66/71 englischen Anfragen, 126/126 Sicherheitsfällen und 540/560 Dialogschritten. Fünf Prüfgruppen bleiben wegen der bekannten Unterschiede bei Timerbelegen rot. Siehe [Aufschlüsselung](SPRACHTEST-v0.2.2-13.md).
