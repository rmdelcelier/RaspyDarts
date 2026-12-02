"""
Images fixes des fonds animes pour le configurateur de menus (docs/configurateur-menus.html) :
chaque scene (sa couleur Auto) et chaque effet (sur fond transparent, a poser sur le fond), tires du
jeu (include/ceffects.py) comme les ecrans dessines par le jeu les montrent (cbgchooser.still_of).
Il faut pygame (par exemple dans WSL) : python3 docs/generer_fonds_animes.py
A relancer quand une scene ou un effet change.
"""
import os
import random
import sys

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import pygame  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from include import ceffects  # noqa: E402

TARGET = os.path.join(ROOT, 'docs', 'assets', 'animated')
SIZE = (960, 540)
LOGO = os.path.join(ROOT, 'images', 'boot_logo.png')
# La couleur des boutons choisis du theme clair (la couleur « Thème »)
ACCENT = (255, 200, 0)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    os.makedirs(TARGET, exist_ok=True)
    for name in os.listdir(TARGET):
        os.remove(os.path.join(TARGET, name))
    random.seed(4)
    for name in ceffects.SCENES:
        if name == 'none':
            continue
        scene = ceffects.make_scene(name, SIZE, LOGO, theme_color=ACCENT)
        picture = scene.background()
        # (le moment montre par les ecrans dessines par le jeu)
        scene.step(0.6)
        scene.draw(picture)
        pygame.image.save(picture, os.path.join(TARGET, f'scene-{name}.jpg'))
    for name in ceffects.EFFECTS:
        if name == 'none':
            continue
        effect = ceffects.make(name, SIZE, theme_color=ACCENT)
        for _ in range(40):
            effect.step(0.1)
        picture = pygame.Surface(SIZE, pygame.SRCALPHA)
        effect.draw(picture)
        pygame.image.save(picture, os.path.join(TARGET, f'effect-{name}.png'))
    total = sum(os.path.getsize(os.path.join(TARGET, name)) for name in os.listdir(TARGET))
    print(f"{len(os.listdir(TARGET))} images, {total // 1024} ko dans docs/assets/animated")


if __name__ == '__main__':
    main()
