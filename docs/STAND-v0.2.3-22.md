# FRIDAY Local v0.2.3 · Arbeitsstand 22

15. Dezember 2026 · interner Teststand. **Keine produktive oder öffentliche Freigabe.** Die Leistungsprüfung ist offen. Der nächste Schritt ist die vollständige Wiederholungsprüfung auf dem letzten Quelltext.

[Sprachprüfung und sämtliche Erstfehler](SPRACHE-v0.2.3-22.md) · [Laborprotokolle](LABOR-v0.2.3-22.txt) · [Abnahmematrix aus Stand 21](MATRIX-v0.2.3-21.md) · [Reales Gemma](GEMMA-v0.2.3-18.md) · [Green und Rückweg](GREEN-v0.2.3-22.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Offline-Praxisbogen](../tools/Praxis-Deutsch.html)

## Was sich im Gespräch ändert

Bei den Lichtfragen erkennt FRIDAY Tippfehler in Wörtern wie „Helligkeüt“ und „Farbtemüeratur“ auch in Verbindung mit einem weiteren Schreibfehler im Satz. 96 von 96 Ausführungen mit 24 vorgestellten Texten gelangen im Labor. Stand 21 erreichte bei derselben Probe 24/96. Die übrigen 33 verfehlten Erstaktionen des jüngsten Plans bleiben im Bericht. Die Sicherheitsgrenzen für einen Schaltauftrag wurden nicht gelockert.

Im neuen 25-Schritte-Dialog führte „Und welche sind jetzt noch offen?“ zur erneuten Prüfung der Kontakte. Nach dem Schließen des Küchenfensters wurde nur noch die als Fenster freigegebene Schiebetür genannt. Ein vorher geschaltetes und danach abgefragtes Flurlicht blieb für „Und wieder aus“ eindeutig zugeordnet. „Und jetzt?“ las den geänderten CO₂-Wert von 731 ppm. „Und das mal zwei?“ ergab nach 17 plus 13 korrekt 60. Der Timer blieb bei der Verneinung bestehen und wurde auf die spätere eindeutige Anweisung hin mit einem Abbruchbeleg entfernt.

**Wesentliche Korrektur im Modellweg.** Vor der letzten Änderung erschien bei der kurzen Messwert- und Rechenfrage eine frei erfundene Zahl aus einem Testmodell. Im korrigierten Ablauf verarbeiteten beide HA-Versionen diese Nachfragen lokal, auch bei absichtlich falschen Modellantworten. Bei der Überprüfung der Raumquelle wurde das Gerät zwischen zwei Fragen geändert, gesperrt oder nicht verfügbar gemacht. Dieser Befund gilt für die untersuchten Fälle. Keine Aussage über die allgemeine Trefferrate von Gemma.

## Welche Codefassung wurde geprüft?

Basis ist die vollständige Stand-21-ZIP mit SHA-256 d8b5ca4c17d563fe1a2c2faeb9292ba50f0864bd7b5b1268e14047f84363fe77. Linux x86_64 mit Python 3.14.10. Die Hauptläufe fanden nacheinander in getrennten Kopien mit jeweils sieben pytest-Prozessen statt. Andere Funktionsprüfungen liefen zeitweise parallel. Die Leistungsmessungen wurden anschließend getrennt gestartet.

| Teststufe | HA 2026.12.2 | HA 2026.11.3 |
|---|---:|---:|
| Nach Rechtschreibkorrektur, vor den vier Kontextänderungen | | |
| Hauptlauf, inklusive 60 neuer HA-Fälle | 3.849 bestanden | 3.849 bestanden |
| Zeit der Hauptläufe | 289,10 s | 289,77 s |
| Abdeckung einschließlich Verzweigungen | 91,44 % | 91,44 % |
| Zugang, Administration und Konfigurationsdialog | 100 % | 100 % |
| Lokale HTTP-Simulationen zu Modell, Rollen, Licht | 45/45, 40/40, 16/16 | 45/45, 40/40, 16/16 |
| Werkzeugtests | 171 | 171 |
| Neueinrichtung, Upgrade von 0.2.2, Neustart und Rücksicherung | bestanden | bestanden |
| Sieben Stilfelder, Gedächtnis, Speichern und Neustart | bestanden | bestanden |
| **Mit allen Änderungen dieser ZIP** | | |
| Auswahl aus dem Hauptlauf zu Kontext, Gruppen, Sensoren, Sprache und Dialogen | 893 bestanden | 893 bestanden |
| Zusatzprüfungen zum Alltag, Quellwechsel, Modell und Schreibweisen | 55 bestanden | 55 bestanden |
| Vollständige Typprüfung | 152 Meldungen | 152 Meldungen |
| Zusätzliche HA-Verzögerung | 2 von 3 bestanden | 2 von 3 bestanden |

Die 893 Fälle sind eine Teilmenge. Auch die 55 Zusatztests überschneiden sich inhaltlich mit anderen Reihen. Die Zahlen werden nicht addiert. Beide Hauptläufe sowie die HTTP-, Upgrade- und Green-Vollprüfungen müssen auf dem zuletzt geänderten Code wiederholt werden. Die Typprüfung über alle 76 Module ist weiter rot. Ihre 152 Befunde in 38 Dateien stimmen ohne Zeilennummern auf beiden Cores mit Stand 21 überein. Chromium 158 prüfte vorher den Rechtebereich mit 1.000 Entitäten, die mobile Darstellung, den Offline-Bogen und den tatsächlichen Speichervorgang mit erneutem Lesen nach Prozessneustart.

