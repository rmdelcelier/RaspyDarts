# RaspyDarts “theme by AI” kit

With this kit you can ask an AI (ChatGPT, Claude, Gemini…) for a theme: colours, position and shape of the buttons, button pictures and pictograms, game icons, pictures of “What kind of game?”, player tiles, still or animated background, menu music. The screens are set for a landscape display.

1. Open `PROMPT.md` and fill in “My wishes”.
2. Send the whole zip to the AI, with the text of `PROMPT.md` as the message. Only the instructions for the AI are in French: it will answer you in your language. To have music in the menus, attach your files as well (MP3, OGG, WAV or FLAC).
3. Get the zip of the theme it makes, without opening it. Copy it onto a USB stick, or send it over the network with FileZilla or WinSCP to the home folder of the cabinet (SFTP, host `raspydarts.local`, port 22, user name and password of the cabinet, folder `/home/raspydarts`).
4. On the cabinet: Settings > Edit screens > Import a theme, then open the USB stick or “Home folder” and choose the zip.
5. For changes, show the AI photos or screenshots of the cabinet.

You need RaspyDarts @VERSION@ or later, with the “sombre” theme (installed from the start): the new theme takes from it its sounds, its videos, and the pictures it does not redraw.

To check a theme yourself: `python outils/verifier.py <theme folder>` (Python, PyYAML and Pillow). Its messages are in French: ERREUR means to be corrected, ATTENTION means to be looked at. You can paste them to the AI, which will explain them to you.
