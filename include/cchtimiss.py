
# ChtiMISS V0.1 - 100% Chti

import smbus
import time


class ChtiMISS:

    def __init__(self, seuil=12, adresse=0x48):
        self.bus = smbus.SMBus(1)
        self.adresse = adresse
        self.seuil = seuil
        self.reference = 0
        self.actif = True
        self.dernier_impact = float("-inf")
        self.antirebond = 0.300

        self.bus.write_i2c_block_data(
            self.adresse, 0x01, [0xC2, 0xE3]
        )
        time.sleep(0.1)

    def lire(self):
        data = self.bus.read_i2c_block_data(
            self.adresse, 0x00, 2
        )
        return int.from_bytes(
            bytes(data), "big", signed=True
        ) * 0.000125

    def calibrer(self, duree=5):
        mesures = []
        debut = time.monotonic()

        while time.monotonic() - debut < duree:
            mesures.append(self.lire())

        self.reference = sum(mesures) / len(mesures)

        bruit = max(
            abs(v - self.reference)
            for v in mesures
        ) * 1000

        return self.reference, bruit

    def amplitude(self):
        return abs(self.lire() - self.reference) * 1000

    def regler_seuil(self, seuil):
        self.seuil = max(1, float(seuil))

    def activer(self):
        self.actif = True

    def desactiver(self):
        self.actif = False

    def detecter(self):
        if not self.actif:
            return False

        amplitude = self.amplitude()
        maintenant = time.monotonic()

        if amplitude >= self.seuil:
            if maintenant - self.dernier_impact >= self.antirebond:
                self.dernier_impact = maintenant
                return True

        return False

    def tester(self, duree=15):
        debut = time.monotonic()
        maximum = 0

        while time.monotonic() - debut < duree:
            pic = 0
            fenetre = time.monotonic()

            while time.monotonic() - fenetre < 0.1:
                pic = max(pic, self.amplitude())

            maximum = max(maximum, pic)

            if pic >= self.seuil:
                print(f"IMPACT : {pic:.1f} mV")

        return maximum

    def fermer(self):
        self.bus.close()


# ChtiMISS V0.2 - Detection en arriere-plan

import threading
import queue


class ChtiMISSAuto(ChtiMISS):

    def __init__(self, seuil=12, adresse=0x48):
        super().__init__(seuil, adresse)
        self.impacts = queue.Queue(maxsize=100)
        self.arret = threading.Event()
        self.thread = None
        self.actif = False
        self.erreur = None
        self.calibre = False

    def calibrer(self, duree=5):
        if self.thread and self.thread.is_alive():
            raise RuntimeError("Arreter la detection avant calibration")
        resultat = super().calibrer(duree)
        self.calibre = True
        return resultat

    def demarrer(self):
        if not self.calibre:
            raise RuntimeError("Calibration necessaire")
        if self.thread and self.thread.is_alive():
            return

        self.arret.clear()
        self.erreur = None
        self.thread = threading.Thread(
            target=self.surveillance,
            daemon=True
        )
        self.thread.start()

    def surveillance(self):
        try:
            while not self.arret.is_set():

                if not self.actif:
                    time.sleep(0.01)
                    continue

                amplitude = self.amplitude()
                maintenant = time.monotonic()

                if amplitude >= self.seuil:
                    if maintenant - self.dernier_impact >= self.antirebond:
                        self.dernier_impact = maintenant

                        try:
                            self.impacts.put_nowait({
                                "temps": maintenant,
                                "amplitude": round(amplitude, 1)
                            })
                        except queue.Full:
                            pass

                time.sleep(0.0002)

        except OSError as e:
            self.erreur = str(e)
            self.actif = False

    def lire_impact(self):
        try:
            return self.impacts.get_nowait()
        except queue.Empty:
            return None

    def vider(self):
        while self.lire_impact() is not None:
            pass

    def activer(self):
        self.vider()
        self.dernier_impact = float("-inf")
        self.actif = True

    def desactiver(self):
        self.actif = False
        self.vider()

    def stopper(self):
        self.actif = False
        self.arret.set()

        if self.thread:
            self.thread.join()
            self.thread = None

    def fermer(self):
        self.stopper()
        super().fermer()


# ChtiMISS V0.3 - Calibration et configuration

import json
from pathlib import Path


class ChtiMISSConfig(ChtiMISSAuto):

    def __init__(self):
        self.fichier = (
            Path.home() / ".raspydarts" / "chtimiss.json"
        )
        self.configuration = {
            "active": False,
            "seuil": 12,
            "antirebond": 0.300,
            "retrait": 10
        }

        self.charger()
        super().__init__(seuil=self.configuration["seuil"])
        self.antirebond = self.configuration["antirebond"]

    def charger(self):
        if self.fichier.exists():
            try:
                self.configuration.update(
                    json.loads(self.fichier.read_text())
                )
            except (OSError, ValueError):
                print("Configuration invalide")

    def sauvegarder(self):
        self.configuration["seuil"] = self.seuil
        self.configuration["antirebond"] = self.antirebond

        self.fichier.parent.mkdir(
            parents=True, exist_ok=True
        )

        temporaire = self.fichier.with_suffix(".tmp")
        temporaire.write_text(
            json.dumps(self.configuration, indent=4)
        )
        temporaire.replace(self.fichier)

    def regler_sensibilite(self, pourcentage):
        pourcentage = max(0, min(100, float(pourcentage)))
        self.seuil = round(40 - pourcentage * 0.35, 1)
        return self.seuil

    def proposer_seuil(self, bruit, impacts):
        if not impacts:
            return None

        minimum = min(impacts)
        bas = max(5, bruit * 2)
        haut = minimum * 0.8

        if bas >= haut:
            return None

        return round(max(bas, min(12, haut)), 1)

    def mesurer_choc(self, duree=3):
        if self.thread and self.thread.is_alive():
            raise RuntimeError("Arreter la surveillance")

        if not self.calibre:
            raise RuntimeError("Calibration necessaire")

        debut = time.monotonic()
        maximum = 0

        while time.monotonic() - debut < duree:
            maximum = max(maximum, self.amplitude())

        return round(maximum, 1)
