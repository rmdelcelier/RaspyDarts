# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
import json
import os
import pygame

from include import cemoji
from include import cfonts
from include import cpaths
from include import cvideos

# Dans le dossier du joueur (~/.raspydarts), avec ses scores et sa configuration
DATA_FILE = cpaths.trophies_file()
EVENING_SESSION_FILE = os.path.join(os.path.dirname(DATA_FILE), "session_stats.json")


def average_ppd(stats, game):
    """
    PPD moyen du joueur à ce jeu (0.0 s'il n'y a jamais joué).
    Les parties jouées depuis que chaque fléchette est comptée une seule fois (10/2026) sont dans
    moyenne_ppd_<jeu> ; avant, moyenne_ppr_<jeu> : un vrai PPR en Ho-One, à peu près le PPD
    ailleurs (fléchettes comptées 1 à 3 fois selon le jeu). Il reste affiché tant que le joueur
    n'a pas rejoué à ce jeu.
    """
    if f"moyenne_ppd_{game}" in stats:
        return stats[f"moyenne_ppd_{game}"]
    legacy = stats.get(f"moyenne_ppr_{game}", stats.get(f"ppr_moyen_{game}", 0.0))
    return legacy / 3.0 if game == "ho-one" else legacy


def journal_figures(name, game):
    """Les chiffres d'un joueur à ce jeu dans le journal des parties (include/cjournal.py), None s'il n'y a pas joué"""
    try:
        from include import cjournal    # pylint: disable=import-outside-toplevel
        figures = cjournal.game_figures(name, game)
    except Exception:    # pylint: disable=broad-except
        return None
    return figures if figures and figures.get("darts") else None


def player_average_ppd(name, game):
    """
    PPD moyen d'un joueur (nom sans tenir compte de la casse) à ce jeu, 0.0 si inconnu : celui du journal des
    parties (points / fléchettes de toutes ses parties) dès qu'il y en a, sinon l'ancienne moyenne
    """
    figures = journal_figures(name, game)
    if figures is not None and figures.get("family") == "x01":
        return round(figures["points"] / figures["darts"], 2)
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return 0.0
    for p_name, content in data.items():
        if p_name.strip().lower() == name.strip().lower() and isinstance(content, dict):
            return average_ppd(content.get("stats", {}), game)
    return 0.0


def player_average_mpr(name, game):
    """
    MPR moyen d'un joueur (nom sans tenir compte de la casse) à ce jeu, 0.0 si inconnu : celui du journal des
    parties dès qu'il y en a (marques × 3 / fléchettes), sinon moyenne_mpr_<jeu> (avant mpr_moyen_<jeu>)
    """
    figures = journal_figures(name, game)
    if figures is not None and figures.get("mpr") is not None:
        return figures["mpr"]
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return 0.0
    for p_name, content in data.items():
        if p_name.strip().lower() == name.strip().lower() and isinstance(content, dict):
            stats = content.get("stats", {})
            try:
                return float(stats.get(f"moyenne_mpr_{game}", stats.get(f"mpr_moyen_{game}", 0.0)))
            except (TypeError, ValueError):
                return 0.0
    return 0.0


def player_entry(data, player_name):
    """
    La fiche d'un joueur dans data (players_data.json), créée au besoin : la même quelles que soient les majuscules
    et les espaces autour de son nom, comme les statistiques du jour et l'écran des statistiques. (Avant, « DIMITRI »
    et « Dimitri » avaient deux fiches : la journée les réunissait, l'écran des statistiques générales ne montrait
    que la première, les parties comptées dans l'autre y manquaient.) Plusieurs fiches au même nom : réunies dans la première.
    """
    from include import cplayersdata    # pylint: disable=import-outside-toplevel
    clean = str(player_name).strip()
    keys = [key for key in data if not key.startswith('_') and cplayersdata.same(key, clean) and isinstance(data[key], dict)]
    if not keys:
        keys = [clean]
        data[clean] = {}
    for other in keys[1:]:
        data[keys[0]] = cplayersdata.merged_entry(data[keys[0]], data.pop(other))
    entry = data[keys[0]]
    entry.setdefault("trophies", [])
    entry.setdefault("stats", {})
    return entry


# --- AJOUT SESSION SOIRÉE (session_stats.json) ---
# Une session par jour : elle repart à zéro au premier lancer d'un nouveau jour, qui commence à 6 h
# (une soirée qui passe minuit reste la même session)
SESSION_DAY_START_HOUR = 6


def session_day(when=None):
    """Le jour de session d'une date (datetime, ou texte « AAAA-MM-JJ HH:MM ») : la veille avant 6 h"""
    if when is None:
        when = datetime.now()
    elif isinstance(when, str):
        try:
            when = datetime.strptime(when.strip()[:16], "%Y-%m-%d %H:%M")
        except ValueError:
            return None
    return (when - timedelta(hours=SESSION_DAY_START_HOUR)).date()


def is_current_session(data):
    """True si la session lue a été commencée le jour de session d'aujourd'hui"""
    return isinstance(data, dict) and session_day(str(data.get("started_at") or "")) == session_day()


def new_session_data():
    """Une session vide commencée maintenant"""
    now = datetime.now()
    return {"session_id": now.strftime("%Y%m%d_%H%M%S"), "started_at": now.strftime("%Y-%m-%d %H:%M"),
            "last_update": now.strftime("%Y-%m-%d %H:%M"), "players": {}}


# --- JOURNÉES PASSÉES (stats_jour/AAAA-MM-JJ.json) ---
# La session d'un jour fini est rangée là au premier lancer du jour suivant, et gardée le temps du
# réglage stats_days_kept de Personnalisation du jeu (0 : toujours)
STATS_DAYS_DIR = os.path.join(os.path.dirname(DATA_FILE), "stats_jour")
STATS_DAYS_DEFAULT = 90
STATS_DAYS_CHOICES = ('30', '90', '365', '0')


def stats_days_kept():
    """Le nombre de jours gardés (réglage stats_days_kept de raspydarts.cfg) ; 0 : toujours"""
    try:
        with open(cpaths.config_file(), "r", encoding="utf-8") as f:
            for line in f:
                key, sep, value = line.partition(":")
                if sep and key.strip() == "stats_days_kept":
                    return max(0, int(value.strip()))
    except (OSError, ValueError):
        pass
    return STATS_DAYS_DEFAULT


