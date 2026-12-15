# FRIDAY Local v0.2.3 · Arbeitsstand 01

**13. Dezember 2026 · Interner Zwischenstand. Keine Freigabe für die Wohnung, Veröffentlichung oder v0.3.0.**

Die ersten frei formulierten Geräteanfragen erreichen den strukturierten Interpreter. Eindeutige Schaltungen, Timerrestzeit, Anwesenheit und die Suche nach bestätigten persönlichen Begriffen bleiben in den nachgestellten Fällen lokal. Die Tests verwenden synthetische Haushalte. Eine Aussage über die tatsächliche Sprachqualität von Gemma ist noch offen.

[Referenz und Sollfälle](BASIS-v0.2.3.md) · [Test-Pi, Docker und Rückweg](PI-DOCKER-v0.2.3-01.md) · [Neue Tests](../tests/test_v023_meaning.py)

## Befund und erster Eingriff

Ausgangspunkt ist [v0.2.2](https://github.com/svemmiii/jarvis-local/tree/v0.2.2). Alle 92 Einträge des privaten Exports wurden getrennt von den späteren Nachtests betrachtet. Die acht zeitlich zugehörigen Generierungen des lokalen Servers verwendeten das Antwortschema. Die Kontakte im Haushalt, Modellprotokolle, Chattexte und Gerätekennungen sind nicht Bestandteil der neuen Berichte oder Tests. In der alten Diagnose bedeutete die Einstellung `cold=false` bei automatischer Auswahl keine bestätigte Modellbereitschaft. Für die drei Anfragen 31, 51 und 74 meldete der Server `idle_unloaded`.

In einem eigenen Testhaushalt mit einer Lampe im Salon blieben bei zwei natürlichen Schaltwünschen in v0.2.2 beide Aufrufe aus. Drei freie Anfragen an dieselbe Lampe führten zu einer Messwertablehnung. Der Messrollenparser leitete aus einem Teil ihres Namens die Kategorie Fenster ab. Der Interpreter wurde kein einziges Mal aufgerufen. Der Messrollenparser berücksichtigt jetzt die Grenzen registrierter Gerätenamen. Die neue Modalform entfernt nur eine Partikel unmittelbar vor dem Verb und schützt registrierte Bezeichnungen. Eine vorangestellte Zielangabe mit Komma braucht eine vollständige Aufforderung.

Der Vertrag in `meaning.py` beschreibt 18 Absichtsfamilien. Im ersten Schritt nutzen lokale Geräteanfragen und Modellvorschläge gemeinsame Typen und die vorhandenen Gerätehandler. Weitere Fachbereiche werden noch angebunden. Wenn die alte Optionsliste leer bleibt, kann `interpreter.fallback` aus dem Originaltext auch ohne Kandidaten eine Bedeutung ermitteln. Die modellseitig erlaubte Teilmenge umfasst Zustand, einzelne aktuelle Eigenschaften, Schaltvorschlag, Restzeit, Anwesenheitsstatus, Gespräch, Erklärung und Klärung. Ein Suchhinweis muss wörtlich aus der Anfrage stammen. Es werden höchstens sechs lokale Referenzen gebunden. Der Interpreter erhält weder die vollständige Geräteliste noch Messwerte oder gespeicherte Notizen.

Der Router prüft die Modellantwort auf zulässige Felder, Operationen und Referenzen. Bei einem Schaltvorschlag muss auch die lokal erkannte Richtung passen. Die tatsächliche Aktion benötigt danach eine neue Bestätigung für genau dieses Ziel. Das vorhandene Verfahren prüft dabei Gültigkeitszeit, Identität, Freigaben und Zweck. Kontowechsel, Widerruf, Modellwechsel während der Inferenz und Stopp unterbrechen die geprüften Pfade. Aus einem Modelltext kann weder ein HA-Dienst noch ein Netzaufruf übernommen werden. Mengen, Zahlen und Einheiten werden in diesem ersten offenen Modellpfad noch abgewiesen. Die bisherige lokale Parameterverarbeitung bleibt erhalten.

## Ausgeführte Prüfungen

Debian 13, Linux x86-64, Python 3.14.10, HA 2026.12.2, temporäre Instanzen, simulierte Geräte und lokaler HTTP-Testserver. Komponentenfingerabdruck `238d6f6c54e5c8336076f8c9354a43c0bcf16a3d7031f5e6ed10e9b6f84075a4`.

| Prüfung | Ergebnis und Grenze |
|---|---|
| Unveränderte Referenz | 1.895 Fälle gesammelt, darunter drei getrennte Reaktionstests. Die Vorher-Probe protokollierte Fehler bewusst ohne Bestehenswertung. |
| Erste Funktionsgruppe | 104 Fälle einschließlich einer protokollierenden Probe. Die Probe wurde durch überprüfbare Erwartungen ersetzt. |
| Neue Tests | Erster Aufruf wegen ungültigem Cachepfad vor Tests abgebrochen. Anschließend 57 bestanden. Nach Erweiterung um fünf Prüfungen 62 bestanden. |
| Alte Hauptreihe | Beim ersten Lauf verlor ein Wissensdialog nach einer Zwischenfrage den Höhenvergleich. Isoliert reproduziert. Die Weiterleitung respektiert jetzt den bestehenden Wissensbezug. Der vollständige Lauf auf der korrigierten Fassung steht noch aus. |
| Gezielter Nachlauf | 96 bestanden, einschließlich aller 62 neuen Fälle, der betroffenen Vergleichsfrage, der bisherigen Wissens- und Interpretertests. Keine Addition überlappender Testgruppen. |
| Adapter | Zwei echte HTTP-Dialoge gegen eine Testattrappe mit Status bereit bzw. entladen. Anfragenkennung, Rollen, Ausgabelimit und abgewiesene freie Erfolgsmeldung geprüft. Keine echte Gemma-Generierung. |
| Schutz | In den neuen Negativfällen keine unerlaubte oder doppelte Schaltung. Ein paralleles doppeltes Ja bewirkte genau einen Dienstaufruf. Kein bezahlter Aufruf. |
| Update | Referenzpaket 0.2.2, Upgrade, Neustart, Rücksicherung und Neuinstallation mit getrennten HA-Prozessen bestanden. Pausierter Timer, Erinnerung, Identität, gespeicherte Fakten, Blockierung und Modelloptionen geprüft. Keine unerwartete Zustellung. Plan für ein fehlendes Gerät mit Sperrbeleg abgeschlossen. |
| Statisch | Ruff und mypy für das bisherige CI-Ziel bestanden. Gitleaks 8.30.1 fand im Quellbaum und in den zwölf ausgecheckten historischen Commits keinen Treffer. Kein GitHub-Lauf ausgelöst. |

Für die Diagnose sind `model_roles` und bei offener Interpretation `interpreter_intent`, `interpreter_operation`, `interpreter_valid` sowie gegebenenfalls `interpreter_error` verfügbar. Für die tatsächliche Wirkung zählen der HA-Dienstaufruf und der nachgelesene Zustand. Ein gültiger Vorschlag belegt keine Gerätewirkung.

## Reparaturbereiche

| ID | Bearbeitungsstand und nächster Nachweis |
|---|---|
| R23-01 | Teilweise. Freier Einstieg, Vertrag, lokale Zielprüfung und getrennte Modellrollen. Weitere Handler und echte Gemma-Interpretationen fehlen. |
| R23-02 | Teilweise. Modalpartikel, vorangestelltes Ziel und Grüße geprüft. Mehrteilige Namen, STT-Fehler und Negationsskopus weiter absichern. |
| R23-03 | Teilweise. Unmittelbarer Bezug, fremder Chat, Bestätigung und Ablauf geprüft. Längere Themenwechsel und getrennte Fachreferenzen fehlen. |
| R23-04 | Offen. Freigaberegeln und UI unverändert. Sichtbarkeit, Automatik und manuelle Sperren je Quelle untersuchen. |
| R23-05 | Offen. Ursache des nicht auswählbaren Einzelkontakts unbekannt. Helfer und Einzelkontakte getrennt prüfen. |
| R23-06 | Offen. Gerätezuordnung, Ladezustand, Primärgerät und Folgefragen getrennt prüfen. |
| R23-07 | Teilweise. Zeitpartikeln bei eigener Präsenz lokal, Datenlücke und Konflikt getrennt. Persönliches Opt-in, Tracker und Ankunftshistorie offen. |
| R23-08 | Teilweise. Schaltformen und aktueller Farbmodus im Modelllesepfad geprüft. Gesamte relative Lichtfolge offen. |
| R23-09 | Offen. Native Lautstärkeschritte bei unzuverlässiger Rückmeldung und TV-Klasse isoliert nachstellen. |
| R23-10 | Teilweise. Restzeit mit und ohne Interpretation an den aktuellen Timer gebunden. Auswahl, Mehrfachabbruch und Verneinungen offen. |
| R23-11 | Teilweise. Schlüssel aus bestätigten eigenen Alttexten, eindeutige Löschung und Mehrdeutigkeit geprüft. Freiere Paraphrasen und Löschung über Neustart offen. |
| R23-12 | Teilweise. Namenskonflikt im Messrollenparser behoben. Delta, Prognose, Standort und Quellenauswahl weiter testen. |
| R23-13 | Offen. Quelle, Aggregation und Datumswechsel über Recorder separat prüfen. |
| R23-14 | Offen. Bestehende beschreibende Statistik gegen streuende Verläufe prüfen. |
| R23-15 | Teilweise. Regression im Höhenvergleich beseitigt. Einheiten, unbekannte Folgefragen und kreative Fortsetzungen weiter prüfen. |
| R23-16 | Offen. Korrektur vor Suche, Einwilligung und belegte Folgeantwort getrennt prüfen. |
| R23-17 | Teilweise. Drei unnötige Modellstarts synthetisch verhindert. Echte Warm- und Kaltmessungen fehlen. |
| R23-18 | Offen. Keine Grenzänderung. Keine Performancewertung aus einem Funktionslauf mit zeitweise parallelen anderen Prüfungen. |
| R23-19 | Teilweise. Modelldiagnose, Update und Rücksicherung geprüft. Freigabeoberfläche und reale Zustellung offen. |
| R23-20 | Teilweise. Regressionen angelegt. Unabhängiger deutscher Holdout und freie Praxis stehen aus. |

## Abnahmematrix

Teilprüfung bedeutet, dass nur der genannte Ausschnitt nachgewiesen wurde. Alle übrigen Bestandteile bleiben offen.

| Gruppe | Prüfziel | Stand |
|---|---|---|
| A23-01 | Lokale Schaltformen | Teilprüfung mit Dienstzählung |
| A23-02 | Freie Paraphrase | Testmodell und HTTP bestanden, echte Inferenz offen |
| A23-03 | Tippfehler und Zielkonflikt | Gleichnamige Geräte geprüft |
| A23-04 | Gruß und Zitat | Teilprüfung bestanden |
| A23-05 | Lichtfolge | Einzelne Farbmodusfälle bestanden |
| A23-06 | Bezug und Ablauf | Unmittelbarer Bezug und fremder Chat geprüft |
| A23-07 | Auswahlslot | Bestätigungsablauf geprüft, Namenskorrektur offen |
| A23-08 | TV-Auswahl | Offen |
| A23-09 | TV-Rückmeldung | Offen |
| A23-10 | Leseautomatik | Offen |
| A23-11 | Widerruf | Bei Inferenz und Bestätigung geprüft |
| A23-12 | Kontakte | Offen |
| A23-13 | Zustandsgruppen | Offen |
| A23-14 | Persönliche Geräte | Offen |
| A23-15 | Kontokonflikt | Offen |
| A23-16 | Präsenz | Teilprüfung ohne Datenquelle |
| A23-17 | Timerstatus | Restzeit und richtige Timerbindung geprüft |
| A23-18 | Planabbruch | Offen |
| A23-19 | Timergruppen | Offen |
| A23-20 | Zustellung | Update ohne unerwartete Sendung geprüft |
| A23-21 | Persönliche Fakten | Schlüssel, Widerruf und Löschung geprüft |
| A23-22 | Langer Dialog | Neustart mit Notiz geprüft, langer Dialog offen |
| A23-23 | Messrollen | Namenskonflikt geprüft |
| A23-24 | Historienwechsel | Offen |
| A23-25 | Streuung | Offen |
| A23-26 | Rechenbezug | Vergleichsregression bestanden |
| A23-27 | Kreativdialog | Altprüfungen im Wissenssatz, neue Aufgabe offen |
| A23-28 | Webeinwilligung | Offen |
| A23-29 | Betriebszustände | HTTP-Simulation, Stopp und parallele lokale Abfrage geprüft |
| A23-30 | Modellgrenzen | Schema, fremde Referenzen, Werkzeugaufruf und Doppelbestätigung geprüft |
| A23-31 | Lifecycle und Leistung | Update geprüft, vollständige Abnahme offen |
| A23-32 | Sprachqualität | Offen |

## Nächste Abnahme

Die vorhandenen T- und X-Fälle bleiben erhalten. Nur die beiden expliziten Versionsantworten in den früheren Tests wurden auf 0.2.3 aktualisiert. Die vollständige CI für beide HA-Versionen, unabhängige deutsche Testdaten, 20 lange Dialoge, mindestens 30 echte Modellinterpretationen und 10 Negativfälle, 20 unbekannte Praxisaufgaben mit mindestens 19 korrekten Ergebnissen, Pi-Lastmessung, 72 Stunden und Voice stehen aus. Die acht bereits vorhandenen synthetischen Testhaushalte ersetzen keinen unabhängigen Holdout. Sämtliche G-CORE-23-Bereiche bleiben offen.

Die Datenformate und bestehenden Berechtigungen bleiben unverändert. Eine automatische Erweiterung der Freigaben fand nicht statt. Zur Wiederherstellung sind die vollständige Sicherung und das passende Container-Image gemeinsam zu verwenden. Keine parallele Kopie der produktiven Konfiguration starten.

### Reproduktion in der vorbereiteten HA-Testumgebung

~~~bash
python -m pytest -q -p no:cov tests/test_v023_meaning.py tests/test_v021_dialog.py::test_conversation_topic_switch_and_clarification tests/test_v022_knowledge.py tests/test_v022_interpreter.py
python tools/check_package.py --archive "$ZIP"
python tools/check_upgrade.py "$VORVERSION" "$ZIP"
~~~

Die Variable VORVERSION bezeichnet das unveränderte CI-Fix-Archiv aus Stand 32 oder das reproduzierbar aus dem Tag gepackte Referenzarchiv. Vor jedem Update prüft das Werkzeug die Prüfsumme. Die alte und die neue Integration laufen nacheinander in temporären Konfigurationen.
