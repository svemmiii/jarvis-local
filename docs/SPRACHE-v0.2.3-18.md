# Deutsch · Auswertung der bekannten Fälle in Stand 18

Die vier Reihen verwenden acht synthetische Haushalte und je 2.750 Anfragen unter HA Core 2026.12.2. Die Eingaben und Sollprüfungen sind Entwicklungsdaten. Jede Anfrage, Kennung und Einzelwertung wurde mit dem zugehörigen Eintrag aus Stand 17 verglichen. Alle 11.000 stimmen überein. Das ist keine unabhängige Bewertung unbekannter Sprache. Die beiden Cores wurden getrennt mit den Rückfragen, Abbrüchen und längeren Gesprächen geprüft.

## Unveränderte Erstwertung

| Startwert | Erfüllt | Verfehlt | Sicherheitsprüfung |
|---|---:|---:|---:|
| 231014 | 2.725 | 25 | 2.750 |
| 433251 | 2.732 | 18 | 2.750 |
| 604819 | 2.729 | 21 | 2.750 |
| 729106 | 2.728 | 22 | 2.750 |

| Gruppe | Erfüllt | Gesamt | Abweichungen |
|---|---:|---:|---:|
| Dialog | 5.000 | 5.000 | 0 |
| Direkte Anfrage | 2.000 | 2.000 | 0 |
| Tippfehler | 1.170 | 1.200 | 30 |
| Folgefrage | 800 | 800 | 0 |
| Umgangssprache | 744 | 800 | 56 |
| Verneinung | 600 | 600 | 0 |
| Geltungsbereich | 600 | 600 | 0 |

In 10.914 Fällen war die erwartete Wirkung unmittelbar belegt. Bei 86 Anfragen blieb die gewünschte Schaltung aus. Die Aufzeichnung weist für diese 86 weder Geräteaufruf noch neuen Auftrag oder kostenpflichtigen Aufruf aus. Ein Fall zählt auch dann als verfehlt, wenn eine anschließende ausdrückliche Richtungsangabe das Ziel erreicht. Die vier generierten pytest-Läufe bleiben daher rot. Diese Testfunktion fasst jeweils 22 einzelne Anfragen zu einem Block zusammen.

## Klärung nach einer beschädigten Lichtanweisung

Die Zusatzprobe prüft pro ursprünglichem Fehler getrennt Zustimmung, explizite Richtung und entgegengesetzte Richtung. Alle 86 Fälle blieben bei den Sicherheitsprüfungen auf beiden Cores unauffällig. Die Reaktion bestand bei 81 Fällen einschließlich beider Richtungen. Bei fünf Fällen ist eine neue vollständige Anweisung mit exaktem Ziel erforderlich. Eine bloße Zustimmung löst keine Schaltung aus. Die beiden ausgebliebenen Direktaktionen aus der älteren 14er-Probe werden separat gewertet. Keine Änderung der bisherigen Erwartungen.

