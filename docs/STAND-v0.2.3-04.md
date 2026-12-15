# FRIDAY Local v0.2.3 · Arbeitsstand 04

14. Dezember 2026 · Interner Teststand. Kein Upload, keine Freigabe und kein Zugriff auf eine bewohnte Installation.

## Kürzere GitHub-Prüfung

Für Core 2026.11.3 und 2026.12.2 laufen weiterhin getrennte Jobs. Der pip-Cache berücksichtigt die Core-Version, die Testabhängigkeiten und das Skript für zusätzliche HA-Pakete. Auch bei einem Treffer werden die Pakete installiert und geprüft. Beim ersten Durchlauf kann der Cache noch leer sein.

Je Version verteilen zwei Prozesse die Haupttests in kleinen Paketen. Ein abgestürzter Prozess wird nicht automatisch neu gestartet. Die 15 langsamsten Fälle stehen im Protokoll. Die bisherigen echten Zeitfenster, beide Versionen, die Mindestabdeckung von 90 % und alle drei Einzelgrenzen von 100 % bleiben erhalten. Die drei HA-Reaktionsmessungen laufen unmittelbar danach separat und ohne Messinstrumentierung. Die beiden Befehle gehören zusammen. [Befehle](PRUEFUNG.md) · [Testverteilung](https://pytest-xdist.readthedocs.io/en/stable/distribution.html) · [Abdeckung](https://pytest-cov.readthedocs.io/en/latest/xdist.html) · [Paketcache](https://github.com/actions/setup-python#caching-packages-dependencies)

Mit dem Code von Stand 03 und dem neuen Hauptlauf auf Linux x86-64, Python 3.14.10 und Core 2026.12.2 bestanden lokal 2.060 Tests in 407,41 s. Abdeckung mit Zweigen 91,49 %, die drei Sicherheitsmodule jeweils 100 %. Beispiele für die Dauer sind echte Wartefälle mit 25 s und eine rund 30 s lange Leerlaufprüfung. Die 6 min 47 s gelten für den Hauptlauf. Installation, separater Reaktionstest und Wartezeit auf GitHub kommen hinzu. Es liegt kein identischer serieller Vergleich vor.

Beim nächsten Upload in Actions je Core die Dauer der Installation, des Hauptlaufs und der Reaktionsmessung getrennt ansehen. Beim Folgelauf mit gleichem Schlüssel zusätzlich den Cache-Treffer prüfen. Erst ein solcher Vergleich auf GitHub erlaubt eine Aussage zur realen Ersparnis.

## Haushaltszustände und Kontakte · R23-04 und R23-05 in Arbeit

Die neue Option **Haushaltszustände automatisch lesen** ist anfangs aus. Das Eigentümerkonto kann die Auswahl und Ausschlüsse prüfen und bestätigen. Die Regel kann auch künftig passende Entitäten außerhalb der Assist-Freigabe lesen. Sie verändert die Assist-Einstellungen nicht. Sie vergibt weder Steuerrechte noch Gastzugriff. Bestehende Sperren und manuell gespeicherte Ablehnungen bleiben wirksam. Kontoprüfung, aktuelle HA-Rechte und Identität der Entität gelten weiterhin. Die bisherigen Optionen aktivieren die neue Regel nicht.

In der bisherigen Sammelauswahl konnte die Namensprüfung „Tür“ bzw. „door“ als schutzbedürftig einstufen. Außerdem waren die Geräteklassen `door` und `opening` in der Sammelfreigabe ausgeschlossen. Das erklärt einen reproduzierbaren Ausschlussweg. Die tatsächliche Registerzeile der Schiebetür in der Wohnung ist ungeprüft. Nur bei passenden binären Kontakten kann die neue Leseregel den reinen Türnamenshinweis berücksichtigen. Andere Ausschlüsse bleiben bestehen.

Für eine Schiebetür, die als Außenfenster mitzählen soll, den Kontakt einzeln mit **Nur lesen** bestätigen und die Rolle **Fenster** zuordnen. Eine gewöhnliche Wohnungstür zählt dadurch nicht automatisch als Fenster. Die Geräteklasse in HA bleibt gleich. FRIDAY wertet Räume, Anzahlen und Sammelfragen für Licht, Lüfter, Steckdosen, Schalter und Kontakte aus. Eine Sammelmeldung allein verrät nicht, welches Fenster geöffnet ist. Unbekannte Werte bleiben unbekannt und eine unvollständige Sicht reicht nicht für eine pauschale Entwarnung.

## Prüfungen und Korrekturen

- 37 neue Fälle zu Leseregel, Rollen, Sperren, Austausch, Rechteentzug und Gruppenfragen. Zusammen mit bestehenden Freigabe- und Berichtstests bestanden 78 von 78.
- Ein Namenskonflikt verursachte zunächst 15 Fehler. Nach der Korrektur bestanden alle 33 Fälle des betroffenen Laufs. Ein Zwischenlauf stieß auf ein volles temporäres Dateisystem und zeigte außerdem einen Fehler beim Entzug mit einem reduzierten Testobjekt. Die fehlenden Einstellungen führen nun zu keiner automatischen Freigabe. Alte temporäre Testwohnungen abgeschlossener Läufe wurden entfernt. Die gescheiterten Läufe gelten nicht als Nachweis.
- Die erste Browserumgebung fand Chromium nicht. Im nächsten Lauf fiel ein fehlender Übersetzungszugriff in der Suche auf. Nach der Korrektur bestand der erweiterte Chromium-Test mit 1.000 Entitäten, Vorschau, Bestätigung, Filter, Deutsch, Englisch und 390 Pixel Breite.
- Das entpackte Green-Paket bestand lokal die Fingerabdruckprüfung vor und nach dem Test, alle 319 Vorprüfungen und den separaten Neuladetest. Kein physisches Green, kein Nachweis des ARM-Imagebaus.

## Offene Praxisprüfung

[Green-Labor und Wiederherstellung](GREEN-v0.2.3-04.md). Last nur auf einem getrennten Gerät. Die echte Schiebetür, die Anwesenheitsquellen, die persönliche Gerätezuordnung, unbekannte Formulierungen und Gemma bleiben praktisch zu prüfen. Aus den synthetischen Fällen folgt keine Sprachquote. Nächster Schwerpunkt sind persönliche Geräte, Ladezustand, Rückfragen und Anwesenheit. Die Sicherheits-, Leistungs- und Ressourcengrenzen bleiben bestehen.


## Abschlusslauf Stand 04

Ruff, Paketstruktur und Mypy für das Datenmodell bestanden. Der zusätzliche lokale Hauptlauf mit fünf Prozessen auf Core 2026.12.2 erreichte das für diesen Arbeitsblock gesetzte Zeitlimit von 260 s während der echten Wartefälle. 2.057 Erfolgspunkte im Protokoll, kein vollständiger Abschluss der 2.097 Haupttests. Die nachgeschaltete Auswertung der unvollständigen Messdaten verfehlte die 100-%-Grenze mit 93,25 % für die drei Module zusammen (access 97,78 %, admin 94,62 %, config_flow 89,94 %). Das ist kein gültiger Abnahmenachweis. Der vollständige Lauf samt Abdeckungsprüfung bleibt auf beiden Core-Versionen offen. In GitHub gelten weiterhin zwei Prozesse je Core und 30 Minuten für den Job. Der lokale Abbruch verkürzt dort keinen Test.

**P07 ist rot.** Im getrennten Lauf nach Ende der Haupttests bestanden zwei von drei Tests in insgesamt 9,88 s. Die zusätzliche Verzögerung p95 betrug beim Takt 629,254 ms, beim Zustandslistener 629,260 ms und bei der Automation 638,534 ms. Zulässig sind höchstens 50 ms. Die beiden großen Registerprüfungen bestanden. Ursache offen. Vor Freigabe den Ausreißer kontrolliert wiederholen und gegenüber Stand 03 eingrenzen. Keine Änderung der Grenzwerte.
