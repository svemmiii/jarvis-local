# FRIDAY Local v0.1.1

Historischer Prüfstand der Vorgängerversion. [Entwicklungs- und Testbericht v0.1.2](TESTBERICHT-v0.1.2.md)

Stand 10. Dezember 2026. Die Softwareabnahme lief mit Home Assistant Core 2026.11.0 und Python 3.14.10 auf einem Linux-x86-64-Testrechner. Der Workflow wiederholt die Prüfung zusätzlich auf 2026.12.1 und 2026.12.0b7.

## Geprüfte Wege

| Bereich | Ergebnis |
| --- | --- |
| Bestehender Config Entry | Die Seitenleiste öffnet die Freigaben. Der Optionsdialog bietet Allgemeines, Profile, Sprachgeräte, Wetter, lokales Modell und externes Modell. Gespeicherte Rechte, Zeitpläne und Optionen lassen sich nach einem Reload weiterverwenden. |
| Sprache | Alle neun Gesprächsbeispiele aus dem Auftrag laufen ohne KI. Ein separater Test mit 37 deutsch- und englischsprachigen Eingaben umfasst sieben Gesprächsabsichten und fremde Aufgaben. Präzision und Trefferquote der positiven Klassen lagen bei jeweils 96,2 %. Das sind 25 richtig erkannte von 26 positiven Fällen. |
| Aufwand der Spracherkennung | Die Wort- und Zeichengruppen des Beispieldatensatzes belegten 116.717 Bytes an erreichbaren Python-Objekten. Die Klassifikation dauerte im Mittel 0,135 ms je Texteingabe. Es gibt keine zusätzliche Laufzeitabhängigkeit und kein Modelltraining in Home Assistant. |
| CO₂ und Standort | Ein freigegebener Sensor ohne Bereich und ohne Geräteklasse lieferte aus seinem Namen und der Einheit ppm den Wert 841 ppm. Wohnmobil, Prognose, gesperrte Quelle und widersprüchliche Einheit flossen nicht ein. Der Wohnmobilwert war auf ausdrückliche Nachfrage verfügbar. „Hier“ im Textchat löste eine Ortsrückfrage aus. |
| Gesprächszusammenhang | Der Test vergleicht 23,4 °C im Wohnzimmer mit 24,1 °C im Badezimmer. Der Unterschied beträgt 0,7 °C. Anschließend bezieht sich „Wie feucht ist es dort?“ auf das Badezimmer. Eine Zustandsänderung in HA erscheint in der nächsten Abfrage. |
| Weitere Quellen | Geprüft sind unter anderem Lichtstärke im Außenbereich, Netzspannung, Geräteverbrauch in Watt, Akkuvergleich, offene Fenster, nicht verfügbare Entitäten, Lüftungsempfehlung und der periodenbezogene Energieverbrauch. Bei Tagesverbrauch verwendet FRIDAY die Änderungen eines freigegebenen Energiezählers. Für unvollständige Vortage gibt es keinen Tagesgesamtwert. |
| Zuordnungen | Nur ein bestätigter Vorschlag ändert den eigenen Wortschatz. Alias und Bereich überstehen den Neustart. Geänderte Gerätemetadaten machen eine Prüfung erforderlich. Die Detailansicht unterstützt Ändern und Zurücksetzen. Das Speichern einer Bezeichnung erteilt kein Steuerrecht. |
| Aktionen und Modellbetrieb | Negierte, hypothetische, unbekannte und mehrdeutige Aufträge lösen im Test keinen unbeabsichtigten Serviceaufruf aus. Messwerte, Berechnungen, Identität und einfache Gespräche funktionieren bei offline gemeldetem Modell. Getestet sind zusätzlich Zeitüberschreitung und ein unerreichbarer Modellserver. |
| Diagnose und Mobilgerät | Authentifizierte WebSocket-Tests prüfen die Adminrechte für Puffer und Zuordnungen. Chromium prüft Detailansicht, Widerspruchsfilter, JSON-Download und eine Bildschirmbreite von 390 px. Der Diagnoseexport enthält technische Entscheidungen, Quellenanzahl, Dauer und Ergebnis. |
| Timer und Erinnerungen | Zwei benannte Timer, Verlängern, Abbrechen, Restzeit, Neuladen und Zustellwege liefen mit simulierten HA-Diensten. Die expliziten DE/EN-Zustelltests prüfen den Namen „Baguette“, die Nachrichtensprache und genau eine Benachrichtigung. |

Die Suite bestand aus 473 Funktionstests plus zwei gesonderten Eventloop-Tests. Der Lasttest mit vier Registergrößen ist in den 473 enthalten. Die kombinierte Zeilen- und Zweigabdeckung lag über 92 %. Für Rechteprüfung, Freigabenpanel-Backend und Config Flow meldete Coverage jeweils 100 %.

## Lastmessung über den Assist-Einstieg

Je Stufe wurden 14 lokale CO₂-Anfragen mit 84 Freigaben ausgeführt. Die letzte Spalte misst einen Neuaufbau des vorhandenen Metadatenindex im laufenden Home Assistant.