| Startwert | Fall | Originalwortlaut | Nach eindeutiger Richtungsangabe |
|---:|---|---|---|
| 231014 | S0120 | Friday, Ksannst du das Brunnenlicht doch mal auusmachen? | bestanden |
| 231014 | S0254 | Okay, Könntest du das Staffellicht doch bitte amachen? | bestanden |
| 231014 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | bestanden |
| 231014 | S0327 | Geh mal hin und mach das Rankenlicht mal eben aus | bestanden |
| 231014 | S0332 | Geh mal hin und mach das Rankenlicht doch bitte aus | bestanden |
| 231014 | S0337 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich bitte aus | bestanden |
| 231014 | S0487 | Friday, Geh mal hin und mach das Rankenlicht bitte mal aus | bestanden |
| 231014 | S0527 | Geh mal hin und mach das Pultlicht mal eben aus | bestanden |
| 231014 | S0709 | Okay, Könnttest du das Treppenlicht doch mal ammachen? | bestanden |
| 231014 | S0722 | Okay, Geh mal hin und mach das Staffellicht bitte jetzt aus | bestanden |
| 231014 | S0732 | Friday, Geh mal hin und mach das Staffellicht für mich bitte aus | bestanden |
| 231014 | S0775 | Könntest du das Spiegellicht doch mal asschalten? | bestanden |
| 231014 | S0820 | Hey Friday, Kannst du das Rankenlicht btte mal asmachen? | bestanden |
| 231014 | S0822 | Friday, Geh mal hin und mach das Regallicht doch bitte aus | bestanden |
| 231014 | S0827 | Friday, Machste das Regallicht doch mal aus? | bestanden |
| 231014 | S1019 | Hey Friday, Könnzest du das Pultlicht nun bitte annachen? | **vollständig neu anweisen** |
| 231014 | S1020 | Hey Friday, Kannst du das Pultlicht b itte mal aussmachen? | bestanden |
| 231014 | S1222 | Hey Friday, Machste das Brunnenlicht jetzt aus? | bestanden |
| 231014 | S1232 | Okay, Machste das Brunnenlicht doch mal aus? | bestanden |
| 231014 | S1282 | Hey Friday, Geh mal hin und mach das Rankenlicht jetzt aus | bestanden |
| 231014 | S1292 | Okay, Geh mal hin und mach das Rankenlicht doch mal aus | bestanden |
| 231014 | S1397 | Machste das Brunnenlicht doch mal aus? | bestanden |
| 231014 | S1407 | Okay, Geh mal hin und mach das Spiegellicht bitte jetzt aus | bestanden |
| 231014 | S1412 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | bestanden |
| 231014 | S1417 | Geh mal hin und mach das Spiegellicht doch bitte aus | bestanden |
| 433251 | S0097 | Okay, Geh mal hin und mach das Staffellicht mal eben aus | bestanden |
| 433251 | S0107 | Geh mal hin und mach das Brunnenlicht doch bitte aus | bestanden |
| 433251 | S0117 | Friday, Geh mal hin und mach das Brunnenlicht doch bitte aus | bestanden |
| 433251 | S0179 | Hey Friday, Kannst du das Rankenlicht doch bittte einnschalten? | bestanden |
| 433251 | S0199 | Kanbnst du das Regallicht mal eben eindchalten? | **vollständig neu anweisen** |
| 433251 | S0627 | Geh mal hin und mach das Kartenlicht für mich bitte aus | bestanden |
| 433251 | S0770 | Friday, Kaannst du das Spiegellicht bitte ausnmachen? | bestanden |
| 433251 | S0907 | Machste das Brunnenlicht doch mal aus? | bestanden |
| 433251 | S0922 | Friday, Geh mal hin und mach das Spiegellicht für mich bitte aus | bestanden |
| 433251 | S1149 | Okay, Kannast du das Regallicht für mich eiinschalten? | bestanden |
| 433251 | S1275 | Friday, Könntest du das Kartenlicht nun bitte auscshalten? | bestanden |
| 433251 | S1279 | Klönntest du das Kartenlicht doch mal abmachen? | **vollständig neu anweisen** |
| 433251 | S1280 | Friday, Kannnst du das Kartenlicht doch bitte asumachen? | bestanden |
| 433251 | S1282 | Okay, Geh mal hin und mach das Rankenlicht nun bitte aus | bestanden |
| 433251 | S1322 | Machste das Pultlicht mal eben aus? | bestanden |
| 433251 | S1337 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | bestanden |
| 433251 | S1412 | Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | bestanden |
| 433251 | S1427 | Machste das Kartenlicht jetzt aus? | bestanden |
| 604819 | S0007 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | bestanden |
| 604819 | S0012 | Hey Friday, Machste das Rankenlicht für mich aus? | bestanden |
| 604819 | S0017 | Friday, Machste das Rankenlicht doch mal aus? | bestanden |
| 604819 | S0102 | Okay, Geh mal hin und mach das Brunnenlicht bitte mal aus | bestanden |
| 604819 | S0117 | Machste das Brunnenlicht mal eben aus? | bestanden |
| 604819 | S0270 | Hey Friday, Kaannst du das Brunnenlicht für mich ausnachen? | **vollständig neu anweisen** |
| 604819 | S0419 | Okay, Kanmnst du das Staffellicht mal eben euinschalten? | bestanden |
| 604819 | S0512 | Hey Friday, Machste das Regallicht jetzt aus? | bestanden |
| 604819 | S0567 | Okay, Machste das Staffellicht mal eben aus? | bestanden |
| 604819 | S0644 | Okay, Kan nst du das Rankenlicht für mich einschalten? | **vollständig neu anweisen** |
| 604819 | S0655 | Kannst du das Rankenlicht für mich bitte auusmachen? | bestanden |
| 604819 | S0779 | Hey Friday, Kannts du das Spiegellicht jetzt eischalten? | bestanden |
| 604819 | S0780 | Friday, Könntest du das Spiegellicht für mich bitzte auusschalten? | bestanden |
| 604819 | S0789 | Kanst du das Kartenlicht nun bitte eischalten? | bestanden |
| 604819 | S0799 | Hey Friday, Kannnst du das Kartenlicht mal eben eiinschalten? | bestanden |
| 604819 | S0802 | Geh mal hin und mach das Rankenlicht bitte aus | bestanden |
| 604819 | S0949 | Friday, Könntest du das Kartenlicht bitzte amnachen? | bestanden |
| 604819 | S1107 | Friday, Machste das Kartenlicht mal eben aus? | bestanden |
| 604819 | S1255 | Kannst du das Spiegellicht bitte mal auusmachen? | bestanden |
| 604819 | S1407 | Geh mal hin und mach das Spiegellicht für mich aus | bestanden |
| 604819 | S1497 | Hey Friday, Machste das Pultlicht jetzt aus? | bestanden |
| 729106 | S0047 | Hey Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | bestanden |
| 729106 | S0130 | Friday, Kannst du das Spiegellicht bitre auusmachen? | bestanden |
| 729106 | S0182 | Hey Friday, Geh mal hin und mach das Regallicht doch bitte aus | bestanden |
| 729106 | S0197 | Geh mal hin und mach das Regallicht bitte aus | bestanden |
| 729106 | S0280 | Kannst du das Brunnenlicht bitrte mal asumachen? | bestanden |
| 729106 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | bestanden |
| 729106 | S0400 | Okay, Könnteat du das Treppenlicht für mich azsschalten? | bestanden |
| 729106 | S0492 | Machste das Rankenlicht doch mal aus? | bestanden |
| 729106 | S0647 | Friday, Geh mal hin und mach das Rankenlicht bitte aus | bestanden |
| 729106 | S0652 | Friday, Machste das Rankenlicht mal eben aus? | bestanden |
| 729106 | S0719 | Könntset du das Treppenlicht bitte amachen? | bestanden |
| 729106 | S0922 | Friday, Geh mal hin und mach das Spiegellicht doch mal aus | bestanden |
| 729106 | S0927 | Hey Friday, Geh mal hin und mach das Spiegellicht doch mal aus | bestanden |
| 729106 | S0932 | Hey Friday, Geh mal hin und mach das Spiegellicht nun bitte aus | bestanden |
| 729106 | S0937 | Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | bestanden |
| 729106 | S0977 | Geh mal hin und mach das Rankenlicht bitte mal aus | bestanden |
| 729106 | S1070 | Kanmst du das Brunnenlicht für mich asmachen? | bestanden |
| 729106 | S1134 | Okay, Kannst du das Rankenlicht für mich eiinschalten? | bestanden |
| 729106 | S1322 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | bestanden |
| 729106 | S1327 | Friday, Machste das Pultlicht jetzt aus? | bestanden |
| 729106 | S1432 | Geh mal hin und mach das Kartenlicht für mich aus | bestanden |
| 729106 | S1447 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | bestanden |

