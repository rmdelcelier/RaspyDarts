#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
qrcode generator
"""

import pygame
try:
    faulty = False
    import qrcode
except:
    faulty = True
    from include import clogs
    from subprocess import Popen
    qr_log = open('logs/Qr.log', "w", 1)
    try:
        cmd = ['sudo', 'pip3', '--no-input', 'install','qrcode']
        print("Install qrcode library with pip3 ...")
        process = Popen(cmd, stdout=qr_log)
        process.wait()
        faulty = False
    except Exception as error:
        print("Error pip3 , try pip")
        print("Install qrcode library with pip ...")
        try:
            #maybe pip
            cmd = ['sudo', 'pip', 'install','qrcode']
            process = Popen(cmd, stdout=qr_log)
            process.wait()
            faulty = False
        except Exception as error:
            print("Error pip")
    if not faulty: #vient d'etre installé on ouvre la librairie sinon on reboot
        try:
            import qrcode
        except Exception as error:
            print("Error try to reboot or see logs\\Qr.log")
            #cmd = ['sudo', 'reboot']
            #print("Rebooting...")
            #subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
from PIL import Image

# The rules of each game on the website : page.html?lang=<language>#<page>
URL_BASE = "https://raspydarts.raspyhub.fr/page.html"
LANGUAGES = ('fr', 'en', 'de', 'es', 'it', 'nl')
# Name of the file of the game (upper case) : its page
LISTE_GAMES = {
    "321_ZLIP": "321-zlip",
    "BALLTRAP": "balltrap",
    "BASEBALL": "baseball",
    "BATARD": "le-batard",
    "BERMUDA_TRIANGLE": "triangle-des-bermudes",
    "BIG6": "big-6",
    "BINGO": "bingo",
    "BOB27": "bob-27",
    "BOWLING": "bowling",
    "BULLS": "bulls",
    "BY_FIVES": "by-fives",
    "CASTLE": "castle",
    "CHALLENGE": "challenge",
    "CHAOS": "chaos",
    "CHTI_501": "chti-501",
    "COLOR": "color",
    "CONQUER": "conquer",
    "CRICKET": "cricket",
    "DRAGON": "dragon",
    "DUEL": "duel",
    "DUNGEON": "dungeon",
    "FIESTA": "fiesta",
    "FIGHTERS": "fighters",
    "FOOTBALL": "football",
    "GAMEOFGOOSE": "jeu-de-loie",
    "GOLF": "golf",
    "HANGMAN": "hangman",
    "HIGH_SCORE": "high-score",
    "HORSE": "horse",
    "HO_ONE": "ho-one",
    "INCENDIE": "incendie",
    "KAPITAL": "kapital",
    "KILLER": "killer",
    "KINITO": "kinito",
    "LOW_SCORE": "low-score",
    "MICKEY": "mickey-mouse",
    "MORPION": "tic-tac-toe",
    "OTHELLO": "othello",
    "PINGPONG": "ping-pong",
    "PRACTICE": "practice",
    "PUISSANCE4": "puissance-4",
    "PUNCH-OUT": "punch-out",
    "PURSUIT": "pursuit",
    "RISK": "risk",
    "ROBIN_DRINK": "robin-des-boissons",
    "ROBIN_STRIP": "robin-stripteaseur",
    "ROUND_THE_CLOCK": "round-the-clock",
    "ROUTINE": "routine",
    "SABOTAGE": "sabotage",
    "SCRAM_CRICKET": "scram-cricket",
    "SHANGHAI": "shanghai",
    "SHOOT-OUT": "shoot-out",
    "SIMON": "simon",
    "SLIDER": "slider",
    "SNOOKER": "snooker",
    "SWITCH": "switch",
    "TARGET": "target",
    "TENNIS": "tennis",
    "TOWER": "tower",
    "TREASURE": "treasure-hunt",
    "UP_DOWN_COUNT_UP": "up-and-down-count-up",
    "VOLEUR": "voleur",
    "YAHTZYDARTS": "yahtzydarts",
    }

class Qrcoder:
    def __init__(self,url = None, color = 'black', bgcolor = 'white' ):
        self.logo = None
        self.url = url
        self.color = color
        self.bgcolor = bgcolor
        self.qrsize = 150
        self.transparent = False
        self.tcolor = (5,5,5)
        

        
    def set_transparent(self, choix = False):
        self.transparent = choix
        
    def set_qrsize(self,taille = 150):
        self.qrsize = taille
        
    def set_color(self,color = 'black', bgcolor = 'white'):
        self.color = color
        self.bgcolor = bgcolor
        
    def scale_logo(self,taille = 60):
        width_pcent = taille/ float(self.logo.size[0])
        heigth = int( float(self.logo.size[1]) * float(width_pcent) )
        self.logo = self.logo.resize((taille, heigth), Image.LANCZOS)
            
    def set_url(self, game=None, lang=None):
        """Address of the rules of the game, None when it has no page"""
        if game is None:
            return None
        page = LISTE_GAMES.get(game.upper().replace(' ', '_'))
        if page is None:
            print(f"game = {game.upper()} not found in the class cqrcode")
            return None
        # Without language, the website takes the one of the phone
        query = f'?lang={lang}' if lang in LANGUAGES else ''
        return f'{URL_BASE}{query}#{page}'

    def generate(self,game = None, logo = None, size = 3, bordure = 4, lang = None):
        self.url = self.set_url(game, lang)
        if self.url is None: # no page : no code (it would lead nowhere)
            self.transparent = False
            return None
#        print(f"{game} - {logo}")
        #initialise qrcode avec ERROR_CORRECT_H car le logo va cacher une partie du code
        self.QRcode = qrcode.QRCode(box_size = int(size),border = int(bordure), error_correction=qrcode.constants.ERROR_CORRECT_H)
        if logo is not None:
            try:
                self.logo = Image.open(logo)
            except:
                self.logo = None
                
            
        self.QRcode.add_data(self.url)
        self.QRcode.make(fit = True)
        if self.transparent:    
            qrImage = self.QRcode.make_image(fill_color=self.color, back_color=self.tcolor).convert('RGB')
        else:
            qrImage = self.QRcode.make_image(fill_color=self.color, back_color=self.bgcolor).convert('RGB')
            
#        print(f"qrImage : {qrImage}")
        if qrImage.size[0] != self.qrsize :
            qrImage = qrImage.resize((self.qrsize,self.qrsize))
#            print(f"resized qrImage : {qrImage}")
        
        if self.logo is not None: #resize et centre le logo dans le qrcode
            # A quarter of the side : larger, it hides too much (one code out of four was unreadable)
            self.scale_logo(int(self.qrsize / 4))
            pos = ((qrImage.size[0] - self.logo.size[0]) // 2, (qrImage.size[1] - self.logo.size[1]) // 2)
            # The transparent parts of the logo on the color of the code (they were a black square)
            logo_image = self.logo.convert('RGBA')
            qrImage.paste(self.tcolor if self.transparent else self.bgcolor, (*pos, pos[0] + logo_image.size[0], pos[1] + logo_image.size[1]))
            qrImage.paste(logo_image, pos, logo_image)
        Surface = pygame.image.fromstring(qrImage.tobytes(), qrImage.size, qrImage.mode).convert()
        if self.transparent:
            Surface.set_colorkey(self.tcolor)
        else:
            Surface.set_colorkey(None)            
        del qrImage #libere la memoire de l'image
        self.transparent = False #ne pas memoriser le choix
        return Surface
        