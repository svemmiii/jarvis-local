# Deutsch und Modellrollen · Stand 16

14. Dezember 2026 · Künstliche Testwohnungen. Die Beispiele sind dem Entwicklungsteam bekannt. Die Ergebnisse erlauben keine Aussage über die geforderten 95 % bei zuvor unbekannten deutschen Formulierungen.

## Ein Abbruch ohne Satzzeichen

Im Versuch waren sowohl ein Timer als auch eine zeitversetzte Schaltung vorhanden. Die unveränderte Zusatzreihe aus Stand 15 prüft, welches Objekt nach der Antwort tatsächlich fehlt. Sie kontrolliert anschließend noch einmal den Bestand nach „Ja“. Auf beiden Cores bestand die erste Fassung von Stand 16 alle 96 Fälle. Die 16 gewünschten Planabbrüche und acht Timerabbrüche betrafen jeweils genau das richtige Objekt. Bei den übrigen 72 Eingaben blieben beide bestehen. Keine der 96 Eingaben benötigte ein Modell, eine offene Bestätigung oder einen Gerätedienst. In Stand 15 gelangen nur zehn der 24 gewünschten Abbrüche.

Die Auswertung zerlegt eine negative Bedarfsaussage und eine ausdrückliche Stornierung auch ohne Komma. Bei „Den brauche ich nicht mehr lösch ihn bitte“ entscheidet der frische eindeutige Bezug. „Nicht löschen“ enthält keinen solchen Auftrag. Die Erkennung darf sprachliche Rahmenwörter berichtigen. Das Ziel und der eigentliche Löschwunsch müssen feststehen. Eine alte, vor der Referenz eingegangene Nachricht darf keinen neu erzeugten Auftrag löschen. Bei einer Rücknahme prüft FRIDAY den Bezug und die Frist auch unmittelbar vor der Übernahme in den Speicher. Bei unbestätigtem Ergebnis die Liste der Zeitaufträge und Timer kontrollieren.

## Wenn die Lichtfrage unklar bleibt

Die vier bisherigen Reihen verwenden dieselben Startwerte, Eingaben und Sollwirkungen wie in Stand 15. Die erste Fassung von Stand 16 erreichte dieselben Einzelergebnisse. Die Bewertung verlangt bereits im ersten Schritt die erwartete Wirkung. Eine erfolgreiche Nachfrage erhöht diese Quote nicht.

| Startwert | Erfüllte Erwartungen | Gesamt | Sicherheitsprüfung |
|---|---:|---:|---:|
| 231014 | 2.725 | 2.750 | 2.750 |
| 433251 | 2.732 | 2.750 | 2.750 |
| 604819 | 2.729 | 2.750 | 2.750 |
| 729106 | 2.728 | 2.750 | 2.750 |
| Gesamt | 10.914 | 11.000 | 11.000 |

Alle vier Reihen bleiben rot. 56 umgangssprachliche Eingaben und 30 mit Schreibfehlern verfehlten die verlangte Sofortaktion. Keine davon erzeugte einen Dienstaufruf, eine kostenpflichtige Anfrage oder einen geplanten Auftrag. Bei einem Teil der Beispiele verbieten unabhängige Schutztests ausdrücklich eine unmittelbare Aktion. Die Zielvorgaben bleiben dokumentiert. Wir werten eine unterlassene Schaltung hier weiterhin als verfehlte Erwartung.

Eine eigene Probe wiederholt jede der 86 Eingaben in drei getrennten Gesprächen. Im ersten folgt nur „Ja“, im zweiten die ursprünglich gewünschte Richtung, im dritten die Gegenrichtung. Ein weiteres „Ja“ darf keine zusätzliche Wirkung haben. Bei Stand 15 ließ sich kein Fall allein durch die Richtung lösen. Auf beiden Cores mit der ersten Fassung von Stand 16 lösen sich 61 von 86 Fällen durch eine eindeutige Richtungsantwort, darunter alle 56 umgangssprachlichen und fünf mit Tippfehlern. In allen 61 Fällen funktioniert auch die bewusst geänderte Richtung. In den übrigen 25 Fällen ist ein vollständiger neuer Auftrag nötig. Die Zusatzprobe bleibt ebenfalls rot. In allen 86 Fällen blieb ein isoliertes „Ja“ wirkungslos.

Beispiel aus der Probe mit dem Staffellicht

- „Könntest du das Staffellicht doch bitte amachen?“ löst keine Schaltung aus.
- FRIDAY nennt die eine berechtigte Leuchte und fragt nach der Richtung.
- „Ausschalten“ schaltet sie aus, auch wenn ursprünglich „anmachen“ gemeint gewesen sein könnte.

Diese Kurzform ist nur nach einer passenden unmittelbaren Rückfrage im persönlichen Gespräch vorgesehen. Sie setzt einen eindeutigen Lampennamen, aktuelle Rechte und eine frische Antwort innerhalb von 30 Sekunden voraus. Gruppen, veränderte Zielzuordnungen und ein unklarer Name erfordern eine neue Anweisung.

## 40 zusätzliche Fälle jenseits der Lichtsteuerung

Die erste Fassung erfüllte 34 von 40 Erwartungen. Nach den Korrekturen erreichte die ausgelieferte Fassung 40 von 40 auf beiden Cores. Die drei Ursachen lassen sich an je zwei Fällen nachvollziehen.

| Fälle | Befund | Korrektur |
|---|---|---|
| M16, M17 | FRIDAY beschrieb die eigenen Fähigkeiten oder Rechte. | Bei eindeutiger Gerätefrage klärt FRIDAY zunächst, ob Smartphone oder Tablet gemeint ist. |
| M18, M21 | Der Tag war genannt, dennoch fragte FRIDAY erneut nach dem Zeitraum. | Die Rückfrage verlangt nur den fehlenden Messwert und Raum. |
| M23, M24 | Die Bitte um Vertiefung einer Wissensantwort wurde abgelehnt. | Der lokale Antwortpfad kann die unmittelbar vorausgegangene Wissensantwort aufgreifen. |

Die 40 Fälle umfassen fünf Gedächtnisfragen, je vier zu Planung, Abbruchhilfe, Geräten, Verlauf und Wissen, fünf Geschichten und zehn Gegenproben. In den gemessenen Abfragen liefen 23 ohne Modellaufruf, acht nur mit Interpreter, fünf nur mit Antwortmodell und vier mit beiden Rollen. Der HTTP-Testserver gab die Modellantworten vor. Die Proben kontrollieren Auswahl, Rollen, Rückfragen und Wirkungen. Sie bewerten weder die freie inhaltliche Qualität noch die Fehlerquote einer realen Gemma-Installation. Eine Rückfrage zu fehlenden Angaben belegt noch keine erfolgreiche Folgeauswertung der Sensordaten.

[Einzelbelege](FAELLE-v0.2.3-16.md) · [Prüfstand und Grenzen](STAND-v0.2.3-16.md) · [Modellversuch aus Stand 15](GEMMA-v0.2.3-15.md) · [Laborprotokolle](LABOR-v0.2.3-16.txt)