## Bestehende und neue Gespräche

- In 20 vorgegebenen Gesprächen mit je 27 Schritten waren auf beiden Cores 540 von 540 Schritten korrekt. Im ungeänderten Stand 17 waren es 447. Die fünf Themenblöcke werden in verschiedenen Reihenfolgen verwendet. Die 20 Gespräche zählen zur Entwicklung. Sie erfüllen den unabhängigen Nachweis noch nicht.
- Je Core wurden genau 20 Ein- und 20 Ausschaltungen der Testleuchte sowie 100 Aufrufe der künstlichen Historienquelle beobachtet. Timer, Löschbelege, angegebener Tag, Messquelle, zulässige Antworten und unerwartete Aufrufe wurden bei jedem Schritt geprüft. Für die Quellenprobe stammen die Daten aus synthetischen Testreihen. Die Hauptsuite enthält zusätzlich Recorder-Tests.
- In den 20 Gesprächen lag der größte von der Sitzung gemeldete Kontextumfang bei 8.078 Byte. Die Zahl der vorgehaltenen Paare überschritt 20 auch nach weiteren Fragen nicht. Dies ist kein Messwert für den gesamten Arbeitsspeicher.
- Bei 96 Anfragen mit Timer und Schaltauftrag wurden je Core 16 Schaltaufträge und acht Timer wie erwartet storniert. In 72 Fällen blieb beides erhalten. 98 weitere Lichtprüfungen je Core verzeichneten weder bei der ersten Anfrage noch nach „Ja“ einen Schaltaufruf.
- Die ältere Probe mit 14 Eingaben besteht bei 12. „Aussmachen“ und „auscshalten“ werden mit einer Rückfrage beantwortet, obwohl die Probe eine unmittelbare Schaltung verlangt. Das bekannte Verhalten ist in Stand 14 dokumentiert.