def session_has_players(data):
    """True si la session a au moins un joueur avec une partie ou une statistique"""
    players = data.get("players") if isinstance(data, dict) else None
    return isinstance(players, dict) and any(
        isinstance(entry, dict) and entry.get("stats") for entry in players.values())


def day_file(day):
    """Le fichier d'une journée passée (day : « AAAA-MM-JJ »)"""
    return os.path.join(STATS_DAYS_DIR, f"{day}.json")


def archive_session(data):
    """Range la session d'un autre jour dans stats_jour (si elle a des joueurs), puis élague"""
    if not session_has_players(data):
        return
    day = session_day(str(data.get("started_at") or ""))
    if day is None or day == session_day():
        return
    try:
        os.makedirs(STATS_DAYS_DIR, exist_ok=True)
        tmp_path = f"{day_file(day.isoformat())}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        os.replace(tmp_path, day_file(day.isoformat()))
    except Exception as e:
        print(f"[ERREUR] Archivage de la session du {day} : {e}")
    prune_stats_days()


def stats_days():
    """Les journées passées gardées, de la plus récente à la plus ancienne (« AAAA-MM-JJ »)"""
    try:
        names = os.listdir(STATS_DAYS_DIR)
    except OSError:
        return []
    days = []
    for name in names:
        stem, ext = os.path.splitext(name)
        try:
            if ext == ".json" and datetime.strptime(stem, "%Y-%m-%d"):
                days.append(stem)
        except ValueError:
            continue
    return sorted(days, reverse=True)


def prune_stats_days():
    """Efface les journées plus anciennes que le réglage (rien si « toujours »)"""
    kept = stats_days_kept()
    if kept <= 0:
        return
    limit = session_day() - timedelta(days=kept)
    for day in stats_days():
        if datetime.strptime(day, "%Y-%m-%d").date() < limit:
            try:
                os.remove(day_file(day))
            except OSError:
                pass