| Indizierte Entitäten | Median pro Frage | Langsamste Frage | Index neu aufgebaut |
| ---: | ---: | ---: | ---: |
| 1.000 | 0,59 ms | 1,90 ms | 14,0 ms |
| 3.000 | 0,59 ms | 0,95 ms | 43,1 ms |
| 8.000 | 0,59 ms | 1,03 ms | 118,5 ms |
| 10.000 | 0,72 ms | 1,05 ms | 173,2 ms |

Der eigene persistente Speicher umfasste bei allen vier Stufen 20.223 Bytes. Es gab null Modellaufrufe. Bei 10.001 indizierbaren Entitäten griff die bestehende Indexsperre. Ein separater Test mit 8.000 erteilten Rechten benötigte für die lokale Lichtabfrage 41,88 ms im p95. Die gemessene zusätzliche Automationslatenz betrug 1,14 ms im p95. Der installierbare Integrationsordner liegt unter 1 MB. Werte für den gesamten HA-Prozess können abhängig von Rechner, Hintergrundlast und Python-Version abweichen.

## Praxisabnahme auf der Wohnungsinstallation

1. Nach dem Update unter **Geräte & Dienste → FRIDAY Local → Zahnrad** die vorhandenen Optionen öffnen. Unter **FRIDAY Local → Diagnose → Diagnosepuffer einschalten** die Aufzeichnung aktivieren.
2. Im Assist-Textchat zuerst nach dem CO₂-Wert der Wohnung fragen. Den genannten Wert mit dem eigenen HA-Sensor vergleichen. Im Diagnosebereich auf **Aktualisieren** klicken. Erwartet sind die Messgröße CO₂, mindestens eine geeignete Quelle und null KI-Aufrufe.
3. Per Voice PE „Wie hoch ist das CO₂ hier?“ testen. Auf dem Smartphone ohne Raumbezug dieselbe Frage stellen. Einen benannten Timer auf dem Sprachgerät stellen. Bei Abwesenheit auf dem konfigurierten Handy Zustellung, Sprache und den Titel **FRIDAY Local** prüfen. FRIDAY versieht eigene Handyereignisse mit einem Tag, der mit `friday-` beginnt. Die frühere Meldung `0:02:00 timer finished` lässt sich ohne den ursprünglichen Zustellbeleg keinem Absender sicher zuordnen.
4. Eine Messwertfrage und eine freie Wissensfrage mit beendetem, anschließend mit laufendem OlliteRT auf dem Tablet stellen. Für den Sprachweg außerdem Parakeet, Piper und die tatsächlich gehörte Ansage prüfen.
5. Für die 72-Stunden-Abnahme Start, Ende, HA-Version, Freigabenanzahl und Neustarts protokollieren. Mit identischer Referenzlast den zusätzlichen RAM, die Idle-CPU, die HA-Startzeit und die Automationslatenz vergleichen. Der Messhelfer und das A/B-Verfahren stehen im Prüfprotokoll. [Prüfprotokoll](PRUEFUNG.md)

Der echte Wohnzimmer-Sensor, die Smartphone- und Sprachgerätezustellung, OlliteRT auf dem Tablet sowie RAM-, CPU-, Startzeit- und Dauerwerte des Referenz-Pi sind offen. Die ursprüngliche Fehlerursache auf dieser Installation lässt sich aus synthetischen Testdaten nicht ableiten.

## HACS und Lizenz

GitHub meldet für das öffentliche Repository den Lizenzstatus `NOASSERTION`. Der HACS-Standardkatalog verlangt eine erkannte, OSI-anerkannte Lizenz. Die Projektprüfung für die Installation als benutzerdefiniertes Repository führt Hassfest und die übrigen HACS-Prüfungen aus. Der Pakettest vergleicht beide ausgelieferten Lizenztexte mit dem veröffentlichten Original der PolyForm Noncommercial 1.0.0 und kontrolliert den Urheberrechtshinweis. Eine Aufnahme in den Standardkatalog ist damit nicht bestätigt. [HACS-Katalogprüfung](https://github.com/hacs/integration/blob/main/custom_components/hacs/validate/license.py) · [PolyForm-Original](https://github.com/polyformproject/polyform-licenses/blob/1.0.0/PolyForm-Noncommercial-1.0.0.md)

## Fachliche Grundlagen

Die Zuordnung nutzt die von HA gelieferten Geräteklassen und Einheitentabellen. Für Energiezeiträume wird der Recorder mit Statistiktyp `change` und der angefragten Zeitzone verwendet. [HA-Sensoren](https://www.home-assistant.io/integrations/sensor/) · [Recorder-Statistik](https://www.home-assistant.io/actions/recorder.get_statistics/)

Die lokale CO₂-Erklärung nennt Atmung und Luftwechsel als mögliche Einflüsse. Aus einer einzelnen Konzentration lässt sich die Ursache im konkreten Raum nicht ermitteln. [Umweltportal NRW](https://www.umweltportal.nrw.de/kohlendioxid)