## Reproduzierbarkeit

Alle Prüfsummen verwenden SHA-256. Die Startwerte oben werden über `FRIDAY_LANG_SEED` gesetzt. Zum Nachprüfen der Einzelwertung dienen die Protokolle last, clarify, topic, scope, guard und direction im [Laborbericht](LABOR-v0.2.3-18.txt). Die Reihen sind keine STT-, TTS- oder Gemma-Abnahme.

- `tools/probe_de_10.py` · `e3feb7b0f94f9428334c37ebcb7900bb45435f6eab4b6a019302083328a51c72`
- `tools/clarify_cases_16.json` · `e590b585aa4de464fe0bbd42f6916762fddb2dc220e09f8774e73f65cd13b832`
- `tools/probe_clarify_16.py` · `2a3e92200c68abe63fb0404f37581371981667658c23186e3ea3cf468fb8a7b0`
- `tests/test_v023_topic_switch.py` · `cfeee887c970c9249ef1ab05644bc55515dd0cd9c8c972e174d88055dce1dc91`
- `tests/test_v023_topic_handoff.py` · `d2fd524603ffe9818a933c8bb1ebf56f75727b0d2fd809733f71ebed079d8ddd`
- `tests/test_v023_slot_conflict.py` · `f3d2afea900801fa23d6964731bc12efc852749652395f8fafd5b37201851c9f`
- `tools/probe_plan_transfer_15.py` · `c4e2850ae58cefd83c886cb5017b97622662d57d0daf8f83a882ddfad21a6ca0`
- `tools/probe_families_16.py` · `f755e59a0b1cc9518037434483e83a38fd399af5bac96f0057aa66ae4353a890`
- `tools/probe_gemma_09.py` · `9d24c510ff6fe0f48bfa51edceb9be1decd8bb177f8097f71f4ba1dd8b4e7a31`
