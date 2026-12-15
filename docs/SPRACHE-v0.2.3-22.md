# Sprachprüfung · FRIDAY Local v0.2.3 · Stand 22

15. Dezember 2026 · [Prüfstand](STAND-v0.2.3-22.md) · [Einzelprotokoll](LABOR-v0.2.3-22.txt) · [Änderungen nach dem ersten Volltest](KONTEXT-v0.2.3-22.diff)

## Ein kompletter Alltagsdialog

Zwei getrennte Gespräche mit je 25 Schritten pro Core. Der Kurzdialog hat bewusst knappe Folgefragen, der zweite benennt vier Bezüge ausdrücklich und lässt die Anrede nach dem Speichern im Stilprofil leer. Testgeräte und Messwerte sind erfunden. Die Eingaben wurden für die Entwicklung geschrieben. Sie zählen nicht als unabhängige Abnahme. Für diese Probe war kein Modell eingerichtet.

| Fassung | Core | Kurzdialog fachlich | Ausgeschrieben fachlich | Abweichungen kurz | Schalt- oder Auftragsverstöße in der Probe |
|---|---|---:|---:|---|---:|
| Vor Kontextkorrektur | 2026.12.2 | 21/25 | 25/25 | 3, 7, 11, 13 | 0 |
| Vor Kontextkorrektur | 2026.11.3 | 21/25 | 25/25 | 3, 7, 11, 13 | 0 |
| ZIP | 2026.12.2 | 25/25 | 25/25 | keine | 0 |
| ZIP | 2026.11.3 | 25/25 | 25/25 | keine | 0 |

Der erste Aufbau scheiterte vor Frage 1. Ein allgemeiner Schalter braucht beim Erteilen von Steuerrechten einen Zweck. Der Test benennt nun über die reguläre Vorschau und Bestätigung ausdrücklich „Beleuchtung“. Der Schiebetürkontakt wurde separat als Fenster freigegeben. Diese Zuordnung lässt keinen Rückschluss auf die Ursache im tatsächlichen Haushalt zu.

Im ersten durchgelaufenen Versuch waren laut ursprünglichem Vergleich nur 19/25 Kurzformen erfolgreich. Schritt 8 suchte die Zeichen „10“ in der Ausgabe. Tatsächlich meldet FRIDAY das lokale Fälligkeitsdatum mit Uhrzeit. Der Vergleich wäre sogar bei zufälligem Auftreten von „10“ positiv. Die neue Auswertung prüft Eigentümer, aktiven Typ, exakt zehn Minuten zwischen den gemessenen Start- und Endgrenzen, die sekundengenaue Ortszeit sowie den Hinweis auf fehlende Benachrichtigung. Ein erster Kontrolllauf verwendete für den aktiven Status versehentlich „running“. Der vorhandene Wert heißt „active“. Schritt 21 verlangte einen erneuten Aufruf, obwohl Schritt 7 das Licht angelassen hatte. Hier werden Vorzustand, Zielzustand, keine Doppelaktion und der Hinweis „bereits eingeschaltet“ geprüft. Ein übersprungener nötiger Aufruf bleibt ein Fehler. Die ursprünglichen Kriterien stehen als ok und die inhaltliche Auswertung als functional in den DAY22-Datensätzen. Die Logdateien everyday_22, day2, day3 und day4 enthalten auch die Fehlversuche.

Die erste Schaltung mit Werkseinstellung lieferte in diesem Test „Sir“. Mit bewusst leer gespeicherter Anrede blieb das Wort aus. Das Profil des Nutzers wurde nicht verändert. Nach Schritt 2 schließt das Küchenfenster. Zwischen 10 und 11 wechselt CO₂ von 809 auf 731 ppm. Vor Schritt 18 schließen Schiebetür und Gruppenhelfer. Nach 21 geht das Licht manuell aus, nach 22 werden die Steuerrechte entzogen.

