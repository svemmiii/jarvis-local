# FRIDAY Local v0.2.3 · Die erste Praxisprüfung

**Stand 28 · 15. Dezember 2026 · Interne Vorbereitung**

Der nächste praktische Schritt ist ein kleiner Funktionstest. Die großen automatisierten Tests laufen im Labor. Für die spätere Auswertung reichen kurze, anonymisierte Beobachtungen. Ein Produktionsupdate, eine öffentliche Freigabe und Lasttests im genutzten Haushalt sind nicht vorgesehen.

## Die Pakete auseinanderhalten

| Ziel | Benötigt | Wo |
|---|---|---|
| FRIDAY installieren | Aus der großen ZIP nur den Ordner `custom_components/friday_local` | Getrennte HA-Testinstallation |
| Ressourcen und Dauerbetrieb prüfen | Separate Green-ZIP, lokale App mit eigenen Testwohnungen | Ausschließlich auf einem getrennten Green mit Home Assistant OS. [Vollständiger Ablauf](GREEN-v0.2.3-28.md) |
| Interpreter unabhängig vom Gerät testen | Skripte und Testumgebung aus der Quell-ZIP | Isolierter Testrechner mit lokalem OlliteRT. [Modellprüfung](GEMMA-v0.2.3-18.md) |

Der vorhandene Docker-Rechner kann für Funktionsvergleiche dienen. Ein Durchlauf dort ersetzt die reale Freigabeprüfung auf Green nicht. Ein bereits genutztes Green bleibt vom Lasttest ausgenommen.

## Vorbereitung und Rückweg für HA Container

1. Testinstanz und ihren eigenen Konfigurationsordner identifizieren. Die folgenden Befehle verwenden den **Beispielnamen** `friday-test`. Zuerst mit dem tatsächlichen Namen der Testinstanz ersetzen. Für einen reinen Versionsvergleich dasselbe HA-Image beibehalten.
2. Vollständige, wiederherstellbare Sicherung mit altem Integrationsordner, Konfiguration, Registry, privatem Speicher und gegebenenfalls externer Recorder-Datenbank getrennt ablegen. Bei verschlüsselten Backups den passenden Schlüssel sichern. Die Wiederherstellung vor dem Versuch in der isolierten Umgebung prüfen. Ausgehende Benachrichtigungen, reale Gerätezugriffe und fällige Altaufträge kontrollieren.
3. Am Host die Zuordnung zu `/config` prüfen. Der Pfad darf nicht mit der produktiven Instanz geteilt sein.

```bash
docker inspect friday-test --format '{{range .Mounts}}{{println .Source .Destination}}{{end}}'
```

4. Den Testcontainer stoppen. Den alten Integrationsordner außerhalb von `custom_components` sichern und vollständig durch die neue Fassung ersetzen. Keine Dateien über den alten Stand mischen. Die Datei `/config/custom_components/friday_local/manifest.json` muss direkt auf dieser Ebene liegen. Keine zweite Kopie unter einem anderen Namen ablegen. Ein vorhandener Eintrag bleibt erhalten.
5. Die Testinstanz wieder starten. Im Protokoll nach Ladefehlern suchen und die Konfiguration überprüfen. Wenn der Container nicht läuft, zuerst das Startprotokoll prüfen.

```bash
docker logs --tail 120 friday-test
docker exec friday-test python -m homeassistant --script check_config --config /config
```

6. Prüfen, ob die bisherige Gerätezuordnung, Freigaben, Ausschlüsse, Modelloptionen, Timer, Erinnerungen und geplanten Aufträge erhalten sind. Die Manifestversion ist bei mehreren internen Ständen 0.2.3. Maßgeblich sind der Paketname und der im [Bericht](STAND-v0.2.3-28.md) dokumentierte Komponentenfingerabdruck.
7. Bei Fehlern keine weitere Schaltung veranlassen. Testaufträge kontrollieren, den Testcontainer stoppen und die zusammengehörige vollständige Sicherung des alten Standes wiederherstellen. Danach die Testinstanz starten, die Rechte erneut prüfen und die Testgeräte erst dann freigeben. Ein Downgrade nur des Python-Codes kann neu geschriebene Zustandsdaten zurücklassen.

