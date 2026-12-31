# Kit «tema por IA» de RaspyDarts

Este kit permite pedir un tema a una IA (ChatGPT, Claude, Gemini…): colores, lugar y forma de los botones, imágenes de botones y pictogramas, iconos de los juegos, imágenes de «¿Qué tipo de juego?», fichas de los jugadores, fondo fijo o animado, música de los menús. Las pantallas están ajustadas para una visualización en horizontal.

1. Abre `PROMPT.md` y rellena «Mis deseos».
2. Envía el zip entero a la IA, con el texto de `PROMPT.md` como mensaje. Solo las instrucciones para la IA están en francés: te responderá en tu idioma. Para tener música en los menús, adjunta también tus archivos (MP3, OGG, WAV o FLAC).
3. Recupera el zip del tema que fabrica, sin abrirlo. Cópialo en una memoria USB, o envíalo por la red con FileZilla o WinSCP a la carpeta personal de la máquina (SFTP, servidor `raspydarts.local`, puerto 22, usuario y contraseña de la máquina, carpeta `/home/raspydarts`).
4. En la máquina: Parámetros > Editar pantallas > Importar un tema, luego abre la memoria USB o «Carpeta personal» y elige el zip.
5. Para los retoques, enseña a la IA fotos o capturas de la máquina.

Hace falta RaspyDarts @VERSION@ o posterior, con el tema «sombre» (instalado de origen): el nuevo tema toma de él sus sonidos, sus vídeos y las imágenes que no vuelve a dibujar.

Para controlar un tema tú mismo: `python outils/verifier.py <carpeta del tema>` (Python, PyYAML y Pillow). Sus mensajes están en francés: ERREUR significa que hay que corregirlo, ATTENTION que hay que mirarlo. Puedes pegárselos a la IA, que te los explicará.