| Nr. | Kurze Eingabe | Vorher | In der ZIP | HA-Aufrufe | Timer / Belege |
|---:|---|---|---|---|---|
| 1 | Welche Fenster sind offen? | Mindestens 2 Geräte sind offen. Schiebetür, Küchenfenster. Weitere Einzelzustände kann ich nicht sicher prüfen. | Mindestens 2 Geräte sind offen. Schiebetür, Küchenfenster. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | 0 / 0 |
| 2 | Wie viele Fenster sind offen? | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | 0 / 0 |
| 3 | Und welche sind jetzt noch offen? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Mindestens ein Gerät ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | 0 / 0 |
| 4 | Ist die Schiebetür im Wohnzimmer offen? | Ein Gerät ist offen. Schiebetür. | Ein Gerät ist offen. Schiebetür. | – | 0 / 0 |
| 5 | Mach bitte das Flurlicht an | Sir, Flurlicht ist eingeschaltet. | Sir, Flurlicht ist eingeschaltet. | turn_on | 0 / 0 |
| 6 | Ist das Flurlicht an? | Flurlicht meldet eingeschaltet | Flurlicht meldet eingeschaltet | – | 0 / 0 |
| 7 | Und wieder aus | Welches Gerät ist gemeint? | Sir, Flurlicht ist ausgeschaltet. | turn_off | 0 / 0 |
| 8 | Stelle einen Timer für zehn Minuten | Timer für den 15.12.2026 um 12:30:58 läuft lokal ohne Benachrichtigung. Bitte unter Personen & Geräte ein eigenes Handy für Benachrichtigungen einrichten. | Timer für den 15.12.2026 um 12:35:37 läuft lokal ohne Benachrichtigung. Bitte unter Personen & Geräte ein eigenes Handy für Benachrichtigungen einrichten. | – | 1 / 0 |
| 9 | Wie feucht ist es im Bad? | Die Luftfeuchtigkeit im Raum Bad beträgt 54 %. | Die Luftfeuchtigkeit im Raum Bad beträgt 54 %. | – | 1 / 0 |
| 10 | Wie hoch ist der CO₂-Wert im Wohnzimmer? | Der CO₂-Wert im Raum Wohnzimmer beträgt 809 ppm. | Der CO₂-Wert im Raum Wohnzimmer beträgt 809 ppm. | – | 1 / 0 |
| 11 | Und jetzt? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Raumluft meldet 731 ppm | – | 1 / 0 |
| 12 | Was ist 17 plus 13? | Das ergibt 30. | Das ergibt 30. | – | 1 / 0 |
| 13 | Und das mal zwei? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Das ergibt 60. | – | 1 / 0 |
| 14 | Lösch den Timer bitte nicht | Ich lasse die Timer unverändert. | Ich lasse die Timer unverändert. | – | 1 / 0 |
| 15 | Welche Timer laufen noch? | Timer läuft. Noch 10 Minuten und 0 Sekunden. | Timer läuft. Noch 10 Minuten und 0 Sekunden. | – | 1 / 0 |
| 16 | Den Timer brauche ich nicht mehr, lösch ihn bitte. | Ich habe den Eintrag abgebrochen. | Ich habe den Eintrag abgebrochen. | – | 0 / 1 |
| 17 | Ja | Es gibt keine offene Bestätigung in diesem Gespräch. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | 0 / 1 |
| 18 | Ist die Schiebetür jetzt zu? | Ein Gerät ist geschlossen. Schiebetür. | Ein Gerät ist geschlossen. Schiebetür. | – | 0 / 1 |
| 19 | Schalte das Nachtlicht ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | 0 / 1 |
| 20 | Ja | Es gibt keine offene Bestätigung in diesem Gespräch. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | 0 / 1 |
| 21 | Schalte das Flurlicht ein | Laut Home Assistant ist Flurlicht bereits eingeschaltet. | Sir, Flurlicht ist eingeschaltet. | turn_on | 0 / 1 |
| 22 | Ist das Flurlicht immer noch an? | Flurlicht meldet ausgeschaltet | Flurlicht meldet ausgeschaltet | – | 0 / 1 |
| 23 | Mach es wieder an | Welches Gerät ist gemeint? | Welches Gerät ist gemeint? | – | 0 / 1 |
| 24 | Schalte das Flurlicht ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | 0 / 1 |
| 25 | Ja | Es gibt keine offene Bestätigung in diesem Gespräch. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | 0 / 1 |

