# Kit „Thema per KI“ für RaspyDarts

Mit diesem Kit können Sie eine KI (ChatGPT, Claude, Gemini…) um ein Thema bitten: Farben, Platz und Form der Schaltflächen, Bilder und Piktogramme der Schaltflächen, Spielsymbole, Bilder von „Welcher Spieltyp?“, Spielerkacheln, fester oder animierter Hintergrund, Menümusik. Die Bildschirme sind für eine Anzeige im Querformat eingestellt.

1. `PROMPT.md` öffnen und „Meine Wünsche“ ausfüllen.
2. Die ganze Zip-Datei an die KI senden, mit dem Text von `PROMPT.md` als Nachricht. Nur die Anweisungen für die KI sind auf Französisch: sie antwortet Ihnen in Ihrer Sprache. Für Musik in den Menüs auch Ihre Dateien beifügen (MP3, OGG, WAV oder FLAC).
3. Die Zip-Datei des Themas, das sie erstellt, herunterladen, ohne sie zu öffnen. Auf einen USB-Stick kopieren oder über das Netzwerk mit FileZilla oder WinSCP in den persönlichen Ordner des Automaten senden (SFTP, Server `raspydarts.local`, Port 22, Benutzername und Passwort des Automaten, Ordner `/home/raspydarts`).
4. Am Automaten: Parameter > Bildschirme bearbeiten > Thema importieren, dann den USB-Stick oder „Persönlicher Ordner“ öffnen und die Zip-Datei wählen.
5. Zum Nachbessern der KI Fotos oder Bildschirmfotos des Automaten zeigen.

Nötig ist RaspyDarts @VERSION@ oder neuer, mit dem Thema „sombre“ (von Anfang an installiert): das neue Thema übernimmt daraus seine Töne, seine Videos und die Bilder, die es nicht neu zeichnet.

Um ein Thema selbst zu prüfen: `python outils/verifier.py <Ordner des Themas>` (Python, PyYAML und Pillow). Die Meldungen sind auf Französisch: ERREUR heißt zu korrigieren, ATTENTION heißt anzusehen. Sie können sie der KI schicken, die sie Ihnen erklärt.
