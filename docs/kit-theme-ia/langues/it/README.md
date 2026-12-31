# Kit «tema con l'IA» di RaspyDarts

Questo kit permette di chiedere un tema a un'IA (ChatGPT, Claude, Gemini…): colori, posizione e forma dei pulsanti, immagini dei pulsanti e pittogrammi, icone dei giochi, immagini di «Che tipo di gioco?», tessere dei giocatori, sfondo fisso o animato, musica dei menu. Gli schermi sono regolati per una visualizzazione in orizzontale.

1. Apri `PROMPT.md` e compila «I miei desideri».
2. Invia l'intero zip all'IA, con il testo di `PROMPT.md` come messaggio. Solo le istruzioni per l'IA sono in francese: ti risponderà nella tua lingua. Per avere la musica nei menu, allega anche i tuoi file (MP3, OGG, WAV o FLAC).
3. Recupera lo zip del tema che fabbrica, senza aprirlo. Copialo su una chiavetta USB, o invialo in rete con FileZilla o WinSCP nella cartella personale della macchina (SFTP, host `raspydarts.local`, porta 22, nome utente e password della macchina, cartella `/home/raspydarts`).
4. Sulla macchina: Parametri > Modifica schermi > Importare un tema, poi apri la chiavetta USB o «Cartella personale» e scegli lo zip.
5. Per i ritocchi, mostra all'IA foto o catture della macchina.

Serve RaspyDarts @VERSION@ o successivo, con il tema «sombre» (installato di serie): il nuovo tema ne prende i suoni, i video e le immagini che non ridisegna.

Per controllare un tema da solo: `python outils/verifier.py <cartella del tema>` (Python, PyYAML e Pillow). I suoi messaggi sono in francese: ERREUR significa da correggere, ATTENTION da guardare. Puoi incollarli all'IA, che te li spiegherà.