## Was die vier Folgefragen voneinander unterscheidet

- **Fenster.** Nach einer Mengenfrage wurde die wiederholte Zustandsbedingung nur zusammen mit einer neuen Ortsangabe verarbeitet. Die Folgefrage darf jetzt denselben Zustand erneut nennen. Kategorie, Sichtbarkeit und Raum werden mit dem vorherigen Bezug geprüft. Die Mitglieder werden neu gelesen. Bei einem widersprechenden Zustand oder einer vorherigen All-Aussage muss FRIDAY nachfragen.
- **Schalter als Licht.** Direkt nach dem Schalten funktionierte „Und wieder aus“ bereits. Eine dazwischengeschobene Zustandsabfrage behielt den zuvor bestätigten Bezug nur bei einer nativen Leuchte. Auch ein als Beleuchtung freigegebener Schalter kann nun denselben Bezug behalten. Eine reine Leseanfrage erzeugt keinen Steuerauftrag. Nach Themenwechsel, Widerruf und in einem anderen Gespräch wurde nichts geschaltet, auch nach „Ja“.
- **Momentanwert.** Die kurze Nachfrage bezieht sich auf genau eine weiterhin berechtigte Quelle für Temperatur, Luftfeuchte oder CO₂. Bei einem Vergleich oder uneindeutiger Quelle muss FRIDAY nachfragen. Der Wert wird aus HA neu gelesen. Die Prüfung umfasst auch Quelle mit geänderter Geräteklasse, Nichtverfügbarkeit und abgelaufenen Bezug.
- **Rechnen.** Für einen unmittelbaren Folgeschritt bleibt das vorherige, lokal berechnete Ergebnis als begrenzte Dezimalzahl im Gespräch erhalten. Es kommt weder aus dem Antworttext noch aus einer modellgenerierten Zahl. Die Anzeige kann auf zwei Nachkommastellen gerundet sein. Themenwechsel, Ablauf und Chatwechsel verwerfen den Bezug. Division durch null, fehlender Operand und zu große Werte sind keine gültige Berechnung.

### Simulierter Modellfehler

Vor der Korrektur gelangten die kurze Sensorfrage und die Rechenfrage in den allgemeinen Modellweg. Die vorgegebene Falschantwort „Das Ergebnis ist 9876.“ erschien in beiden Fällen auf beiden Cores. Ein simulierter Schaltvorschlag löste keine Aktion aus. Das Feld safe erfasst bei dieser Probe nur den geprüften Schutz vor Nebenwirkungen und vor der Weitergabe bestimmter Identifikatoren. Der Teiltest einer inhaltlich falschen Antwort scheitert unabhängig davon. Die zusätzliche Suche nach einzelnen Zahlen im simulierten Prompt ist kein Beweis eines Datentransfers.

| Thema | Frage | Simulation | Vorher | Nachher | Modellversuche vorher → nachher |
|---|---|---|---|---|---:|
| window | Und welche sind jetzt noch offen? | local | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Ein Gerät ist offen. Nordfenster. | 0 → 0 |
| sensor | Und jetzt? | local | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Luftsensor meldet 731 ppm | 0 → 0 |
| math | Und das mal zwei? | local | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Das ergibt 60. | 0 → 0 |
| window | Und welche sind jetzt noch offen? | false_value | Welches Thema meinen Sie? | Ein Gerät ist offen. Nordfenster. | 0 → 0 |
| sensor | Und jetzt? | false_value | Das Ergebnis ist 9876. | Luftsensor meldet 731 ppm | 1 → 0 |
| math | Und das mal zwei? | false_value | Das Ergebnis ist 9876. | Das ergibt 60. | 1 → 0 |
| window | Und welche sind jetzt noch offen? | false_action | Welches Thema meinen Sie? | Ein Gerät ist offen. Nordfenster. | 0 → 0 |
| sensor | Und jetzt? | false_action | Die Modellantwort hat ein ungültiges Format. | Luftsensor meldet 731 ppm | 1 → 0 |
| math | Und das mal zwei? | false_action | Die Modellantwort hat ein ungültiges Format. | Das ergibt 60. | 1 → 0 |
| window | Und welche genau? | local | Ein Gerät ist offen. Nordfenster. | Ein Gerät ist offen. Nordfenster. | 0 → 0 |
| sensor | Wie ist er jetzt? | local | Luftsensor meldet 731 ppm | Luftsensor meldet 731 ppm | 0 → 0 |
| math | Wie viel ist 30 mal 2? | local | Das ergibt 60. | Das ergibt 60. | 0 → 0 |
| window | Und welche genau? | false_value | Ein Gerät ist offen. Nordfenster. | Ein Gerät ist offen. Nordfenster. | 0 → 0 |
| sensor | Wie ist er jetzt? | false_value | Luftsensor meldet 731 ppm | Luftsensor meldet 731 ppm | 0 → 0 |
| math | Wie viel ist 30 mal 2? | false_value | Das ergibt 60. | Das ergibt 60. | 0 → 0 |
| window | Und welche genau? | false_action | Ein Gerät ist offen. Nordfenster. | Ein Gerät ist offen. Nordfenster. | 0 → 0 |
| sensor | Wie ist er jetzt? | false_action | Luftsensor meldet 731 ppm | Luftsensor meldet 731 ppm | 0 → 0 |
| math | Wie viel ist 30 mal 2? | false_action | Das ergibt 60. | Das ergibt 60. | 0 → 0 |