def load_stats_day(day):
    """La session d'une journée passée ; une session vide si elle n'existe plus"""
    try:
        with open(day_file(day), "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("players"), dict):
            return data
    except (OSError, ValueError):
        pass
    return {"session_id": "", "started_at": "", "last_update": "", "players": {}}


def delete_stats_day(day):
    """Efface une journée passée"""
    try:
        os.remove(day_file(day))
    except OSError:
        pass


def _load_session_if_exists():
    """La session du jour ; une nouvelle (écrite au premier enregistrement) s'il n'y en a pas ou si elle date d'un autre jour
    (celle d'un autre jour est alors rangée dans les journées passées)"""
    if os.path.exists(EVENING_SESSION_FILE):
        try:
            with open(EVENING_SESSION_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and isinstance(data.get("players"), dict):
                if is_current_session(data):
                    return data
                archive_session(data)
        except Exception as e:
            print(f"[AVERTISSEMENT] Lecture session_stats.json impossible : {e}")
    return new_session_data()


def _save_session_if_active(session):
    if not isinstance(session, dict):
        return
    tmp_path = f"{EVENING_SESSION_FILE}.tmp"
    try:
        os.makedirs(os.path.dirname(EVENING_SESSION_FILE), exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(session, f, indent=4, ensure_ascii=False)
        os.replace(tmp_path, EVENING_SESSION_FILE)
    except Exception as e:
        print(f"[ERREUR] Sauvegarde session_stats.json : {e}")
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass


def _get_or_init_session_player_stats(session, player_name):
    players = session.setdefault("players", {})
    p_clean = str(player_name).strip()
    existing_key = next((k for k in players.keys() if k.strip().lower() == p_clean.lower()), None)
    if existing_key is None:
        existing_key = p_clean
        players[existing_key] = {"stats": {}}
    elif not isinstance(players[existing_key], dict):
        players[existing_key] = {"stats": {}}
    return players[existing_key].setdefault("stats", {})


def record_session_dart_stat(player_name, stat_name, increment=1):
    if not in_stats(player_name):
        return
    session = _load_session_if_exists()
    if session is None:
        return
    p_stats = _get_or_init_session_player_stats(session, player_name)
    p_stats[stat_name] = p_stats.get(stat_name, 0) + increment
    session["last_update"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    _save_session_if_active(session)


# Les fléchettes de chaque joueur depuis le début de la partie (ou depuis la fin de manche enregistrée) : rangées
# dans les statistiques du jour sous le jeu (simples_<jeu>, doubles_<jeu>...) quand sa fin est enregistrée ;
# avant, l'écran du jour montrait pour chaque jeu les totaux de toute la journée
GAME_DARTS = {}
GAME_DART_KINDS = ("simples", "doubles", "triples", "bulls", "miss")


def _game_dart(player_name, kind):
    counts = GAME_DARTS.setdefault(str(player_name).strip().lower(), {})
    counts[kind] = counts.get(kind, 0) + 1


def record_session_game_end(player_name, game_key, is_winner):
    darts = GAME_DARTS.pop(str(player_name).strip().lower(), {})
    if not in_stats(player_name):
        return
    session = _load_session_if_exists()
    if session is None:
        return
    p_stats = _get_or_init_session_player_stats(session, player_name)
    p_stats["total_parties_jouees"] = p_stats.get("total_parties_jouees", 0) + 1
    p_stats[f"parties_jouees_{game_key}"] = p_stats.get(f"parties_jouees_{game_key}", 0) + 1
    for kind in GAME_DART_KINDS:
        p_stats[f"{kind}_{game_key}"] = p_stats.get(f"{kind}_{game_key}", 0) + darts.get(kind, 0)

    if is_winner:
        p_stats["wins"] = p_stats.get("wins", 0) + 1
        p_stats[f"victoire_{game_key}"] = p_stats.get(f"victoire_{game_key}", 0) + 1
    else:
        p_stats["losses"] = p_stats.get("losses", 0) + 1
        p_stats[f"defaite_{game_key}"] = p_stats.get(f"defaite_{game_key}", 0) + 1

    session["last_update"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    _save_session_if_active(session)


# Variable globale pour stocker l'instance d'affichage Pygame
_DISPLAY_INSTANCE = None

def init_trophy_display(display_instance):
    """Permet de lier l'affichage de Pygame au module des trophées pour les pop-ups."""
    global _DISPLAY_INSTANCE
    _DISPLAY_INSTANCE = display_instance

def sound_volume():
    """
    Volume des sons du jeu (réglage du volume × multiplicateur des sons, comme Screen.play_sound) :
    le son des trophées et le plouf étaient joués au volume maximal, quel que soit le réglage
    """
    display = _DISPLAY_INSTANCE
    try:
        return max(0.0, min(1.0, int(display.sound_volume) / 100))
    except (AttributeError, TypeError, ValueError):
        return 1.0

def wait_while(condition, longest):
    """Attend la fin de condition() (longest secondes au plus) ; une fléchette, une touche ou un clic coupe l'attente."""
    rpi = getattr(_DISPLAY_INSTANCE, 'rpi', None)
    if rpi is not None and hasattr(rpi, 'wait_while'):
        return rpi.wait_while(condition, longest)
    return None

def play_trophy_sound():
    """Joue l'effet sonore du trophée sans superposition si un son est déjà en cours."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 4096)
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        sound_path = os.path.normpath(os.path.join(script_dir, "..", "sounds", "trophees.ogg"))
        
        if os.path.exists(sound_path):
            channel = pygame.mixer.Channel(7)
            if channel.get_busy():
                return
            share = _DISPLAY_INSTANCE.sound_share('trophy') if _DISPLAY_INSTANCE is not None else 1.0
            if not share or not sound_volume():
                # (a family at 0, or the volume of the game at 0 : nothing is started)
                return
            # Not over the announcement of the dart : its end waited (3 seconds at the most) ;
            # a dart, a key or a click cuts the wait : no sound then, the trophy is shown later
            if wait_while(pygame.mixer.get_busy, 3):
                return False

            sound = pygame.mixer.Sound(sound_path)
            sound.set_volume(sound_volume() * share)
            channel.play(sound)
        else:
            print(f"[AVERTISSEMENT] Fichier audio introuvable : {sound_path}")
            
    except Exception as e:
        print(f"[AVERTISSEMENT] Impossible de lire le son du trophée : {e}")

def show_trophy_popup(trophy_id):
    """Affiche un pop-up visuel temporaire du trophée débloqué au centre de l'écran."""
    if not _DISPLAY_INSTANCE or not hasattr(_DISPLAY_INSTANCE, 'screen'):
        return

    try:
        screen = _DISPLAY_INSTANCE.screen
        screen_w = screen.get_width()
        screen_h = screen.get_height()

        # Dimensions et position du pop-up (centré sur l'écran)
        popup_w = int(screen_w * 0.65)
        popup_h = int(screen_h * 0.22)
        popup_x = (screen_w - popup_w) // 2
        popup_y = (screen_h - popup_h) // 2  # Centrage vertical exact

        # Surface du pop-up avec fond sombre et semi-transparent
        popup_surface = pygame.Surface((popup_w, popup_h))
        popup_surface.set_alpha(240)
        popup_surface.fill((25, 28, 36))

        screen.blit(popup_surface, (popup_x, popup_y))
        # Cadre doré élégant
        pygame.draw.rect(screen, (255, 215, 0), (popup_x, popup_y, popup_w, popup_h), 4)

        # Polices de texte ajustées à la taille du pop-up
        font_title = cfonts.font(popup_h * 0.30)
        font_desc = cfonts.font(popup_h * 0.25, bold=True)

        # Le titre et le nom du trophée dans la langue de la borne (trophees.py : traductions,
        # noms) ; sans lui, l'identifiant du trophée
        title_text = "🏆 NOUVEAU TROPHÉE ! 🏆"
        clean_name = str(trophy_id).replace("_", " ")
        try:
            import trophees    # pylint: disable=import-outside-toplevel
            translate = getattr(getattr(_DISPLAY_INSTANCE, 'lang', None), 'translate', None)
            if translate is not None:
                trophees.set_translator(translate)
            title_text = trophees.tr(title_text)
            found = next((trophy for trophy in trophees.ALL_TROPHIES if trophy.get("id") == trophy_id), None)
            if found is not None:
                clean_name = trophees.trophy_text(found.get("name") or clean_name)
        except Exception as error:    # pylint: disable=broad-except
            print("[TROPHÉE] nom non traduit :", error)
        # Les coupes en emoji (police Noto Color Emoji ; sans elle, le titre seul, sans carre)
        title_surf = cemoji.render(font_title, title_text, (255, 215, 0))
        desc_surf = font_desc.render(clean_name, True, (255, 255, 255))

        # Écran vertical, nom long : le texte réduit à la largeur du cadre
        room = popup_w - int(popup_h * 0.2)
        title_surf, desc_surf = (surf if surf.get_width() <= room else
                                 pygame.transform.smoothscale(surf.convert_alpha(), (room, surf.get_height() * room // surf.get_width()))
                                 for surf in (title_surf, desc_surf))

        # Centrage des textes à l'intérieur du pop-up
        screen.blit(title_surf, (popup_x + (popup_w - title_surf.get_width()) // 2, popup_y + int(popup_h * 0.20)))
        screen.blit(desc_surf, (popup_x + (popup_w - desc_surf.get_width()) // 2, popup_y + int(popup_h * 0.58)))

        pygame.display.update()
        
        # Petite pause pour laisser le temps au joueur de lire (1,5 seconde)
        pygame.time.wait(1500)

    except Exception as e:
        print(f"[ERREUR] Affichage du pop-up trophée : {e}")

# The trophies unlocked, not shown yet : the rules of the games unlock them while they count a dart,
# before it is announced
PENDING = []


def announce_trophy(trophy_id):
    """Le trophée gardé pour après l'annonce de la fléchette (show_pending_trophies)."""
    if trophy_id not in PENDING:
        PENDING.append(trophy_id)


def show_pending_trophies():
    """Les trophées gardés : leur son et leur fenêtre, une fois la vidéo de la fléchette finie."""
    if not PENDING:
        return
    if wait_while(cvideos.playing, 12):
        # A dart, a key or a click : not over the video of the dart, the trophies are shown at the next
        # chance (they are kept)
        return
    while PENDING:
        if play_trophy_sound() is False:
            return
        show_trophy_popup(PENDING.pop(0))


def save_unlocked_trophy(player_name, trophy_id):
    """Enregistre un trophée pour un joueur dans players_data.json s'il ne l'a pas déjà."""
    if not counted(player_name):
        return
    if not os.path.exists(DATA_FILE):
        data = {}
    else:
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}

    entry = player_entry(data, player_name)

    if trophy_id not in entry["trophies"]:
        entry["trophies"].append(trophy_id)
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
                
            announce_trophy(trophy_id)
            print(f"[TROPHÉE] Nouveau trophée débloqué pour {player_name} : {trophy_id}")
        except Exception as e:
            print(f"[ERREUR] Impossible d'enregistrer le trophée : {e}")

def update_player_stat_and_check(player_name, stat_name, increment=1, thresholds=None):
    """Met à jour une statistique globale et ne débloque que le trophée le plus élevé atteint."""
    if not in_stats(player_name):
        return
    if not os.path.exists(DATA_FILE):
        data = {}
    else:
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}

    entry = player_entry(data, player_name)

    old_val = entry["stats"].get(stat_name, 0)
    current_val = old_val + increment
    entry["stats"][stat_name] = current_val

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"[ERREUR] Impossible de sauvegarder les stats : {e}")

    newly_unlocked = []

    if thresholds:
        triggered_thresholds = []
        for limit, trophy_id in thresholds.items():
            if old_val < limit <= current_val:
                if trophy_id not in entry["trophies"]:
                    triggered_thresholds.append((limit, trophy_id))
        
        if triggered_thresholds:
            max_limit, max_trophy_id = max(triggered_thresholds, key=lambda x: x[0])
            save_unlocked_trophy(player_name, max_trophy_id)
            newly_unlocked.append(max_trophy_id)

    return newly_unlocked

'''
def check_cricket_mickey_mark(player, darts, game):
    """Vérifie les marques au Cricket/Mickey : tous les trophées de la volée enregistrés proprement en une seule fois."""
    if not counted(player):
        return []
    if not darts or not game:
        return []

    def clean_dart_format(d):
        if d is None:
            return 'MISS'
        s = str(d).upper().strip()
        if s in ['SB', '25']:
            return 'SB'
        if s in ['DB', '50']:
            return 'DB'
        if s in ['MISS', '0', '-1', '']:
            return 'MISS'
        if s.startswith(('S', 'D', 'T', 'MISS')):
            return s
        if s.isdigit():
            return f"S{s}"
        return s

    clean_darts = [clean_dart_format(d) for d in darts[:3]]
    if not clean_darts:
        return []

    game_headers = getattr(game, "headers", [])
    valid_targets = {str(h).upper() for h in game_headers}
    game_logo = getattr(game, "logo", "Cricket").upper()
    
    volley_marks = {}

    for dart in clean_darts:
        marks = 0
        target_name = ""

        if dart in ('SB', 'DB'):
            if 'B' in valid_targets or '25' in valid_targets or '50' in valid_targets:
                target_name = "BULL"
                marks = 2 if dart == 'DB' else 1
        else:
            for prefix, multiplier in [('T', 3), ('D', 2), ('S', 1)]:
                if dart.startswith(prefix):
                    num_str = dart.replace(prefix, '')
                    if num_str in valid_targets:
                        target_name = num_str
                        marks = multiplier
                    break

        if marks > 0 and target_name:
            volley_marks[target_name] = volley_marks.get(target_name, 0) + marks

    prefix_stat = "cricket" if "CRICKET" in game_logo else "mickey"
    p_name = getattr(player, "name", str(player))

    print(f"[DEBUG CRICKET] Vollee analysée : {clean_darts} -> Marks par cible : {volley_marks}")

    trophies_to_unlock = []

    for target_name, total_marks in volley_marks.items():
        stat_key = f"{prefix_stat}_marks_{target_name}"
        update_player_stat_and_check(p_name, stat_name=stat_key, increment=total_marks, thresholds=None)
        
        if 3 <= total_marks <= 9:
            trophy_id = f"{total_marks}_MARK_{game_logo}"
            print(f"[DEBUG CRICKET] Trophée éligible pour la cible {target_name} ({total_marks} marks) : {trophy_id}")
            if trophy_id not in trophies_to_unlock:
                trophies_to_unlock.append(trophy_id)

    print(f"[DEBUG CRICKET] Liste finale des trophées à débloquer : {trophies_to_unlock}")

    if trophies_to_unlock:
        if not os.path.exists(DATA_FILE):
            data = {}
        else:
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}

        entry = player_entry(data, p_name)

        new_added = False
        for trophy_id in trophies_to_unlock:
            if trophy_id not in entry["trophies"]:
                entry["trophies"].append(trophy_id)
                new_added = True

        if new_added:
            try:
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                print(f"[TROPHÉES] Nouveaux trophées enregistrés pour {p_name} : {trophies_to_unlock}")
                
                for trophy_id in trophies_to_unlock:
                    announce_trophy(trophy_id)
            except Exception as e:
                print(f"[ERREUR] Impossible d'enregistrer les trophées de marques : {e}")

    return trophies_to_unlock
'''

def check_cricket_mickey_mark(player, darts, game):
    """Vérifie les marques au Cricket/Mickey : tous les trophées de la volée enregistrés proprement en une seule fois."""
    if not counted(player):
        return []
    if not darts or not game:
        return []

    def clean_dart_format(d):
        if d is None:
            return 'MISS'
        s = str(d).upper().strip()
        if s in ['SB', '25']:
            return 'SB'
        if s in ['DB', '50']:
            return 'DB'
        if s in ['MISS', '0', '-1', '']:
            return 'MISS'
        if s.startswith(('S', 'D', 'T', 'MISS')):
            return s
        if s.isdigit():
            return f"S{s}"
        return s

    clean_darts = [clean_dart_format(d) for d in darts[:3]]
    if not clean_darts:
        return []

    game_headers = getattr(game, "headers", [])
    valid_targets = {str(h).upper() for h in game_headers}
    game_logo = getattr(game, "logo", "Cricket").upper()
    
    volley_marks = {}

    for dart in clean_darts:
        marks = 0
        target_name = ""

        if dart in ('SB', 'DB'):
            if 'B' in valid_targets or '25' in valid_targets or '50' in valid_targets:
                target_name = "BULL"
                marks = 2 if dart == 'DB' else 1
        else:
            for prefix, multiplier in [('T', 3), ('D', 2), ('S', 1)]:
                if dart.startswith(prefix):
                    num_str = dart.replace(prefix, '')
                    if num_str in valid_targets:
                        target_name = num_str
                        marks = multiplier
                    break

        if marks > 0 and target_name:
            volley_marks[target_name] = volley_marks.get(target_name, 0) + marks

    prefix_stat = "cricket" if "CRICKET" in game_logo else "mickey"
    p_name = getattr(player, "name", str(player))

    print(f"[DEBUG CRICKET] Vollee analysée : {clean_darts} -> Marks par cible : {volley_marks}")

    trophies_to_unlock = []

    # 1. Vérification des trophées de marques classiques (3 marks, 6 marks, etc.)
    for target_name, total_marks in volley_marks.items():
        stat_key = f"{prefix_stat}_marks_{target_name}"
        update_player_stat_and_check(p_name, stat_name=stat_key, increment=total_marks, thresholds=None)
        
        if 3 <= total_marks <= 9:
            trophy_id = f"{total_marks}_MARK_{game_logo}"
            print(f"[DEBUG CRICKET] Trophée éligible pour la cible {target_name} ({total_marks} marks) : {trophy_id}")
            if trophy_id not in trophies_to_unlock:
                trophies_to_unlock.append(trophy_id)

    # 2. Vérification spécifique du WHITE HORSE au Cricket/Mickey (3 triples distincts dans la volée)
    triples = [d for d in clean_darts if d and d.startswith('T')]
    if len(triples) == 3:
        triple_nums = [d[1:] for d in triples]
        if len(set(triple_nums)) == 3:  # 3 triples avec des numéros différents
            if "WHITE_HORSE" not in trophies_to_unlock:
                trophies_to_unlock.append("WHITE_HORSE")
                print(f"[DEBUG CRICKET] Trophée White Horse éligible !")

    print(f"[DEBUG CRICKET] Liste finale des trophées à débloquer : {trophies_to_unlock}")

    if trophies_to_unlock:
        if not os.path.exists(DATA_FILE):
            data = {}
        else:
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}

        entry = player_entry(data, p_name)

        new_added = False
        for trophy_id in trophies_to_unlock:
            if trophy_id not in entry["trophies"]:
                entry["trophies"].append(trophy_id)
                new_added = True

        if new_added:
            try:
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                print(f"[TROPHÉES] Nouveaux trophées enregistrés pour {p_name} : {trophies_to_unlock}")
                
                for trophy_id in trophies_to_unlock:
                    announce_trophy(trophy_id)
            except Exception as e:
                print(f"[ERREUR] Impossible d'enregistrer les trophées de marques : {e}")

    return trophies_to_unlock


def check_routine_level_trophies(player, drill_id, success):
    """Routine : un trophée par défi réussi (ROUTINE_NV1 à ROUTINE_NV35)."""
    if not counted(player):
        return
    if not success:
        return
    try:
        level = int(drill_id)
    except (TypeError, ValueError):
        return
    if 1 <= level <= 35:
        save_unlocked_trophy(player.name, f"ROUTINE_NV{level}")


def check_ho_one_finish_trophies(player, game_type, total_darts_used, winning_dart=None):
    """Vérifie les trophées spécifiques de fin de partie Ho-One."""
    if not counted(player):
        return
    if winning_dart and winning_dart.startswith('D'):
        try:
            num = winning_dart.replace('D', '')
            trophy_id = f"HO_ONE_FINIR_PAR_D{num}"
            save_unlocked_trophy(player.name, trophy_id)
        except Exception as e:
            print(f"[ERREUR] Finition Ho-One double : {e}")

    if game_type == 301:
        thresholds_301 = {6: "HO_ONE_301_6_DARTS", 7: "HO_ONE_301_7_DARTS", 8: "HO_ONE_301_8_DARTS", 9: "HO_ONE_301_9_DARTS", 12: "HO_ONE_301_12_DARTS"}
        if total_darts_used in thresholds_301:
            save_unlocked_trophy(player.name, thresholds_301[total_darts_used])
    elif game_type == 501:
        thresholds_501 = {9: "HO_ONE_501_9_DARTS", 10: "HO_ONE_501_10_DARTS", 11: "HO_ONE_501_11_DARTS", 12: "HO_ONE_501_12_DARTS", 15: "HO_ONE_501_15_DARTS"}
        if total_darts_used in thresholds_501:
            save_unlocked_trophy(player.name, thresholds_501[total_darts_used])

def check_and_unlock_trophies(player, darts):
    """Vérifie et met à jour les stats et trophées basés sur une volée de fléchettes."""
    if not counted(player):
        return
    p_name = getattr(player, "name", getattr(player, "ident", str(player)))

    if not darts or len(darts) < 3:
        return

    def clean_dart_format(d):
        if d is None:
            return 'MISS'
        s = str(d).upper().strip()
        if s in ['SB', '25']:
            return 'SB'
        if s in ['DB', '50']:
            return 'DB'
        if s in ['MISS', '0', '-1', '']:
            return 'MISS'
        if s.startswith(('S', 'D', 'T', 'MISS')):
            return s
        if s.isdigit():
            return f"S{s}"
        return s

    clean_darts = [clean_dart_format(d) for d in darts[:3]]
    dart1, dart2, dart3 = clean_darts[0], clean_darts[1], clean_darts[2]

    def parse_dart(d):
        if d == 'MISS': return 0
        s = str(d).upper()
        if s == 'SB': return 25
        if s == 'DB': return 50
        try:
            mult = 1
            if s.startswith('T'):
                mult = 3
                num_str = s[1:]
            elif s.startswith('D'):
                mult = 2
                num_str = s[1:]
            elif s.startswith('S'):
                mult = 1
                num_str = s[1:]
            else:
                num_str = s
            return int(num_str) * mult
        except:
            return 0

    sorted_darts = sorted(clean_darts, key=parse_dart)
    somme = sum(parse_dart(d) for d in clean_darts)

    if all(x == 'T20' for x in clean_darts):
        save_unlocked_trophy(p_name, "MAXIMUM_TON_80")
    elif all(x == 'S6' for x in clean_darts):
        save_unlocked_trophy(p_name, "DEVIL")
    elif all(x == 'T6' for x in clean_darts):
        save_unlocked_trophy(p_name, "TRIPLE_DEVIL")
    elif sorted_darts == ['S1', 'S5', 'S20']:
        save_unlocked_trophy(p_name, "BREAKFAST")
    elif sorted_darts == ['T1', 'T5', 'T20']:
        save_unlocked_trophy(p_name, "CHAMPAGNE_BREAKFAST")
    elif dart1 and dart1.startswith('T') and dart2 and dart2.startswith('T') and dart3 and dart3.startswith('T'):
        save_unlocked_trophy(p_name, "ROUND_OF_TERMS")
    elif all(x == 'S1' for x in clean_darts):
        save_unlocked_trophy(p_name, "BUCKET_OF_NAILS")
    elif sorted_darts == ['S5', 'S12', 'S20']:
        save_unlocked_trophy(p_name, "NOT_OLD")
    elif all(x == 'MISS' for x in clean_darts):
        save_unlocked_trophy(p_name, "MISS")
    elif all(x == 'DB' for x in clean_darts):
        save_unlocked_trophy(p_name, "BLACK_HAT_THREE_IN_THE_BLACK")
    elif all(x == 'SB' for x in clean_darts):
        save_unlocked_trophy(p_name, "RED_HAT")
    elif all(x in ['SB', 'DB'] for x in clean_darts):
        save_unlocked_trophy(p_name, "HAT_TRICK")
    elif all(x == dart1 for x in clean_darts) and dart1 not in ['MISS', '']:
        save_unlocked_trophy(p_name, "THREE_IN_A_BED")
        
    if dart3 and dart3 in ['T20', 'T19', 'T18', 'T17']:
        save_unlocked_trophy(p_name, "BAIL_OUT")

    if 'T20' in clean_darts:
        save_unlocked_trophy(p_name, "LIPSTICK")

    for i in range(1, 21):
        if all(x == f"D{i}" for x in clean_darts):
            save_unlocked_trophy(p_name, f"DOUBLE_3X_D{i}")
        if all(x == f"T{i}" for x in clean_darts):
            save_unlocked_trophy(p_name, f"TRIPLE_3X_T{i}")

    score_trophies = {
        22: "SWAN_LAKE", 33: "FEATHERS", 45: "BAG_O_NUTS", 66: "ROUTE_66",
        69: "HAPPY_MEAL", 77: "SUNSET_STRIP", 88: "2_FAT_LADIES", 95: "BABY_TON",
        100: "TON", 110: "TON_10", 120: "TON_20", 130: "TON_30", 140: "TON_40",
        150: "TON_50", 160: "TON_60", 170: "TON_70", 180: "TON_80"
    }
    
    if somme in score_trophies:
        save_unlocked_trophy(p_name, score_trophies[somme])
    
    if 100 < somme < 150:
        save_unlocked_trophy(p_name, "LOW_TON")
    elif 150 < somme < 180:
        save_unlocked_trophy(p_name, "HIGH_TON")

# La fin de la partie en cours enregistrée par le jeu (check_game_end_stats / check_team_game_end_stats) ;
# sinon la boucle principale l'enregistre (record_game_end_if_missing) : 38 jeux ne l'appelaient pas, leurs parties
# n'étaient pas comptées
GAME_END_RECORDED = False


# Les joueurs de la partie qui ne sont pas comptés : robots, fantômes, joueurs des autres bornes d'une partie en
# ligne (ils ont leurs statistiques ailleurs) ; noms en minuscules
NOT_COUNTED = set()


# La partie en cours comptée dans les statistiques (game_started) : sinon ses trophées seuls (ceux d'une volée,
# d'un coup ; pas ceux des paliers, qui sont des compteurs)
STATS_COUNTED = True


def in_stats(player):
    """Le joueur compté et la partie dans les statistiques : ses compteurs, ses statistiques du jour"""
    return STATS_COUNTED and counted(player)


def counted(player):
    """Le joueur (objet ou nom) compté dans les statistiques et les trophées de la borne"""
    name = getattr(player, "name", player)
    if getattr(player, "computer", False) or str(name).startswith("[GhosT]"):
        return False
    return str(name).strip().lower() not in NOT_COUNTED


def game_started(not_counted=(), stats=True):
    """
    Une nouvelle partie commence : sa fin n'est pas encore enregistrée ; not_counted : les noms de ses joueurs
    qui ne sont pas comptés (robots, fantômes, joueurs des autres bornes) ; stats : False, une partie hors
    statistiques (écran des joueurs : Statistiques Non) : ses trophées gagnés, rien dans les statistiques
    """
    global GAME_END_RECORDED, STATS_COUNTED
    GAME_END_RECORDED = False
    STATS_COUNTED = bool(stats)
    # (a trophy of a game left before it was shown : not in this one)
    PENDING.clear()
    GAME_DARTS.clear()
    NOT_COUNTED.clear()
    NOT_COUNTED.update(str(name).strip().lower() for name in not_counted)


def record_game_end_if_missing(players, winner, game_name):
    """La fin de la partie enregistrée par la boucle principale si le jeu ne l'a pas fait lui-même"""
    if not GAME_END_RECORDED:
        check_game_end_stats(players, winner, game_name)


def check_game_end_stats(players, winner, game_name):
    """Enregistre proprement les statistiques de fin de partie individuelle et déclenche les trophées de victoires."""
    global GAME_END_RECORDED
    if not players:
        return
    GAME_END_RECORDED = True
    if not STATS_COUNTED:
        # Une partie hors statistiques (écran des joueurs) : ni ses comptes ni ses victoires
        return

    game_key = str(game_name).strip().lower().replace(" ", "_")
    is_cricket_like = game_key in ["cricket", "mickey"]

    if not os.path.exists(DATA_FILE):
        data = {}
    else:
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except:
            data = {}

    if "_global_stats" not in data:
        data["_global_stats"] = {}
    
    data["_global_stats"]["total_machine_parties"] = data["_global_stats"].get("total_machine_parties", 0) + 1
    game_real_count_key = f"parties_reelles_{game_key}"
    data["_global_stats"][game_real_count_key] = data["_global_stats"].get(game_real_count_key, 0) + 1

    winner_name = getattr(winner, "name", winner) if winner else None
    victory_thresholds = {10: "WINNER_10", 50: "WINNER_50", 100: "WINNER_100", 250: "WINNER_250"}

    for player in players:
        if not counted(player):
            continue
        p_name = getattr(player, "name", player)

        entry = player_entry(data, p_name)

        p_stats = entry["stats"]

        p_stats["total_parties_jouees"] = p_stats.get("total_parties_jouees", 0) + 1
        parties_ce_jeu_key = f"parties_jouees_{game_key}"
        p_stats[parties_ce_jeu_key] = p_stats.get(parties_ce_jeu_key, 0) + 1
        parties_ce_jeu = p_stats[parties_ce_jeu_key]

        ppd_actuel = float(player.show_ppd()) if hasattr(player, "show_ppd") else 0.0

        mpr_actuel = 0.0
        if is_cricket_like and hasattr(player, "show_mpr"):
            try: mpr_actuel = float(player.show_mpr())
            except: pass

        if is_cricket_like:
            cumul_mpr = p_stats.get(f"cumul_mpr_{game_key}", 0.0) + mpr_actuel
            p_stats[f"cumul_mpr_{game_key}"] = cumul_mpr
            p_stats[f"moyenne_mpr_{game_key}"] = round(cumul_mpr / parties_ce_jeu, 2)
        else:
            # PPD of the darts counted once (10/2026) : own count of games, the PPR before were
            # computed on darts counted 1 to 3 times depending on the game
            parties_ppd = p_stats.get(f"parties_ppd_{game_key}", 0) + 1
            cumul_ppd = p_stats.get(f"cumul_ppd_{game_key}", 0.0) + ppd_actuel
            p_stats[f"parties_ppd_{game_key}"] = parties_ppd
            p_stats[f"cumul_ppd_{game_key}"] = cumul_ppd
            p_stats[f"moyenne_ppd_{game_key}"] = round(cumul_ppd / parties_ppd, 2)

        is_winner = bool(winner_name and p_name == winner_name)
        if is_winner:
            old_wins = p_stats.get('wins', 0)
            new_wins = old_wins + 1
            p_stats['wins'] = new_wins
            p_stats[f"victoire_{game_key}"] = p_stats.get(f"victoire_{game_key}", 0) + 1

            for limit, trophy_id in victory_thresholds.items():
                if new_wins >= limit:
                    if trophy_id not in entry["trophies"]:
                        entry["trophies"].append(trophy_id)
                        announce_trophy(trophy_id)
                        print(f"[TROPHÉE] Nouveau trophée débloqué pour {p_name} : {trophy_id}")
        else:
            p_stats['losses'] = p_stats.get('losses', 0) + 1
            p_stats[f"defaite_{game_key}"] = p_stats.get(f"defaite_{game_key}", 0) + 1

        record_session_game_end(p_name, game_key, is_winner)

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[STATS FIN DE PARTIE] Jeu : {game_name} | Enregistrées avec succès.")
    except Exception as e:
        print(f"[ERREUR] Sauvegarde globale fin de partie : {e}")

def check_team_game_end_stats(players, winning_players, game_name):
    """Enregistre proprement les statistiques de fin de partie en équipe et déclenche les trophées."""
    global GAME_END_RECORDED
    if not players:
        return
    GAME_END_RECORDED = True
    if not STATS_COUNTED:
        # Une partie hors statistiques (écran des joueurs) : ni ses comptes ni ses victoires
        return

    game_key = str(game_name).strip().lower().replace(" ", "_")
    is_cricket_like = game_key in ["cricket", "mickey"]
    winning_names_set = {getattr(w, "name", w) for w in winning_players} if winning_players else set()

    if not os.path.exists(DATA_FILE):
        data = {}
    else:
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except:
            data = {}

    if "_global_stats" not in data:
        data["_global_stats"] = {}
    
    data["_global_stats"]["total_machine_parties"] = data["_global_stats"].get("total_machine_parties", 0) + 1
    game_real_count_key = f"parties_reelles_{game_key}"
    data["_global_stats"][game_real_count_key] = data["_global_stats"].get(game_real_count_key, 0) + 1

    victory_thresholds = {10: "WINNER_10", 50: "WINNER_50", 100: "WINNER_100", 250: "WINNER_250"}

    for player in players:
        if not counted(player):
            continue
        p_name = getattr(player, "name", player)

        entry = player_entry(data, p_name)

        p_stats = entry["stats"]

        p_stats["total_parties_jouees"] = p_stats.get("total_parties_jouees", 0) + 1
        parties_ce_jeu_key = f"parties_jouees_{game_key}"
        p_stats[parties_ce_jeu_key] = p_stats.get(parties_ce_jeu_key, 0) + 1
        parties_ce_jeu = p_stats[parties_ce_jeu_key]

        ppd_actuel = float(player.show_ppd()) if hasattr(player, "show_ppd") else 0.0

        mpr_actuel = 0.0
        if is_cricket_like and hasattr(player, "show_mpr"):
            try: mpr_actuel = float(player.show_mpr())
            except: pass

        if is_cricket_like:
            cumul_mpr = p_stats.get(f"cumul_mpr_{game_key}", 0.0) + mpr_actuel
            p_stats[f"cumul_mpr_{game_key}"] = cumul_mpr
            p_stats[f"moyenne_mpr_{game_key}"] = round(cumul_mpr / parties_ce_jeu, 2)
        else:
            # PPD of the darts counted once (10/2026) : own count of games, the PPR before were
            # computed on darts counted 1 to 3 times depending on the game
            parties_ppd = p_stats.get(f"parties_ppd_{game_key}", 0) + 1
            cumul_ppd = p_stats.get(f"cumul_ppd_{game_key}", 0.0) + ppd_actuel
            p_stats[f"parties_ppd_{game_key}"] = parties_ppd
            p_stats[f"cumul_ppd_{game_key}"] = cumul_ppd
            p_stats[f"moyenne_ppd_{game_key}"] = round(cumul_ppd / parties_ppd, 2)

        is_winner = (p_name in winning_names_set)
        if is_winner:
            old_wins = p_stats.get('wins', 0)
            new_wins = old_wins + 1
            p_stats['wins'] = new_wins
            p_stats[f"victoire_{game_key}"] = p_stats.get(f"victoire_{game_key}", 0) + 1

            for limit, trophy_id in victory_thresholds.items():
                if new_wins >= limit:
                    if trophy_id not in entry["trophies"]:
                        entry["trophies"].append(trophy_id)
                        announce_trophy(trophy_id)
                        print(f"[TROPHÉE] Nouveau trophée débloqué pour {p_name} : {trophy_id}")
        else:
            p_stats['losses'] = p_stats.get('losses', 0) + 1
            p_stats[f"defaite_{game_key}"] = p_stats.get(f"defaite_{game_key}", 0) + 1

        record_session_game_end(p_name, game_key, is_winner)

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[STATS FIN DE PARTIE ÉQUIPE] Jeu : {game_name} | Enregistrées avec succès.")
    except Exception as e:
        print(f"[ERREUR] Sauvegarde globale fin de partie équipe : {e}")

# La fléchette en cours comptée par le jeu (process_single_dart) ; sinon la boucle principale la compte
# (record_dart_if_missing) : 37 jeux ne le faisaient pas (Color, Tower, Switch, Castle, Ping-pong...), leurs parties
# étaient dans les statistiques mais pas leurs fléchettes, leurs simples, doubles, triples, bulls et ratées
DART_RECORDED = False


def snapshot():
    """
    Les statistiques telles qu'elles sont avant la fléchette qui vient (fiches des joueurs, journée, fantômes) :
    gardées avec la sauvegarde des joueurs (Game.backup_round), remises par Retour (restore) ; avant, une
    fléchette annulée restait comptée (fléchettes, trophées, victoire)
    """
    from include import cghost    # pylint: disable=import-outside-toplevel
    files = {}
    for path in (DATA_FILE, EVENING_SESSION_FILE):
        try:
            with open(path, "rb") as f:
                files[path] = f.read()
        except OSError:
            files[path] = None
    ghosts = {}
    try:
        folder = cghost.ghost_dir()
        for name in os.listdir(folder):
            if name.endswith(".jsonl"):
                ghosts[os.path.join(folder, name)] = os.path.getsize(os.path.join(folder, name))
    except OSError:
        pass
    return {"files": files, "ghosts": ghosts, "game_darts": {name: dict(counts) for name, counts in GAME_DARTS.items()}}


def restore(saved):
    """Les statistiques remises comme avant la fléchette annulée (voir snapshot)"""
    from include import cghost    # pylint: disable=import-outside-toplevel
    if not saved:
        return
    for path, content in saved["files"].items():
        try:
            if content is None:
                if os.path.exists(path):
                    os.remove(path)
                continue
            with open(f"{path}.tmp", "wb") as f:
                f.write(content)
            os.replace(f"{path}.tmp", path)
        except OSError as e:
            print(f"[ERREUR] Retour : {path} pas remis ({e})")
    try:
        folder = cghost.ghost_dir()
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            if not name.endswith(".jsonl"):
                continue
            size = saved["ghosts"].get(path)
            if size is None:
                os.remove(path)
            elif os.path.getsize(path) > size:
                # (raccourci entre-temps pour ne garder que les dernières : laissé tel quel s'il est plus court)
                with open(path, "r+b") as f:
                    f.truncate(size)
    except OSError:
        pass
    GAME_DARTS.clear()
    GAME_DARTS.update({name: dict(counts) for name, counts in saved["game_darts"].items()})


def dart_thrown():
    """Une fléchette (touchée ou ratée) va être traitée par le jeu : elle n'est pas encore comptée"""
    global DART_RECORDED
    DART_RECORDED = False


def record_dart_if_missing(player, dart):
    """La fléchette comptée par la boucle principale si le jeu ne l'a pas fait lui-même"""
    if not DART_RECORDED:
        process_single_dart(player, dart)


def process_single_dart(player, dart):
    """Traite une fléchette unique dès son impact."""
    if not counted(player):
        return
    global DART_RECORDED
    if dart is None:
        return
    DART_RECORDED = True
    
    clean_dart = str(dart).upper()
    
    update_player_stat_and_check(
        player.name, 
        "total_darts", 
        increment=1, 
        thresholds={100: "FLECHES_LANCEES_100", 500: "FLECHES_LANCEES_500", 1000: "FLECHES_LANCEES_1000", 2500: "FLECHES_LANCEES_2500"}
    )
    record_session_dart_stat(player.name, "total_darts", 1)
    
    if clean_dart in ('0', 'MISS', '-1'):
        update_player_stat_and_check(player.name, "misses_count", 1)
        record_session_dart_stat(player.name, "misses_count", 1)
        _game_dart(player.name, "miss")
    elif clean_dart == 'SB':
        update_player_stat_and_check(player.name, "sbulls_count", 1, {10: "BULLS_10", 50: "BULLS_50", 100: "BULLS_100"})
        record_session_dart_stat(player.name, "sbulls_count", 1)
        _game_dart(player.name, "bulls")
    elif clean_dart == 'DB':
        update_player_stat_and_check(player.name, "dbulls_count", 1, {10: "DBULLS_10", 50: "DBULLS_50", 100: "DBULLS_100"})
        record_session_dart_stat(player.name, "dbulls_count", 1)
        _game_dart(player.name, "bulls")
    elif clean_dart.startswith('D'):
        update_player_stat_and_check(player.name, "doubles_count", 1, {10: "TOUCH_DOUBLE_10", 50: "TOUCH_DOUBLE_50", 100: "TOUCH_DOUBLE_100"})
        record_session_dart_stat(player.name, "doubles_count", 1)
        _game_dart(player.name, "doubles")
    elif clean_dart.startswith('T'):
        update_player_stat_and_check(player.name, "triples_count", 1, {10: "TOUCH_TRIPLE_10", 50: "TOUCH_TRIPLE_50", 100: "TOUCH_TRIPLE_100"})
        record_session_dart_stat(player.name, "triples_count", 1)
        _game_dart(player.name, "triples")
    elif clean_dart.startswith('S'):
        update_player_stat_and_check(player.name, "singles_count", 1)
        record_session_dart_stat(player.name, "singles_count", 1)
        _game_dart(player.name, "simples")
