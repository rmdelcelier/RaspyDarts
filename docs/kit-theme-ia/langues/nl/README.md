# Kit „thema met AI” van RaspyDarts

Met deze kit kun je een AI (ChatGPT, Claude, Gemini…) om een thema vragen: kleuren, plaats en vorm van de knoppen, afbeeldingen en pictogrammen van de knoppen, pictogrammen van de spellen, afbeeldingen van „Welk speltype?”, spelertegels, stilstaande of geanimeerde achtergrond, menumuziek. De schermen zijn ingesteld voor een scherm in liggende stand.

1. Open `PROMPT.md` en vul „Mijn wensen” in.
2. Stuur de hele zip naar de AI, met de tekst van `PROMPT.md` als bericht. Alleen de instructies voor de AI zijn in het Frans: hij antwoordt je in je eigen taal. Wil je muziek in de menu's, voeg dan ook je bestanden toe (MP3, OGG, WAV of FLAC).
3. Download de zip van het thema dat hij maakt, zonder hem te openen. Kopieer hem op een USB-stick, of stuur hem via het netwerk met FileZilla of WinSCP naar de persoonlijke map van de kast (SFTP, host `raspydarts.local`, poort 22, gebruikersnaam en wachtwoord van de kast, map `/home/raspydarts`).
4. Op de kast: Parameters > Schermen bewerken > Thema importeren, open dan de USB-stick of „Persoonlijke map” en kies de zip.
5. Laat de AI voor verbeteringen foto's of schermafbeeldingen van de kast zien.

Je hebt RaspyDarts @VERSION@ of nieuwer nodig, met het thema „sombre” (standaard geïnstalleerd): het nieuwe thema haalt daar zijn geluiden, zijn video's en de afbeeldingen die het niet opnieuw tekent.

Om zelf een thema te controleren: `python outils/verifier.py <map van het thema>` (Python, PyYAML en Pillow). De meldingen zijn in het Frans: ERREUR betekent verbeteren, ATTENTION betekent bekijken. Je kunt ze aan de AI geven, die ze je uitlegt.
