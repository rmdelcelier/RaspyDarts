import time
import pygame
from include.cscreen import ENTER_KEYS, ESCAPE_KEYS, UP_KEYS, DOWN_KEYS


def chtimiss_menu(screen):
    from include.cchtimiss import ChtiMISSConfig
    from include.cautodartsmenu import button
    try:
        c = ChtiMISSConfig()
    except Exception as error:
        screen.message(["ChtiMISS : capteur indisponible", str(error)], 3500, screen.colorset['menu-ko'], 'middle', 'big')
        return
    w, h = screen.res['x'], screen.res['y']
    colors = screen.colorset
    selected = 0

    def page(lines):
        screen.display_background()
        screen.menu_header('ChtiMISS')
        for i, line in enumerate(lines):
            screen.blit_text(str(line), int(w*.05), int(h*(.23+i*.09)), int(w*.9), int(h*.08), colors['menu-text-white'])
        screen.update_screen()
        pygame.event.pump()

    def wait(seconds, label):
        for remaining in range(seconds, 0, -1):
            page([label, f"Depart dans {remaining} secondes"])
            time.sleep(1)

    def measure(label, count):
        results = []
        for i in range(count):
            title = f"{label} - {i+1}/{count}"
            wait(5, title)
            page([title, "LANCEZ MAINTENANT !", "Mesure : 5 secondes"])
            peak = c.mesurer_choc(5)
            results.append(peak)
            page([title, f"Amplitude : {peak:.1f} mV"])
            time.sleep(2)
        return results

    def nettoyer_entrees():
        pygame.event.pump()
        pygame.event.clear([
            pygame.KEYDOWN,
            pygame.KEYUP,
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP,
            pygame.FINGERDOWN,
            pygame.FINGERUP
        ])

    def test(mode):
        ancien_etat = screen.rpi.target_enabled
        screen.rpi.target_enabled = False
        try:
            nettoyer_entrees()
            effectuer_test(mode)
        finally:
            nettoyer_entrees()
            screen.rpi.target_enabled = ancien_etat

    def effectuer_test(mode):
        wait(5, "Calibration du repos : ne pas toucher la borne")
        page(["Calibration du repos - 5 secondes"])
        reference, noise = c.calibrer(5)
        if mode == 'calibration':
            target = measure('CIBLE', 3)
            wood = measure('BOIS', 3)
            threshold = c.proposer_seuil(noise, target + wood)
            page([f"Bruit : {noise:.1f} mV", f"Cible : {target}", f"Bois : {wood}", f"Seuil propose : {threshold} mV" if threshold is not None else "Calibration non valide"])
            page(["Retirez les flechettes",
                  "Validation dans 5 secondes"])
            time.sleep(5)
            nettoyer_entrees()
            if threshold is not None and screen.popup_yes_no(f"Enregistrer le seuil de {threshold} mV ?", title='ChtiMISS'):
                c.regler_seuil(threshold)
                c.sauvegarder()
            elif threshold is None:
                time.sleep(5)
        else:
            peaks = measure(mode, 3 if mode != 'AUDIO' else 1)
            screen.message([f"{mode} : {peaks} mV", f"Bruit : {noise:.1f} mV - Seuil : {c.seuil:g} mV"], 5000, None, 'middle', 'big')

    try:
        while True:
            sensitivity = max(0, min(100, round((40-c.seuil)/.35)))
            labels = ["Activation : " + ('OUI' if c.configuration.get('active') else 'NON'), f"Sensibilite : {sensitivity}% ({c.seuil:g} mV)", "Calibration automatique", "Test cible ED110", "Test bois", "Test audio", "Reglages d'origine", f"Delai de retrait : {c.configuration.get('retrait', 10)} s", "Retour"]
            screen.display_background()
            screen.menu_header('ChtiMISS', 'Capteur I2C - 0x48')
            zones = {}
            for i, label in enumerate(labels):
                rect = pygame.Rect(int(w*.15), int(h*(.17+i*.087)), int(w*.7), int(h*.072))
                button(screen, rect, label, i == selected)
                zones[i] = tuple(rect)
            screen.update_screen()
            key = screen.rpi.listen_inputs(['arrows','fx'], ['escape','enter','space','single-click','PLAYERBUTTON','BACKUPBUTTON'], timeout=1000)
            clicked = screen.is_clicked(zones, key)
            if clicked is not False and clicked is not None:
                selected, key = clicked, 'enter'
            if key in ESCAPE_KEYS or key == 'escape':
                return
            if key in UP_KEYS:
                selected = (selected-1)%len(labels)
            elif key in DOWN_KEYS:
                selected = (selected+1)%len(labels)
            elif key in ENTER_KEYS + ['space']:
                try:
                    if selected == 0:
                        c.configuration['active'] = not c.configuration.get('active')
                        c.sauvegarder()
                    elif selected == 1:
                        value = screen.slider('Sensibilite (%)', sensitivity, 0, 100)
                        if value != 'escape':
                            c.regler_sensibilite(value)
                            c.sauvegarder()
                    elif selected == 2:
                        test('calibration')
                    elif selected in (3,4,5):
                        test({3:'CIBLE',4:'BOIS',5:'AUDIO'}[selected])
                    elif selected == 6:
                        if screen.popup_yes_no('Restaurer les reglages ? ', title='ChtiMISS'):
                            c.configuration['active'] = False
                            c.regler_seuil(12)
                            c.configuration["retrait"] = 10
                            c.antirebond = .3
                            c.sauvegarder()
                    elif selected == 7:
                        value = screen.slider("Delai de retrait (s)", max(1, min(30, int(c.configuration.get("retrait", 10)))), 1, 30)
                        if value != "escape":
                            c.configuration["retrait"] = int(value)
                            c.sauvegarder()
                    else:
                        return
                except Exception as error:
                    screen.message(["Erreur ChtiMISS", str(error)], 3500, colors['menu-ko'], 'middle', 'big')
    finally:
        c.fermer()