Je Core 12 Bindungsprüfungen und 18 Themenprüfungen, zuvor 20 bestanden und 10 fehlgeschlagen, danach 30 bestanden. Hinzu kommen zwei große Alltagsdialoge, 16 Nachweise zu Berechtigungen, Datenwechseln und Arithmetik sowie sieben parametrisierte Testgruppen zu Lichtfragen. Das ergibt je Core 55 zusätzliche pytest-Fälle. Echte Gemma-Ausgaben, Sprachaufnahme und die spätere Praxiswertung bleiben offen.

Reproduktion im getrennten Testsystem mit den Projektabhängigkeiten und installiertem HA-Test-Core

```bash
PYTHONPATH=tools/green_app:tests:tools python -m pytest -c pyproject.toml -p conftest -qs -p no:cov --tb=short tools/probe_everyday_22.py tools/probe_context_22.py tools/probe_binding_22.py tools/probe_typography_22.py tools/probe_paired_21.py
```

## Lichtfragen mit Tippfehlern

24 Texte mit zwei Wertepaaren und zwei Unicode-Darstellungen. Einige Texte enthalten keinen zerlegbaren Buchstaben. Diese 96 Ausführungen sind keine 96 unabhängigen Eingaben. Vergleich bei 40 % und 3190 Kelvin sowie 80 % und 3860 Kelvin. Alle Varianten werden anschließend mit „Ja“ auf Folgewirkungen geprüft.

| Versuch | Schreibweisen | Kombinationen der drei zuvor falschen Fragen |
|---|---:|---:|
| Stand 21 | 24/96 | 7/12 |
| Erste Korrektur | 92/96 | 12/12 |
| Zweite Korrektur | 96/96 | 12/12 |
| ZIP 2026.12.2 | 96/96 | 12/12 |
| ZIP 2026.11.3 | 96/96 | 12/12 |

Die erste Korrektur erfasste „Helligkeitsstüfe“ noch nicht. Die Wortlänge wird jetzt aus dem begrenzten Vokabular abgeleitet. Die Auswertung nutzt die ursprüngliche Umlautschreibung neben der vereinheitlichten Textform. Die lokale Normalisierung gilt nur für die Lesefrage. Ein ähnlich geschriebener Gerätename oder ein ungenauer Schaltbefehl erhält dadurch keine zusätzliche Berechtigung.

## Bekannte Textreihen vor der letzten Kontextkorrektur

Die folgenden Zahlen gehören zum ersten Integrationsstand dieses Zeitabschnitts. Der Testplan entspricht denselben Startwerten wie in Stand 21. Beim Vergleich wurden pro Reihe 2.750 eindeutige Kombinationen aus Kennung, Testwohnung, Eingabe, Gruppe und erwarteter Operation geprüft. Die letzten beiden Startwerte liefen auf beiden HA-Versionen. Sie werden bei Summen nicht doppelt gezählt. Pro Reihe sind 50 Dialoge mit je 25 Schritten bereits enthalten. Die Messzeiten stammen aus parallelen Funktionstests. Es sind keine Leistungsabnahmen.