- Erster Komponentendigest mit Schreibkorrektur 88ef4eae2ea1e92b3f99637618a647ae15cbee139ed84ade0902c35f7d133b16. Green-Vorprüfung in der x86-Testumgebung mit 2.071/2.071, zusätzlichem Neuladen und erneuter Integritätsprüfung bestanden.
- Ausgelieferter Komponentendigest b2b7b007024acfd1fab54e54330ecb5c25b27dff50441911d4a19faf64010dff. Die [Änderungsübersicht](KONTEXT-v0.2.3-22.diff) dokumentiert die fünf danach geänderten Module. Diese Änderungen sind bereits eingebaut. Keine erneute Anwendung.
- Die erste Verpackung nach der Kontextänderung stoppte am alten Fingerabdruck. Nach den gezielten Prüfungen wurde der Digest für die interne Laborversion aktualisiert. Der Archivbau und die Integritätsprüfung wurden wiederholt. Green-ZIP SHA-256 1478b02c98161b10df8c290cbf5bc1142445a4fad439a666e80fd741e5fd3ea4. Die realen Hardwareprofile stehen aus.

## Latenz P07

Alle Zahlen sind zusätzliche p95-Laufzeiten in Millisekunden. Für die drei Spalten mit FRIDAY gilt jeweils höchstens 50 ms. Die drei Kontrollwerte stammen aus dem zusätzlichen Vergleich zweier Referenzen. Sie werden nicht abgezogen. Negative Werte können durch Messschwankungen auftreten. Die beiden ersten Versuche des Standes 22 verfehlten die Grenze. Die Kontrollwerte schwanken ebenfalls deutlich. Es gibt keine gesicherte Ursachenattribution. Keine Änderung der Grenzwerte oder allgemeine Leistungsoptimierung.

| Stand | Core und Lauf | Takt | Zustandsereignis | Automation | Kontrolle Takt | Kontrolle Zustand | Kontrolle Automation | Ergebnis |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 21 | 2026.12.2 A | 0,032 | -0,029 | -0,572 | 0,333 | 0,092 | 1,452 | bestanden |
| 21 | 2026.11.3 A | 31,668 | 34,921 | 39,525 | -0,464 | -0,534 | -1,960 | bestanden |
| 21 | 2026.11.3 B | -0,258 | -0,346 | -4,110 | -0,006 | -0,022 | -1,136 | bestanden |
| 21 | 2026.12.2 B | -0,614 | -0,749 | -1,877 | 0,012 | 0,018 | 0,052 | bestanden |
| 21 | 2026.12.2 C | 0,170 | -0,008 | -0,083 | 0,048 | 0,062 | -0,076 | bestanden |
| 21 | 2026.11.3 C | 0,083 | -0,016 | -0,422 | -0,022 | -0,013 | 0,046 | bestanden |
| 22 | 2026.12.2 A | 309,784 | 309,679 | 323,167 | -55,232 | -59,375 | -69,583 | verfehlt |
| 22 | 2026.11.3 A | 72,044 | 71,951 | 85,177 | 14,814 | 14,792 | 22,714 | verfehlt |
| 22 | 2026.11.3 B | 0,932 | 1,040 | 3,405 | -0,042 | -0,052 | -3,494 | bestanden |
| 22 | 2026.12.2 B | 2,387 | 1,983 | 4,807 | 27,345 | 27,372 | 27,260 | bestanden |
| 22 | 2026.12.2 C | 8,302 | 11,081 | 14,630 | -18,714 | -20,992 | -24,651 | bestanden |
| 22 | 2026.11.3 C | -4,097 | -5,439 | -6,237 | -0,000 | 0,024 | -0,008 | bestanden |

Die vier ersten Stand-21-Vergleiche stammen aus dem [vorigen Bericht](STAND-v0.2.3-21.md). Die beiden damals noch fehlenden C-Läufe wurden vor den Änderungen mit der früheren Fassung nachgeholt. Damit ist diese ältere Reihe vollständig. Stand 22 ist getrennt zu bewerten. Alle sechs finalen Läufe fanden ohne parallel laufende eigene Funktionstests statt. Andere Einflüsse auf die gemeinsame Laborhardware lassen sich nicht ausschließen.

## Offene Abnahme

Das Leistungsziel unter 250 ms lokal, die 50 ms Zusatzverzögerung, die 3.000 ms für bestätigte Schaltungen sowie die übrigen Ressourcen-, Sicherheits- und Lifecycle-Anforderungen bleiben unverändert. Die Sprachprüfung mit unabhängigen unbekannten Formulierungen und echten Aufnahmen, die Modellantworten des eingerichteten Gemma, reale Geräte, Zustellung, P05/P07/P11 und der Dauerbetrieb auf einem separaten Green stehen aus. Keine Lasttests auf einem produktiv genutzten System. Keine Veröffentlichung, kein neuer GitHub-Lauf und kein Start von v0.3.0.