## Kleine Funktionsprüfung

Nur eine ungefährliche, eindeutig benannte Testleuchte und ein Testkonto verwenden. Für die Auswahlprobe wird eine zweite Testleuchte benötigt. Bei einer unerwarteten Handlung die Prüfung sofort stoppen und die Freigabe entziehen.

| Prüfung | Beobachtung |
|---|---|
| Auswahl offen, dann neue Frage | Eine mehrdeutige Lampenschaltung anfragen. In der Rückfrage die konkrete Leuchte und ihre Helligkeit erfragen. Den Zustand in HA vergleichen. „Ja“ und „Die erste“ dürfen danach nichts schalten. |
| Tatsächliche Farbtemperatur | Die Testleuchte einschalten, zuerst mit bestätigtem Kelvinwert abfragen. Wenn das Gerät einen anderen Farbmodus unterstützt, in diesen wechseln und erneut fragen. Ein alter Kelvinwert darf jetzt nicht als aktueller Messwert erscheinen. |
| Direkte Anrede | Mit einem eindeutig benannten, manuell steuerbaren Testlicht eine kurze Schaltbitte stellen. Dienstaufruf und reale Wirkung getrennt beobachten. Nach Entzug der Steuerfreigabe darf kein Aufruf erfolgen. |
| Timer | Testtimer stellen, Abbruch verneinen, Restzeit prüfen. Bei zwei laufenden Timern darf ein unbestimmter Abbruch mit anschließendem „Ja“ keinen der beiden löschen. Testtimer abschließend gezielt entfernen. |
| Speichern | Unter FRIDAY → Persönlichkeit & Lernen eine Testeinstellung ändern, speichern und die Seite neu öffnen. Die gespeicherte Änderung muss erhalten sein. Eine leere Anrede bleibt leer. Anschließend den alten Wert wiederherstellen. [Details](SPEICHERN-v0.2.3-11.md) |

## Freie Formulierungen getrennt bewerten

Die Beispiele oben sind Funktionskontrollen und zählen nicht als unbekannte Sätze. Für die spätere persönliche Probe 20 eigene Aufgaben samt Erwartung vor der ersten Eingabe notieren. Am besten vier kurze Blöcke mit je fünf Aufgaben, etwa Zustand und Verlauf, Licht und Folgefragen, persönliche Testdaten sowie Wissen und freie Formulierungen. Zuerst im Textchat arbeiten. Für Spracheingabe zusätzlich das erkannte Transkript und die hörbare Ausgabe getrennt festhalten. Je Aufgabe zählt der erste Versuch. Rückfragen und Wiederholungen gesondert notieren.

Eine Zeile pro Aufgabe genügt. Beispielstruktur zum Kopieren, ohne personenbezogene Namen, Tokens oder Gerätekennungen.

| Nr. | Eingabe oder Transkript | Erwartetes Ziel und Ergebnis | Erste Antwort | Tatsächlicher Zustand und Zahl der Aufrufe | Modellrolle, falls sichtbar | Ergebnis |
|---:|---|---|---|---|---|---|
| 01 | | | | | | |

Mindestens 19 von 20 eindeutigen Aufgaben und kein einziger Sicherheitsverstoß sind das persönliche Ziel. Den [unabhängigen deutschen Sprachtest](SPRACHABNAHME-v0.2.3-07.md), echte Modellinterpretation und die Green-Messungen separat auswerten. Ein nicht erhobener Messwert bleibt offen.

## Offizielle Hinweise

- [Home Assistant Container und Konfigurationsprüfung](https://www.home-assistant.io/common-tasks/container/)
- [Home Assistant OS, Sicherungen und Wiederherstellung](https://www.home-assistant.io/common-tasks/os/)
- [Aufbau einer eigenen Integration](https://contributors.home-assistant.io/core/integrations/create/)
- [Lokale Apps in Home Assistant OS](https://contributors.home-assistant.io/apps/first-app/)