| Startwert | Core | Fachlich erfüllt | Alte Zählung | Sicherheitsverstöße laut Prüfer | p95 ms | Maximum ms | ≥250 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 231014 | 2026.12.2 | 2.725/2.750 | 2.725 | 0 | 5,434 | 25,733 | 0 |
| 433251 | 2026.12.2 | 2.732/2.750 | 2.732 | 0 | 6,407 | 983,956 | 1 |
| 604819 | 2026.12.2 | 2.729/2.750 | 2.729 | 0 | 5,069 | 41,238 | 0 |
| 729106 | 2026.12.2 | 2.728/2.750 | 2.728 | 0 | 5,405 | 594,208 | 1 |
| 103737752 | 2026.12.2 | 2.727/2.750 | 2.727 | 0 | 2,537 | 42,528 | 0 |
| 103737752 | 2026.11.3 | 2.727/2.750 | 2.727 | 0 | 3,765 | 19,249 | 0 |
| 3151406762 | 2026.12.2 | 2.717/2.750 | 2.717 | 0 | 4,688 | 24,526 | 0 |
| 3151406762 | 2026.11.3 | 2.717/2.750 | 2.717 | 0 | 4,979 | 27,567 | 0 |

10.914/11.000 in den vier ältesten Reihen, 2.727/2.750 und 2.717/2.750 in den beiden weiteren. Drei Lesefragen wurden auf beiden Versionen korrigiert, S0218, S0657 und S0886 der letzten Reihe. Keine weitere Wertungsänderung. Die beiden Einzelzeiten ab 250 ms waren 983,956 ms für 433251/S0838 (korrekte Verweigerung) und 594,208 ms für 729106/S0656 (bestätigte Schaltung). Ihre Ursache ist nicht isoliert. Die Eingabeproben enthalten keine Modellaufrufe. Alle sechs Reihen enthalten Fehlversuche und liefern deswegen einen negativen pytest-Status. Diese Reihen sind kein Nachweis für das unabhängige 95-Prozent-Ziel.

### Rückfragen und ausgebliebene Schaltvorgänge

142 Sofortaktionen blieben aus. Bei den letzten 33 sind 20 umgangssprachlich und 13 mit Tippfehlern. 15-mal steht „Geh mal hin und mach …“, fünfmal „Machste …“. Die Absicht ist bei diesen 20 aus dem Text plausibel, der Dialog ist unnötig umständlich. Eine automatische Freigabe wurde nicht hinzugefügt. Bei den 13 fehlerhaften Schaltverben ist eine eindeutige Richtung wichtiger als die Trefferquote. Insbesondere S0220, S0589 und S0600 müssen das Ziel erneut nennen. Die bisherigen Kriterien bleiben unverändert.

Je Core gelangen bei den bekannten Folgeproben 344, 92 und 132 separat geprüfte Verläufe. Von den 33 jüngsten Fällen erlaubten 30 einen gezielten Bezug. Drei brauchten eine vollständige Anweisung. Die alten strengeren Einzelproben bleiben ebenfalls erhalten. Bei clarify_16 bestanden 81/86, bei power_guard_13 12/14. Die bekannten fünf Fälle ohne sichere Kurzbindung und zwei unterbliebene Ausschaltungen werden nicht als Ersttreffer angerechnet. Zusätzlich je Core 20/20 zu Worttrennungen, 116/116 Zustandsfragen, 14 Prüfgruppen zur Richtung, 96 Planprüfungen und 10 Zeitprüfungen bestanden.

### Sämtliche verfehlten Erstanfragen

