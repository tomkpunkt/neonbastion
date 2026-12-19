# NEON BASTION · Afterglow

Verteidige deinen Reaktor gegen endlose Angriffswellen. Der Kern zielt und feuert von selbst. Du kannst einzelne Gegner markieren, Angriffe abfangen und zwischen den Wellen deine Waffen ausbauen.

**Spielen** – Lade den Branch `dev/afterglow` herunter, entpacke ihn und öffne `index.html` in einem aktuellen Browser. Grafik, Schriftzug, Symbole und Sound entstehen lokal. Die Datei funktioniert offline ohne Installation oder Build-Schritt. Im Menü kannst du zwischen Deutsch und Englisch wechseln.

## Reaktoren

| Reaktor | Startausrüstung | Spielweise |
| --- | --- | --- |
| Vector | Zwei parallele Geschosse pro Salve | Nutze jede vierte Salve, um mehrere Gegner in einer Linie zu treffen. |
| Flux | Tesla und ein garantierter Kettenblitz bei jedem dritten Treffer mit einem weiteren Ziel in Reichweite | Markiere Gegner in dichten Gruppen. Plasma lässt die Blitze zusätzlich Feuer legen. |
| Halo | Zwei Orbitalklingen und ein regenerierender Schild | Lass die Klingen den Nahbereich sichern und nimm entfernte Ziele ins Visier. |

## Steuerung

| Aktion | Maus oder Touch | Tastatur |
| --- | --- | --- |
| Ziel markieren, +35 % Projektilschaden | Gegner antippen, zum Lösen erneut oder daneben tippen | |
| Frei zielen | Ziehen und halten | |
| Impuls | Impuls antippen | Q |
| Turbo | Turbo antippen | Leertaste |
| Extra verwenden oder Karte wählen | Symbol oder Karte antippen | 1, 2, 3 |
| Pause | Pausensymbol | P oder Esc |
| Ton umschalten | Lautsprechersymbol | M |

Der **Impuls** räumt feindliche Geschosse ab, stößt Gegner in der Nähe zurück und schützt den Kern kurz vor Schaden. Er lädt in sieben Spielsekunden wieder auf. Der **Turbo** lädt sich durch Abschüsse auf, verlangsamt Feinde und erhöht die eigene Feuerrate.

## Wellen und Ausbau

Nach jeder Welle regeneriert dein Kern 10 % seiner maximalen Lebenspunkte. Wähle eine von drei Karten. Nach 20 Sekunden entscheidet der Zufall. Ab Welle 2 bietet dir das Spiel alle drei Wellen eine passende Synergie oder einen Schritt zur nächsten Evolution an, sofern verfügbar. Es gibt 25 Karten, neun Synergien und acht Evolutionen. Schnelle Abschussfolgen erhöhen die Punkte pro Gegner um jeweils 5 % bis zum doppelten Wert.

| Erste Welle | Boss | Taktik |
| --- | --- | --- |
| 5 | Prisma | Der Impuls legt die rotierenden Schildsegmente für drei Spielsekunden lahm. |
| 10 | Vespa | Entscheide, wann du den Schwarmkern fokussierst und wann du die Drohnen abfängst. |
| 15 | Eclipse | Zünde den Impuls kurz vor dem Ende des Laser-Countdowns. Ein abgewehrter Strahl lädt den Turbo auf. |
| 20 | Fraktal | Halte Reserven für die beiden kleineren Kerne bereit, in die der Boss zerfällt. |

Nach Welle 20 beginnt die Abfolge in höherer Schwierigkeit erneut. Elitegegner und Bosse hinterlassen Extras. Wenn deine drei Plätze belegt sind, lädt ein weiteres Extra den Turbo auf.

## Ton und Spielstände

Der Synthwave-Soundtrack und die Effekte entstehen mit Web Audio. Kampf, Kartenwahl, Bosswellen, Turbo und Eis verändern Musik und Klangfarbe. In der Pause kannst du Musik und Effekte getrennt regeln. Beim Tabwechsel verstummt das Spiel und der Kampf pausiert.

Nach der Zerstörung deines Kerns erhältst du Chips für dauerhafte Verbesserungen von Schaden, Tempo und Leben. Ein manuell abgebrochener Lauf gibt keine Chips. Afterglow speichert Fortschritt, Rekord, Sprache und Ton separat unter `nb-ag-*` im lokalen Browserspeicher. In einer kompatiblen Claude-Artifact-Umgebung verwendet der Fortschritt zusätzlich ein eigenes privates Dokument. Deine Daten der bisherigen Fassung auf `main` bleiben erhalten.
