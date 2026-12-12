# FRIDAY Local v0.2.0 im Praxistest

## Nach dem Update

Unter **Einstellungen → Geräte & Dienste → FRIDAY Local → Konfigurieren** bleiben Modell, Sprache und Sprachgeräte erreichbar. Die FRIDAY-Seitenleiste öffnet die Rechte, Gerätebeziehungen, Personen, Gewohnheiten und Diagnose. Für die Bestandsübernahme unter **Rechte & Sicherheit** die Vorschau prüfen. „Nur lesen“ und „Gesperrt“ bleiben individuelle Entscheidungen. Mit „Ausnahme auf Standard zurücksetzen“ übernimmt eine einzelne Entität die geltende Standardregel.

## Alltag und persönliche Geräte

„Wie viele Geräte kannst du steuern?“ zählt eindeutige Registry-Geräte mit wirksamer Steuerberechtigung. FRIDAY nennt steuerbare Entitäten ohne Gerätezuordnung separat. „Wie viele Entitäten kannst du steuern?“ zählt alle zulässigen Steuerziele. „Wie viele Sensoren kennst du?“ und „Und mit Binärsensoren?“ zählen lesbare Entitäten.

Unter **Personen & Geräte** erscheinen eigene Companion-Registrierungen. HA-Personen und zugeordnete Tracker liefern zusätzliche Belege. Bei widersprüchlichen Konten erscheint die private Quelle nicht. Bei unbekannter Geräteart einmal den Typ wählen. Bei mehreren Geräten desselben Typs kann eines als Primärgerät dienen. „Wie voll ist mein Handy?“, „Und mein Tablet?“ und „Lädt es gerade?“ verwenden die aktuelle Freigabe und den aktuellen Zustand.

## Geräte, Gruppen und Stromversorgung

„Dimm die Arbeitsleuchte auf 30 %“ und danach „Mach sie wärmer“ benötigen die vom Gerät gemeldeten Fähigkeiten. Bei einer passenden einzelnen Leuchte unterstützt „Stelle die Arbeitsleuchte auf 30 % und wärmer“ beide Änderungen in einem Dienstaufruf. Eine Meldung über die Bestätigung bezieht sich auf den zurückgemeldeten HA-Zustand.

Unter **Gerätebeziehungen** einen eindeutigen Gruppennamen und die freigegebenen Leuchten wählen. Eine lesbare HA-Lichtgruppe kann die Mitgliederliste liefern. Die Vorschau zeigt die einzelnen Leuchten. Eine spätere Änderung der nativen Mitgliedschaft erfordert eine neue Bestätigung. Für eine Versorgung eine eigene Zuordnung zwischen Leuchten bzw. Gruppe und einem als Beleuchtung freigegebenen Schalter anlegen. Erst die separat bestätigte Hilfsfreigabe erlaubt FRIDAY, den Schalter für einen ausdrücklichen Leuchtenauftrag einzuschalten. Weitere physisch angeschlossene Leuchten können dabei ebenfalls aufleuchten. Die Wartezeit für wieder erreichbare Geräte lässt sich auf 5 bis 30 Sekunden einstellen. Mit der Verlaufsschaltfläche lassen sich mögliche Zusammenhänge einer ausgewählten Leuchte und eines Schalters prüfen. Das Ergebnis nennt passende Wechsel und Gegenbeispiele.

## Verlauf und Gewohnheiten

„Wie hoch war CO₂ heute maximal?“ und „Wann war das?“ verwenden denselben Recorder-Beleg. Mehrere plausibel unterschiedliche Quellen können eine Rückfrage auslösen. Lücken, Einheitenkonflikte und auffällige Feuchtewerte werden berücksichtigt. Die verfügbaren Zeiträume richten sich auch nach der Recorder-Aufbewahrung.

Unter **Gewohnheiten** gibt ein Administrator die zulässigen Kategorien frei. Danach kann jedes persönliche Konto die eigene Auswertung aktivieren und Ausnahmetage eingeben. „Wie lange läuft der Lüfter normalerweise?“ nutzt vollständig beobachtete Ein-/Aus-Paare. „Wann geht das Flurlicht normalerweise morgens zum ersten Mal an?“ beschreibt ein Haushaltsmuster. Eine Ankunftsanalyse erfordert zusätzlich einen freigegebenen eigenen Tracker, übereinstimmende Personenzuordnung und belastbare Wechsel. Das Ergebnis lässt sich im selben Gespräch bestätigen. Die Einstellungen erlauben getrennt den Widerruf sowie das Löschen der gespeicherten Auswertungen.

## Wikipedia und Diagnosetest

Unter **Rechte & Sicherheit** kann ein Administrator den Wikimedia-Adapter erlauben. Bei „Suche bei Wikipedia nach Photosynthese“ nennt FRIDAY zuerst den externen Begriff. Erst „Ja“ im ursprünglichen Gespräch startet den Zugriff. Bei unbekannten Begriffen oder mehrdeutigen Treffern meldet FRIDAY die Unsicherheit. Allgemeine Suche über frei eingebbare URLs ist in diesem Adapter nicht vorgesehen.

Unter **Erweitert → Diagnose** den einstündigen Test starten, die betroffenen Gespräche führen und **Exportieren** wählen. Der Puffer fasst bis zu 128 Anfragen und höchstens 512 KiB. Der Test endet automatisch. Der Export steht bis zum Neustart oder Löschen bereit. Ein neuer Test startet einen eigenen Puffer.

Die bisherige Bedienung von Timern, Assist, Modellen und privaten Fakten ist in der [Anleitung zu v0.1.4](BEDIENUNG-v0.1.4.md) beschrieben. Die [Abnahmematrix](TESTBERICHT-v0.2.0.md) führt die tatsächlich erprobten Kombinationen und offenen Grenzen auf.
