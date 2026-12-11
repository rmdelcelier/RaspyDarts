import pygame
import subprocess
import threading
import time

from include.cautodartsmenu import button
from include import cgranboardconfig

granboard_inputs = None



def bluetooth_status():
    try:
        result = subprocess.run(
            ["bluetoothctl", "show"],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.returncode != 0:
            return None
        return "Powered: yes" in result.stdout
    except Exception:
        return None


def granboard_menu(screen):
    from include.cscreen import (
        ESCAPE_KEYS, ENTER_KEYS,
        UP_KEYS, DOWN_KEYS
    )

    ux = screen.res['x'] / 16
    uy = screen.res['y'] / 16

    green = (50, 230, 130)
    red = (255, 80, 80)
    orange = (255, 180, 40)
    white = (255, 255, 255)

    selected = 4
    last_check = 0
    bt = None
    feedback = ""
    feedback_until = 0
    confirm_until = 0

    while True:

        if time.monotonic() - last_check > 2:
            bt = bluetooth_status()
            last_check = time.monotonic()

        active = granboard_inputs is not None

        state = getattr(
            granboard_inputs,
            "_gb_connection",
            "disconnected"
        )

        states = {
            "connected": ("CONNECTEE", green),
            "connecting": ("RECHERCHE...", orange),
            "disconnected": ("DECONNECTEE", red)
        }

        status, color = states.get(
            state, ("INCONNU", orange)
        )

        screen.display_background()
        screen.menu_header(
            "GranBoard",
            "Configuration Bluetooth"
        )

        panel = pygame.Rect(
            int(2 * ux), int(2.5 * uy),
            int(12 * ux), int(5 * uy)
        )

        surface = pygame.Surface(
            panel.size, pygame.SRCALPHA
        )
        surface.fill((0, 0, 0, 210))
        screen.screen.blit(surface, panel.topleft)

        rows = [
            ("Mode GranBoard",
             "ACTIVE" if active else "DESACTIVE",
             green if active else red),

            ("Bluetooth Raspberry",
             "ACTIF" if bt else
             "INACTIF" if bt is False else "INCONNU",
             green if bt else
             red if bt is False else orange),

            ("Etat de la cible", status, color),

            ("Adresse MAC",
             cgranboardconfig.load().get("address") or "Non configuree",
             white)
        ]

        for i, (label, value, col) in enumerate(rows):
            y = int((2.9 + i * 1.1) * uy)

            screen.blit_text(
                label, int(2.3 * ux), y,
                int(6 * ux), int(uy),
                white, align="Left"
            )

            screen.blit_text(
                value, int(8.5 * ux), y,
                int(5 * ux), int(uy), col
            )

        entries = [
            "Rechercher une GranBoard",
            "Tester les impacts",
            "Tester les LED"
        ]

        zones = {}

        mode_rect = pygame.Rect(
            int(2.2 * ux), int(2.9 * uy),
            int(11.6 * ux), int(uy)
        )

        zones[4] = tuple(mode_rect)

        pygame.draw.rect(
            screen.screen,
            orange if selected == 4 else (100, 100, 100),
            mode_rect, 2
        )

        for i, label in enumerate(entries):
            rect = pygame.Rect(
                int(3 * ux),
                int((8 + i * 1.3) * uy),
                int(10 * ux),
                int(uy)
            )

            button(
                screen, rect, label,
                selected == i,
                greyed=not (
                    (i == 0 and not active)
                    or (i in (1, 2) and active
                        and state == "connected")
                )
            )

            if ((i == 0 and not active)
                    or (i in (1, 2) and active
                        and state == "connected")):
                zones[i] = tuple(rect)

        if time.monotonic() < feedback_until:
            screen.blit_text(
                feedback,
                int(2 * ux), int(12.5 * uy),
                int(12 * ux), int(uy), orange
            )

        zones[3] = screen.display_button(
            selected == 3,
            'back', special='escape'
        )

        screen.update_screen()

        key = screen.rpi.listen_inputs(
            ['arrows', 'fx'],
            ['escape', 'enter', 'single-click', 'space'],
            timeout=500
        )

        clicked = screen.is_clicked(zones, key)

        if clicked is not False and clicked is not None:
            selected = clicked
            key = "enter"

        if key in ESCAPE_KEYS:
            return

        if key in UP_KEYS:
            selected = (selected - 1) % 5

        elif key in DOWN_KEYS:
            selected = (selected + 1) % 5

        elif key in ENTER_KEYS or key == "space":

            if selected == 3:
                return

            if selected == 0 and not active:
                address = select_granboard(screen)

                if address:
                    settings = cgranboardconfig.load()
                    settings["address"] = address
                    cgranboardconfig.save(settings)
                    feedback = "GranBoard memorisee"
                    feedback_until = time.monotonic() + 4

                confirm_until = 0
                continue

            if selected == 4:
                if not active and not cgranboardconfig.load().get("address"):
                    feedback = "Rechercher une GranBoard avant activation"
                    feedback_until = time.monotonic() + 5
                    continue

                now = time.monotonic()

                if now > confirm_until:
                    feedback = (
                        "Confirmer la desactivation ?"
                        if active else
                        "Confirmer l'activation ?"
                    )
                    feedback_until = now + 5
                    confirm_until = now + 5
                    continue

                settings = cgranboardconfig.load()
                settings["enabled"] = not active
                cgranboardconfig.save(settings)
                return "restart"

            if (selected == 1 and active
                    and state == "connected"):
                test_impacts(screen)
                continue

            if (selected == 2 and active
                    and state == "connected"):

                threading.Thread(
                    target=granboard_inputs.send_round_led,
                    daemon=True
                ).start()

                feedback = "Commande LED envoyee"
                feedback_until = time.monotonic() + 3


def select_granboard(screen):
    from include.cgranboardscan import scan
    from include.cscreen import (
        ESCAPE_KEYS, ENTER_KEYS,
        UP_KEYS, DOWN_KEYS
    )

    ux = screen.res['x'] / 16
    uy = screen.res['y'] / 16
    white = (255, 255, 255)
    green = (50, 230, 130)
    orange = (255, 180, 40)

    while True:
        screen.display_background()
        screen.menu_header(
            "GranBoard", "Recherche Bluetooth"
        )

        screen.blit_text(
            "Recherche en cours...",
            int(2 * ux), int(6 * uy),
            int(12 * ux), int(2 * uy),
            orange
        )

        screen.update_screen()

        error = False

        try:
            devices = scan(10)
        except Exception:
            devices = []
            error = True

        selected = 0
        page = 0

        while True:
            screen.display_background()
            screen.menu_header(
                "GranBoard", "Selection de la cible"
            )

            visible = devices[page * 4:page * 4 + 4]
            entries = [
                d["name"] + " - " + d["address"]
                for d in visible
            ]

            if not devices:
                screen.blit_text(
                    "Erreur Bluetooth" if error
                    else "Aucune GranBoard detectee",
                    int(2 * ux), int(4 * uy),
                    int(12 * ux), int(uy),
                    orange
                )

            if len(devices) > 4:
                entries.append("Page suivante")

            entries.append("Relancer la recherche")
            entries.append("Retour")

            zones = {}

            for i, label in enumerate(entries):
                rect = pygame.Rect(
                    int(2 * ux),
                    int((5.5 + i * 1.15) * uy),
                    int(12 * ux),
                    int(uy)
                )

                button(screen, rect, label, selected == i)
                zones[i] = tuple(rect)

            screen.update_screen()

            key = screen.rpi.listen_inputs(
                ['arrows', 'fx'],
                ['escape', 'enter', 'single-click', 'space'],
                timeout=500
            )

            clicked = screen.is_clicked(zones, key)

            if clicked is not False and clicked is not None:
                selected = clicked
                key = "enter"

            if key in ESCAPE_KEYS:
                return None

            if key in UP_KEYS:
                selected = (selected - 1) % len(entries)

            elif key in DOWN_KEYS:
                selected = (selected + 1) % len(entries)

            elif key in ENTER_KEYS or key == "space":

                if selected < len(visible):
                    return visible[selected]["address"]

                if entries[selected] == "Retour":
                    return None

                if entries[selected] == "Page suivante":
                    page = (page + 1) % ((len(devices) + 3) // 4)
                    selected = 0
                    continue

                if entries[selected] == "Relancer la recherche":
                    break


def test_impacts(screen):
    inputs = granboard_inputs

    if inputs is None:
        return

    ux = screen.res['x'] / 16
    uy = screen.res['y'] / 16

    green = (50, 230, 130)
    red = (255, 80, 80)
    orange = (255, 180, 40)
    white = (255, 255, 255)

    selected = 1

    def reset():
        with inputs.lock:
            inputs.test_history.clear()
            inputs.test_count = 0
            inputs.test_button_count = 0

    reset()

    while True:
        with inputs.lock:
            history = list(inputs.test_history)
            count = inputs.test_count
            button_count = inputs.test_button_count

        connected = inputs._gb_connection == "connected"

        hit = history[-1] if history else "---"
        points = 0
        label = hit

        if hit == "SB":
            points = 25
        elif hit == "DB":
            points = 50
        elif hit == "BTN_NEXTPLAYER":
            label = "BOUTON ROUGE"
        elif hit[1:].isdigit():
            points = int(hit[1:]) * {
                "S": 1, "D": 2, "T": 3
            }.get(hit[0], 0)

        screen.display_background()
        screen.menu_header(
            "GranBoard", "Test des impacts"
        )

        panel = pygame.Rect(
            int(2 * ux), int(2.5 * uy),
            int(12 * ux), int(10 * uy)
        )

        surface = pygame.Surface(
            panel.size, pygame.SRCALPHA
        )
        surface.fill((0, 0, 0, 220))
        screen.screen.blit(surface, panel.topleft)

        def text(value, y, height, color):
            screen.blit_text(
                str(value),
                int(2.3 * ux), int(y * uy),
                int(11.4 * ux), int(height * uy),
                color
            )

        text(
            "CIBLE CONNECTEE" if connected
            else "CIBLE DECONNECTEE",
            2.8, 0.8, green if connected else red
        )

        text("Dernier impact", 4, 0.8, white)
        text(label, 4.9, 2, green)

        text(
            str(points) + " points"
            if hit != "BTN_NEXTPLAYER"
            else "Bouton fonctionne",
            7, 1, orange
        )

        text("Impacts recus : " + str(count),
             8.3, 0.8, white)

        text(
            "Bouton rouge : " +
            ("OK (" + str(button_count) + ")"
             if button_count else "En attente"),
            9.3, 0.8,
            green if button_count else orange
        )

        text("Historique", 10.4, 0.7, white)

        short_history = [
            "BTN" if h == "BTN_NEXTPLAYER" else h
            for h in history
        ]

        text("  ".join(short_history) or "---",
             11.2, 0.8, green)

        rect = pygame.Rect(
            int(4 * ux), int(13 * uy),
            int(8 * ux), int(uy)
        )

        button(screen, rect, "Remise a zero",
               selected == 0)

        zones = {
            0: tuple(rect),
            1: screen.display_button(
                selected == 1,
                'back', special='escape'
            )
        }

        screen.update_screen()

        key = screen.rpi.listen_inputs(
            ['arrows', 'fx'],
            ['escape', 'enter', 'single-click'],
            timeout=200
        )

        clicked = screen.is_clicked(zones, key)

        if clicked is not False and clicked is not None:
            selected = clicked
            key = "enter"

        if key == "escape":
            return

        if key in ("up", "down"):
            selected = 1 - selected

        elif key == "enter":
            if selected == 1:
                return
            reset()