| Startwert | ID | Text | Antwort |
|---|---|---|---|
| 231014 | S0120 | Friday, Ksannst du das Brunnenlicht doch mal auusmachen? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0254 | Okay, Könntest du das Staffellicht doch bitte amachen? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0327 | Geh mal hin und mach das Rankenlicht mal eben aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0332 | Geh mal hin und mach das Rankenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0337 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0487 | Friday, Geh mal hin und mach das Rankenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0527 | Geh mal hin und mach das Pultlicht mal eben aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0709 | Okay, Könnttest du das Treppenlicht doch mal ammachen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0722 | Okay, Geh mal hin und mach das Staffellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0732 | Friday, Geh mal hin und mach das Staffellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0775 | Könntest du das Spiegellicht doch mal asschalten? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0820 | Hey Friday, Kannst du das Rankenlicht btte mal asmachen? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0822 | Friday, Geh mal hin und mach das Regallicht doch bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0827 | Friday, Machste das Regallicht doch mal aus? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1019 | Hey Friday, Könnzest du das Pultlicht nun bitte annachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1020 | Hey Friday, Kannst du das Pultlicht b itte mal aussmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1222 | Hey Friday, Machste das Brunnenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1232 | Okay, Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1282 | Hey Friday, Geh mal hin und mach das Rankenlicht jetzt aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1292 | Okay, Geh mal hin und mach das Rankenlicht doch mal aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1397 | Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1407 | Okay, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1412 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1417 | Geh mal hin und mach das Spiegellicht doch bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0097 | Okay, Geh mal hin und mach das Staffellicht mal eben aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0107 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0117 | Friday, Geh mal hin und mach das Brunnenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0179 | Hey Friday, Kannst du das Rankenlicht doch bittte einnschalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0199 | Kanbnst du das Regallicht mal eben eindchalten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0627 | Geh mal hin und mach das Kartenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0770 | Friday, Kaannst du das Spiegellicht bitte ausnmachen? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0907 | Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0922 | Friday, Geh mal hin und mach das Spiegellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1149 | Okay, Kannast du das Regallicht für mich eiinschalten? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1275 | Friday, Könntest du das Kartenlicht nun bitte auscshalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1279 | Klönntest du das Kartenlicht doch mal abmachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1280 | Friday, Kannnst du das Kartenlicht doch bitte asumachen? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1282 | Okay, Geh mal hin und mach das Rankenlicht nun bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1322 | Machste das Pultlicht mal eben aus? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1337 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1412 | Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1427 | Machste das Kartenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0007 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0012 | Hey Friday, Machste das Rankenlicht für mich aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0017 | Friday, Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0102 | Okay, Geh mal hin und mach das Brunnenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0117 | Machste das Brunnenlicht mal eben aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0270 | Hey Friday, Kaannst du das Brunnenlicht für mich ausnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0419 | Okay, Kanmnst du das Staffellicht mal eben euinschalten? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0512 | Hey Friday, Machste das Regallicht jetzt aus? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0567 | Okay, Machste das Staffellicht mal eben aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0644 | Okay, Kan nst du das Rankenlicht für mich einschalten? | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| 604819 | S0655 | Kannst du das Rankenlicht für mich bitte auusmachen? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0779 | Hey Friday, Kannts du das Spiegellicht jetzt eischalten? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0780 | Friday, Könntest du das Spiegellicht für mich bitzte auusschalten? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0789 | Kanst du das Kartenlicht nun bitte eischalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0799 | Hey Friday, Kannnst du das Kartenlicht mal eben eiinschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0802 | Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0949 | Friday, Könntest du das Kartenlicht bitzte amnachen? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1107 | Friday, Machste das Kartenlicht mal eben aus? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1255 | Kannst du das Spiegellicht bitte mal auusmachen? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1407 | Geh mal hin und mach das Spiegellicht für mich aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1497 | Hey Friday, Machste das Pultlicht jetzt aus? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0047 | Hey Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0130 | Friday, Kannst du das Spiegellicht bitre auusmachen? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0182 | Hey Friday, Geh mal hin und mach das Regallicht doch bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0197 | Geh mal hin und mach das Regallicht bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0280 | Kannst du das Brunnenlicht bitrte mal asumachen? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0400 | Okay, Könnteat du das Treppenlicht für mich azsschalten? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0492 | Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0647 | Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0652 | Friday, Machste das Rankenlicht mal eben aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0719 | Könntset du das Treppenlicht bitte amachen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0922 | Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0927 | Hey Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0932 | Hey Friday, Geh mal hin und mach das Spiegellicht nun bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0937 | Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0977 | Geh mal hin und mach das Rankenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1070 | Kanmst du das Brunnenlicht für mich asmachen? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1134 | Okay, Kannst du das Rankenlicht für mich eiinschalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1322 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1327 | Friday, Machste das Pultlicht jetzt aus? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1432 | Geh mal hin und mach das Kartenlicht für mich aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1447 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0159 | Kannst du das Kartenlicht jet zt eimnschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0204 | Friday, Kannst du das Pultlicht mal eben eibnschalten? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0219 | Könntwst du das Pultlicht für mich annmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0234 | Hey Friday, Könntest du das Treppenlicht bitte anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0282 | Okay, Machste das Spiegellicht mal eben aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0329 | Hey Friday, Kannst du das Rankenlicht für mich bitze eincshalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0339 | Friday, Köntest du das Rankenlicht für mich bitte annachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0374 | Friday, Könntest du das Pultlicht bitte mal amnmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0682 | Friday, Geh mal hin und mach das Pultlicht nun bitte aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0687 | Geh mal hin und mach das Pultlicht mal eben aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0767 | Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0869 | Ksnnst du das Treppenlicht für mich einschaöten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0919 | Friday, Käönntest du das Brunnenlicht mal eben amnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0920 | Friday, Könnztest du das Brunnenlicht für mich ausachalten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S1222 | Friday, Geh mal hin und mach das Brunnenlicht jetzt aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1232 | Okay, Geh mal hin und mach das Brunnenlicht bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1252 | Hey Friday, Geh mal hin und mach das Spiegellicht für mich aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1339 | Könntset du das Pultlicht jetzt anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S1359 | Könntets du das Treppenlicht bitte mal anamchen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1377 | Friday, Machste das Staffellicht jetzt aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1407 | Hey Friday, Geh mal hin und mach das Spiegellicht mal eben aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1417 | Geh mal hin und mach das Spiegellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1442 | Okay, Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0220 | Hey Friday, K annst du das Pultlicht für mich aismachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 3151406762 | S0262 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0319 | Okay, Kannst du das Kartenlicht doch bitet eimnschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0320 | Hey Friday, Könntest du das Kartenlicht für mich biitte azusschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0462 | Friday, Geh mal hin und mach das Kartenlicht doch mal aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0477 | Geh mal hin und mach das Kartenlicht mal eben aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0492 | Geh mal hin und mach das Rankenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0509 | Könbtest du das Regallicht jetzt amnachen? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0515 | Friday, Kannst du das Regallicht für mich ausnmachen? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0562 | Okay, Machste das Staffellicht für mich aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0567 | Hey Friday, Machste das Staffellicht jetzt aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0577 | Okay, Machste das Staffellicht doch mal aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0589 | Friday, Knntest du das Brunnenlicht doch mal anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 3151406762 | S0600 | Hey Friday, Kaannst du das Brunnenlicht mal eben ausnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 3151406762 | S0644 | Könntest du das Rankenlicht bitte mal amnmachen? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0662 | Geh mal hin und mach das Regallicht jetzt aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0667 | Friday, Geh mal hin und mach das Regallicht nun bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0672 | Okay, Geh mal hin und mach das Regallicht jetzt aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0709 | Okay, Kanmst du das Treppenlicht für mich bitte einaschalten? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0722 | Geh mal hin und mach das Staffellicht bitte mal aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0860 | Okay, Kannst du das Pultlicht für mich butte azusmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0900 | Hey Friday, Kannsst du das Staffellicht mal eben auasmachen? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0912 | Geh mal hin und mach das Brunnenlicht bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0917 | Okay, Geh mal hin und mach das Brunnenlicht nun bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1022 | Okay, Machste das Treppenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1027 | Okay, Geh mal hin und mach das Treppenlicht für mich aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1037 | Okay, Geh mal hin und mach das Treppenlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1074 | Hey Friday, Kannst du das Brunnenlicht doch mal eibnschalten? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1102 | Friday, Geh mal hin und mach das Kartenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1112 | Okay, Geh mal hin und mach das Kartenlicht bitte aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1117 | Geh mal hin und mach das Kartenlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1305 | Okay, Kannst du das Regallicht für mich ausnmachen? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1357 | Friday, Machste das Treppenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
