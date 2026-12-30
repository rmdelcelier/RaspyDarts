// Genere par docs/generer_menus.py : ne pas modifier a la main
const MENUS_DATA = {
 "defaults": {
  "version": 1,
  "resolution": "auto",
  "defaults": {
   "style": "classic",
   "layout": "list"
  },
  "styles": {
   "classic": {
    "background": {
     "color": "menu-buttons*1.5"
    },
    "text": {
     "size": "auto",
     "color": "menu-text-black",
     "align": "theme"
    }
   },
   "classic-tiles": {
    "background": {
     "color": "menu-inactive",
     "opacity": 0.08
    },
    "radius": 0.17,
    "icon": {
     "size": 1.0
    },
    "text": {
     "size": "auto",
     "color": "menu-text-black",
     "align": "theme"
    },
    "selected": {
     "background": {
      "color": "menu-selected",
      "opacity": 1.0
     }
    }
   }
  },
  "navigation": {
   "up": [
    "up",
    "btn:up",
    "dart:S20"
   ],
   "down": [
    "down",
    "btn:down",
    "dart:S3"
   ],
   "left": [
    "left",
    "btn:left",
    "dart:S11"
   ],
   "right": [
    "right",
    "btn:right",
    "dart:S6"
   ],
   "next": [],
   "previous": [],
   "validate": [
    "enter",
    "btn:game",
    "btn:validate",
    "btn:nextplayer",
    "dart:SB",
    "dart:DB"
   ],
   "back": [
    "escape",
    "btn:back",
    "btn:cancel"
   ]
  },
  "menus": {
   "main": {
    "title": "game-type-menu",
    "show_version": true,
    "buttons": [
     {
      "id": "local",
      "action": "local_game",
      "text": "game-type-local",
      "shortcut": "F1",
      "exhibition": true
     },
     {
      "id": "network",
      "action": "network",
      "text": "online-title",
      "shortcut": "F2"
     },
     {
      "id": "miscellaneous",
      "action": "menu:miscellaneous",
      "text": "miscellaneous",
      "shortcut": "F4"
     },
     {
      "id": "trophees",
      "action": "trophies",
      "text": "trophees",
      "shortcut": "F5",
      "exhibition": true
     },
     {
      "id": "gallery",
      "action": "gallery",
      "text": "gallery",
      "shortcut": "F6",
      "exhibition": true
     },
     {
      "id": "mp3",
      "action": "mp3",
      "text": "music-player",
      "exhibition": true
     },
     {
      "id": "infos",
      "action": "infos",
      "shortcut": "F9",
      "visible": false
     },
     {
      "id": "restart",
      "action": "restart",
      "shortcut": "F11",
      "visible": false
     },
     {
      "id": "quit",
      "action": "desktop",
      "text": "back-to-desktop",
      "shortcut": "F12",
      "space_before": 1.5
     },
     {
      "id": "shutdown",
      "action": "shutdown",
      "text": "exit",
      "shortcut": "escape",
      "space_before": 0.5,
      "confirm": "realy-stop"
     }
    ]
   },
   "miscellaneous": {
    "title": "parameters",
    "info": [
     "ips",
     "rpi_version",
     "version"
    ],
    "remember": true,
    "buttons": [
     {
      "id": "firstnames",
      "action": "favorite_players",
      "text": "my-players",
      "shortcut": "F1"
     },
     {
      "id": "games",
      "action": "favorite_games",
      "text": "favorites-games",
      "shortcut": "F2"
     },
     {
      "id": "online-settings",
      "action": "online_settings",
      "text": "online-settings",
      "shortcut": "F3"
     },
     {
      "id": "customization",
      "action": "customization",
      "text": "customization",
      "shortcut": "F4"
     },
     {
      "id": "animations",
      "action": "animations",
      "text": "animations",
      "shortcut": "F5"
     },
     {
      "id": "setup",
      "action": "menu:settings",
      "text": "setup",
      "shortcut": "F7"
     },
     {
      "id": "backups",
      "action": "backups",
      "text": "backups",
      "shortcut": "F8"
     },
     {
      "id": "exhibition",
      "action": "exhibition",
      "text": "exhibition",
      "shortcut": "F9"
     },
     {
      "id": "raspy2dmd",
      "action": "raspy2dmd",
      "text": "raspy2dmd",
      "shortcut": "F10"
     },
     {
      "id": "autodarts",
      "action": "autodarts",
      "text": "autodarts",
      "shortcut": "F12",
      "place_free": true
     },
     {
      "id": "granboard",
      "action": "granboard",
      "text": "granboard",
      "place_free": true,
      "look_of": "autodarts"
     },
     {
      "id": "chtimiss",
      "action": "chtimiss",
      "text": "chtimiss",
      "place_free": true,
      "look_of": "autodarts"
     },
     {
      "id": "voice",
      "action": "voice",
      "text": "voice",
      "place_free": true,
      "look_of": "autodarts"
     },
     {
      "id": "edit-screens",
      "action": "edit_screens",
      "text": "edit-screens",
      "shortcut": "F11"
     },
     {
      "id": "back",
      "action": "back",
      "text": "back",
      "shortcut": "escape",
      "footer": "left"
     },
     {
      "id": "update",
      "action": "update",
      "text": "btn_update",
      "footer": "right"
     }
    ]
   },
   "settings": {
    "title": "setup",
    "remember": true,
    "layout": "tiles",
    "columns": 4,
    "buttons": [
     {
      "id": "setup-buttons",
      "action": "setup_buttons",
      "text": "setup-buttons",
      "shortcut": "F1"
     },
     {
      "id": "setup-pinleds",
      "action": "setup_pins_leds",
      "text": "setup-pinsleds",
      "shortcut": "F2"
     },
     {
      "id": "setup-leds",
      "action": "setup_leds",
      "text": "setup-leds",
      "shortcut": "F3"
     },
     {
      "id": "setup-couleurs-segments",
      "action": "setup_segment_colors",
      "text": "setup-couleurs-segments",
      "shortcut": "F4"
     },
     {
      "id": "setup-cam",
      "action": "setup_camera",
      "text": "setup-cam",
      "shortcut": "F5"
     },
     {
      "id": "usb-pads",
      "action": "usb_pads",
      "text": "usb-pads",
      "shortcut": "F6"
     },
     {
      "id": "coins",
      "action": "coins",
      "text": "coins",
      "shortcut": "F7"
     },
     {
      "id": "button-leds",
      "action": "button_leds",
      "text": "button-leds",
      "shortcut": "F8"
     },
     {
      "id": "test-buttons",
      "action": "test_buttons",
      "text": "test-buttons",
      "shortcut": "F9"
     },
     {
      "id": "test-target",
      "action": "test_target",
      "text": "test-target",
      "shortcut": "F10"
     },
     {
      "id": "test-toys",
      "action": "test_toys",
      "text": "test-toys",
      "shortcut": "F11"
     },
     {
      "id": "setup-card",
      "action": "setup_card",
      "text": "setup-card",
      "look_of": "test-target"
     },
     {
      "id": "setup-target-leds",
      "action": "setup_target_leds",
      "text": "setup-target-leds",
      "look_of": "setup-pinleds"
     },
     {
      "id": "reset",
      "action": "reset",
      "text": "reset",
      "shortcut": "F12"
     },
     {
      "id": "back",
      "action": "back",
      "text": "back",
      "shortcut": "escape",
      "footer": "left"
     }
    ]
   },
   "journey": {
    "column": true,
    "decor": "game"
   },
   "categories": {
    "title": "game-cat",
    "subtitle": "game-cat-help",
    "layout": "journey",
    "buttons": [
     {
      "id": "classic",
      "action": "category:classic",
      "logo": "menu_classic",
      "text": "cat-classic",
      "description": "cat-classic-desc",
      "shortcut": "F1",
      "dmd": "dmd-game-classic"
     },
     {
      "id": "fun",
      "action": "category:fun",
      "logo": "menu_fun",
      "text": "cat-fun",
      "description": "cat-fun-desc",
      "shortcut": "F2",
      "dmd": "dmd-game-fun"
     },
     {
      "id": "sport",
      "action": "category:sport",
      "logo": "menu_sport",
      "text": "cat-sport",
      "description": "cat-sport-desc",
      "shortcut": "F3",
      "dmd": "dmd-game-sport"
     },
     {
      "id": "favorites",
      "action": "category:favorites",
      "logo": "menu_favoris",
      "text": "cat-favorites",
      "description": "cat-favorites-desc",
      "shortcut": "F4",
      "dmd": "dmd-game-favorites",
      "requires": "favorite_games"
     },
     {
      "id": "back",
      "action": "back",
      "text": "back",
      "shortcut": "escape",
      "footer": "left"
     }
    ]
   },
   "games": {
    "layout": "journey",
    "subtitle": "game-list-help",
    "columns": 5,
    "columns_portrait": 3,
    "details": true
   },
   "options": {
    "layout": "journey",
    "subtitle": "game-options-help",
    "columns": 2,
    "columns_portrait": 1,
    "details": true
   },
   "favorite_game": {},
   "question": {},
   "music_source": {
    "title": "music-source"
   },
   "favorite_save": {
    "title": "favorite-save",
    "subtitle": "favorite-save-sub"
   },
   "favorite_players": {
    "title": "favorite-players",
    "subtitle": "favorite-players-sub"
   },
   "editor_games": {
    "layout": "grid",
    "columns": 4
   },
   "online_lobby": {
    "buttons": [
     {
      "id": "chat",
      "text": "online-chat",
      "shortcut": "F2"
     },
     {
      "id": "create",
      "text": "online-create",
      "shortcut": "F3"
     },
     {
      "id": "server",
      "text": "online-change-server",
      "shortcut": "F4"
     },
     {
      "id": "account",
      "text": "online-change-account",
      "shortcut": "F5"
     },
     {
      "id": "back",
      "text": "back",
      "shortcut": "escape"
     }
    ]
   },
   "online_chat": {
    "buttons": [
     {
      "id": "write",
      "text": "online-write",
      "shortcut": "F1"
     },
     {
      "id": "invite",
      "text": "online-invite",
      "shortcut": "F2"
     },
     {
      "id": "accept",
      "text": "online-accept",
      "shortcut": "F3"
     },
     {
      "id": "refuse",
      "text": "online-refuse",
      "shortcut": "F4"
     },
     {
      "id": "quick",
      "text": "online-quick",
      "shortcut": "F5"
     },
     {
      "id": "logout",
      "text": "online-logout",
      "shortcut": "F6"
     },
     {
      "id": "back",
      "text": "back",
      "shortcut": "escape"
     }
    ]
   }
  }
 },
 "actions": [
  "animations",
  "autodarts",
  "back",
  "backups",
  "button_leds",
  "chtimiss",
  "coins",
  "customization",
  "desktop",
  "edit_screens",
  "exhibition",
  "favorite_games",
  "favorite_players",
  "gallery",
  "granboard",
  "infos",
  "local_game",
  "mp3",
  "netresume",
  "network",
  "network_create",
  "network_join",
  "online_players",
  "online_settings",
  "raspy2dmd",
  "reset",
  "restart",
  "setup_buttons",
  "setup_camera",
  "setup_card",
  "setup_leds",
  "setup_pins_leds",
  "setup_segment_colors",
  "setup_target_leds",
  "shutdown",
  "test_buttons",
  "test_target",
  "test_toys",
  "trophies",
  "update",
  "usb_pads",
  "voice"
 ],
 "prefixes": [
  "menu:",
  "category:",
  "game:",
  "favorite:"
 ],
 "games": {
  "classic": [
   "321_Zlip",
   "Batard",
   "Bermuda_Triangle",
   "Big6",
   "Bob27",
   "By_Fives",
   "Chti_501",
   "Color",
   "Cricket",
   "Duel",
   "High_Score",
   "Ho_One",
   "Kapital",
   "Killer",
   "Kinito",
   "Low_Score",
   "Mickey",
   "Practice",
   "Round_the_clock",
   "Routine",
   "Scram_Cricket",
   "Shanghai",
   "Shoot-out",
   "Slider",
   "Up_Down_Count_Up"
  ],
  "fun": [
   "Bingo",
   "Bulls",
   "Castle",
   "Challenge",
   "Chaos",
   "Conquer",
   "Dragon",
   "Dungeon",
   "Fiesta",
   "GameOfGoose",
   "Hangman",
   "Incendie",
   "Morpion",
   "Othello",
   "Puissance4",
   "Pursuit",
   "Risk",
   "Robin_Drink",
   "Robin_Strip",
   "Sabotage",
   "Simon",
   "Switch",
   "Target",
   "Tower",
   "Treasure",
   "Voleur",
   "Yahtzydarts"
  ],
  "sport": [
   "Balltrap",
   "Baseball",
   "Bowling",
   "Fighters",
   "Football",
   "Golf",
   "Horse",
   "Pingpong",
   "Punch-Out",
   "Snooker",
   "Tennis"
  ]
 },
 "themes": {
  "clear": {
   "colors": {
    "border-radius": 10,
    "button-radius": "max",
    "border-size": 3,
    "padding": 2,
    "info-version": null,
    "info-model": null,
    "info-ips": null,
    "tile-bg": null,
    "tile-selected": null,
    "tile-text": null,
    "tile-text-selected": null,
    "tile-border": null,
    "tile-radius": null,
    "tile-border-size": 12,
    "tile-avatar": 74,
    "tile-name": "Bottom",
    "tile-name-size": 20,
    "tile-name-width": 100,
    "tile-name-x": 0,
    "tile-name-y": 0,
    "tile-remove": "TopRight",
    "tile-remove-x": 0,
    "tile-remove-y": 0,
    "tile-remove-size": 20,
    "tile-round-x": 0,
    "tile-round-y": 0,
    "tile-ring": null,
    "tile-ring-size": 6,
    "color-black": [
     0,
     0,
     0
    ],
    "bg-global": false,
    "bg-round-nb": [
     255,
     255,
     255
    ],
    "bg-round-nb-header": [
     107,
     134,
     176
    ],
    "bg-LOGO": [
     0,
     0,
     0
    ],
    "bg-darts-nb": [
     255,
     255,
     255
    ],
    "bg-darts-nb-header": [
     107,
     134,
     176
    ],
    "bg-optionslist-header": [
     107,
     134,
     176
    ],
    "bg-optionslist": [
     255,
     255,
     255
    ],
    "player1": [
     0,
     255,
     0
    ],
    "player2": [
     0,
     0,
     255
    ],
    "player3": [
     255,
     0,
     0
    ],
    "player4": [
     255,
     255,
     0
    ],
    "player5": [
     255,
     0,
     255
    ],
    "player6": [
     0,
     255,
     255
    ],
    "player7": [
     255,
     0,
     128
    ],
    "player8": [
     0,
     255,
     128
    ],
    "player9": [
     0,
     128,
     255
    ],
    "player10": [
     255,
     128,
     0
    ],
    "player11": [
     128,
     255,
     0
    ],
    "player12": [
     128,
     0,
     255
    ],
    "menu-header": [
     255,
     255,
     255
    ],
    "menu-text": [
     0,
     0,
     0
    ],
    "menu-selected": [
     112,
     156,
     118
    ],
    "menu-shortcut": [
     224,
     196,
     119
    ],
    "menu-alternate": [
     107,
     134,
     176
    ],
    "menu-ok": [
     112,
     156,
     118
    ],
    "menu-warning": [
     205,
     144,
     110
    ],
    "menu-ko": [
     189,
     108,
     109
    ],
    "menu-item-white": [
     255,
     255,
     255
    ],
    "menu-item-black": [
     0,
     0,
     0
    ],
    "menu-text-black": [
     0,
     0,
     0
    ],
    "menu-text-white": [
     255,
     255,
     255
    ],
    "menu-buttons": [
     232,
     232,
     232
    ],
    "menu-favorite": [
     255,
     215,
     0
    ],
    "menu-border": [
     0,
     0,
     0
    ],
    "menu-inactive": [
     128,
     128,
     128
    ],
    "description-bg": [
     213,
     206,
     186
    ],
    "description-text": [
     0,
     0,
     0
    ],
    "description-game": [
     0,
     0,
     0
    ],
    "game-bg": [
     0,
     0,
     0
    ],
    "game-score": [
     255,
     255,
     255
    ],
    "game-headers": [
     255,
     255,
     255
    ],
    "game-player": [
     119,
     119,
     118
    ],
    "game-player-name": [
     255,
     255,
     255
    ],
    "game-alt-headers": [
     48,
     48,
     48
    ],
    "game-round": [
     107,
     134,
     176
    ],
    "game-title1": [
     48,
     48,
     48
    ],
    "game-title2": [
     255,
     255,
     255
    ],
    "game-type": [
     255,
     0,
     0
    ],
    "game-table": [
     160,
     160,
     160
    ],
    "game-text": [
     255,
     255,
     255
    ],
    "game-option": [
     255,
     215,
     0
    ],
    "game-darts": [
     160,
     160,
     160
    ],
    "game-inactive": [
     119,
     119,
     118
    ],
    "game-dead": [
     48,
     48,
     48
    ],
    "game-grey": [
     213,
     206,
     186
    ],
    "game-grey2": [
     74,
     74,
     74
    ],
    "game-purple": [
     140,
     108,
     161
    ],
    "game-red": [
     255,
     0,
     0
    ],
    "game-green": [
     0,
     255,
     0
    ],
    "game-blue": [
     0,
     0,
     255
    ],
    "game-gold": [
     255,
     215,
     0
    ],
    "game-silver": [
     192,
     192,
     192
    ],
    "game-bronze": [
     205,
     127,
     50
    ],
    "message-bg": [
     255,
     255,
     255
    ],
    "message-text": [
     0,
     0,
     0
    ],
    "target-sb": [
     189,
     108,
     109
    ],
    "target-db": [
     107,
     134,
     176
    ],
    "target-double1": [
     255,
     255,
     255
    ],
    "target-double2": [
     255,
     0,
     0
    ],
    "target-triple1": [
     255,
     255,
     255
    ],
    "target-triple2": [
     255,
     0,
     0
    ],
    "target-simple1": [
     0,
     0,
     255
    ],
    "target-simple2": [
     255,
     255,
     255
    ],
    "bob27-bg": [
     45,
     78,
     99
    ],
    "bob27-blue": [
     46,
     64,
     76
    ],
    "bob27-green": [
     45,
     108,
     85
    ],
    "bob27-red": [
     124,
     84,
     87
    ],
    "bob27-hit": [
     57,
     209,
     129
    ],
    "bob27-miss": [
     232,
     21,
     37
    ],
    "bob27-text": [
     255,
     255,
     255
    ],
    "fighters-medic": [
     0,
     240,
     0
    ],
    "fighters-actual-player": [
     255,
     255,
     255
    ],
    "fighters-alive-player": [
     150,
     0,
     0
    ],
    "fighters-dead-player": [
     255,
     255,
     255
    ],
    "fighters-targets": [
     255,
     255,
     255
    ],
    "fighters-scores": [
     255,
     255,
     255
    ],
    "fighters-round": [
     255,
     255,
     255
    ],
    "fighters-darts": [
     255,
     255,
     255
    ],
    "suggestion-color-allplayer": null,
    "main-sub-menu-shortcuts": "",
    "main-sub-menu-text-align": "Left",
    "main-sub-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "main-sub-menu-text-valign": "Center",
    "parametrage-menu-shortcuts": "",
    "parametrage-menu-text-align": "Left",
    "parametrage-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "parametrage-menu-text-valign": "Center",
    "players-menu-shortcuts": "",
    "players-menu-text-align": "Left",
    "players-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "players-menu-text-valign": "Center",
    "game-options-menu-shortcuts": "",
    "game-options-menu-text-align": "Left"
   },
   "font": "MaPolice.ttf",
   "background": "images/background.png",
   "menus": {}
  },
  "sombre": {
   "colors": {
    "border-radius": 10,
    "button-radius": "max",
    "border-size": 0,
    "padding": 2,
    "info-version": null,
    "info-model": null,
    "info-ips": null,
    "tile-bg": [
     0,
     0,
     0,
     0
    ],
    "tile-selected": null,
    "tile-text": null,
    "tile-text-selected": null,
    "tile-border": [
     0,
     0,
     0,
     0
    ],
    "tile-radius": "round",
    "tile-border-size": 12,
    "tile-avatar": 74,
    "tile-name": "Top",
    "tile-name-size": 24,
    "tile-name-width": 100,
    "tile-name-x": 1,
    "tile-name-y": 0,
    "tile-remove": "BottomRight",
    "tile-remove-x": -8,
    "tile-remove-y": -11,
    "tile-remove-size": 26,
    "tile-round-x": 0,
    "tile-round-y": 10,
    "tile-ring": null,
    "tile-ring-size": 6,
    "color-black": [
     0,
     0,
     0
    ],
    "bg-global": false,
    "bg-round-nb": [
     0,
     0,
     0
    ],
    "bg-round-nb-header": [
     51,
     81,
     127
    ],
    "bg-LOGO": [
     0,
     0,
     0
    ],
    "bg-darts-nb": [
     0,
     0,
     0
    ],
    "bg-darts-nb-header": [
     51,
     81,
     127
    ],
    "bg-optionslist-header": [
     51,
     81,
     127
    ],
    "bg-optionslist": [
     0,
     0,
     0
    ],
    "player1": [
     255,
     0,
     0
    ],
    "player2": [
     0,
     255,
     0
    ],
    "player3": [
     0,
     0,
     255
    ],
    "player4": [
     255,
     255,
     0
    ],
    "player5": [
     255,
     0,
     255
    ],
    "player6": [
     0,
     255,
     255
    ],
    "player7": [
     128,
     255,
     0
    ],
    "player8": [
     128,
     0,
     255
    ],
    "player9": [
     0,
     128,
     255
    ],
    "player10": [
     255,
     128,
     0
    ],
    "player11": [
     255,
     0,
     128
    ],
    "player12": [
     0,
     255,
     128
    ],
    "menu-header": [
     32,
     33,
     37
    ],
    "menu-text": [
     255,
     255,
     255
    ],
    "menu-selected": [
     190,
     18,
     42
    ],
    "menu-shortcut": [
     190,
     18,
     42
    ],
    "menu-alternate": [
     190,
     18,
     42
    ],
    "menu-ok": [
     112,
     156,
     118
    ],
    "menu-warning": [
     205,
     144,
     110
    ],
    "menu-ko": [
     189,
     108,
     109
    ],
    "menu-item-white": [
     0,
     0,
     0
    ],
    "menu-item-black": [
     0,
     0,
     0
    ],
    "menu-text-black": [
     255,
     255,
     255
    ],
    "menu-text-white": [
     255,
     255,
     255
    ],
    "menu-buttons": [
     44,
     45,
     50
    ],
    "menu-favorite": [
     255,
     215,
     0
    ],
    "menu-border": [
     255,
     255,
     255
    ],
    "menu-inactive": [
     128,
     128,
     128
    ],
    "description-bg": [
     213,
     206,
     186
    ],
    "description-text": [
     0,
     0,
     0
    ],
    "description-game": [
     0,
     0,
     0
    ],
    "game-bg": [
     0,
     0,
     0
    ],
    "game-score": [
     255,
     255,
     255
    ],
    "game-headers": [
     255,
     255,
     255
    ],
    "game-player": [
     119,
     119,
     118
    ],
    "game-player-name": [
     255,
     255,
     255
    ],
    "game-alt-headers": [
     48,
     48,
     48
    ],
    "game-round": [
     107,
     134,
     176
    ],
    "game-title1": [
     48,
     48,
     48
    ],
    "game-title2": [
     255,
     255,
     255
    ],
    "game-type": [
     255,
     0,
     0
    ],
    "game-table": [
     160,
     160,
     160
    ],
    "game-text": [
     255,
     255,
     255
    ],
    "game-option": [
     255,
     215,
     0
    ],
    "game-darts": [
     160,
     160,
     160
    ],
    "game-inactive": [
     119,
     119,
     118
    ],
    "game-dead": [
     48,
     48,
     48
    ],
    "game-grey": [
     213,
     206,
     186
    ],
    "game-grey2": [
     74,
     74,
     74
    ],
    "game-purple": [
     140,
     108,
     161
    ],
    "game-red": [
     255,
     0,
     0
    ],
    "game-green": [
     0,
     255,
     0
    ],
    "game-blue": [
     0,
     0,
     255
    ],
    "game-gold": [
     255,
     215,
     0
    ],
    "game-silver": [
     192,
     192,
     192
    ],
    "game-bronze": [
     205,
     127,
     50
    ],
    "message-bg": [
     255,
     255,
     255
    ],
    "message-text": [
     0,
     0,
     0
    ],
    "target-sb": [
     255,
     0,
     0
    ],
    "target-db": [
     255,
     0,
     0
    ],
    "target-double1": [
     0,
     0,
     255
    ],
    "target-double2": [
     255,
     0,
     0
    ],
    "target-triple1": [
     0,
     0,
     255
    ],
    "target-triple2": [
     255,
     0,
     0
    ],
    "target-simple1": [
     255,
     255,
     255
    ],
    "target-simple2": [
     255,
     255,
     255
    ],
    "bob27-bg": [
     45,
     78,
     99
    ],
    "bob27-blue": [
     46,
     64,
     76
    ],
    "bob27-green": [
     45,
     108,
     85
    ],
    "bob27-red": [
     124,
     84,
     87
    ],
    "bob27-hit": [
     57,
     209,
     129
    ],
    "bob27-miss": [
     232,
     21,
     37
    ],
    "bob27-text": [
     255,
     255,
     255
    ],
    "fighters-medic": [
     0,
     240,
     0
    ],
    "fighters-actual-player": [
     255,
     255,
     255
    ],
    "fighters-alive-player": [
     150,
     0,
     0
    ],
    "fighters-dead-player": [
     255,
     255,
     255
    ],
    "fighters-targets": [
     255,
     255,
     255
    ],
    "fighters-scores": [
     255,
     255,
     255
    ],
    "fighters-round": [
     255,
     255,
     255
    ],
    "fighters-darts": [
     255,
     255,
     255
    ],
    "suggestion-color-allplayer": null,
    "main-sub-menu-shortcuts": null,
    "main-sub-menu-text-align": "Center",
    "main-sub-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "main-sub-menu-text-valign": "Center",
    "parametrage-menu-shortcuts": null,
    "parametrage-menu-text-align": "Center",
    "parametrage-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "parametrage-menu-text-valign": "Center",
    "players-menu-shortcuts": null,
    "players-menu-text-align": "Center",
    "players-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "players-menu-text-valign": "Center",
    "game-options-menu-shortcuts": null,
    "game-options-menu-text-align": "Center",
    "target-bgcolor1": [
     0,
     255,
     0
    ],
    "target-bgcolor2": [
     255,
     0,
     0
    ],
    "target-bgcolor3": [
     255,
     255,
     255
    ],
    "journey-tile": [
     0,
     0,
     0,
     0
    ]
   },
   "font": "NotoSansDisplay_SemiCondensed-BoldItalic.ttf",
   "background": "images/background/background.png",
   "menus": {
    "version": 1,
    "resolution": "auto",
    "defaults": {
     "background": {
      "animated": {
       "type": "video",
       "video": "images/background/arena.mp4",
       "rate": "15"
      }
     }
    },
    "styles": {
     "main": {
      "background": {
       "color": "menu-buttons*1.5"
      },
      "text": {
       "size": "auto",
       "color": "menu-text-black",
       "align": "theme"
      },
      "shape": "rectangle"
     },
     "miscellaneous": {
      "background": {
       "color": "menu-buttons*1.5"
      },
      "text": {
       "size": "auto",
       "color": "menu-text-black",
       "align": "theme"
      },
      "shape": "rectangle"
     },
     "settings": {
      "background": {
       "color": "menu-buttons*1.5"
      },
      "text": {
       "size": "auto",
       "color": "menu-text-black",
       "align": "theme"
      },
      "shape": "rectangle"
     }
    },
    "menus": {
     "main": {
      "layout": "tiles",
      "title": false,
      "style": "main",
      "shortcuts": {
       "show": false
      },
      "buttons": [
       {
        "id": "local",
        "action": "local_game",
        "text": {
         "text": "game-type-local",
         "color": "#F4F4F6",
         "box": [
          0.1211,
          0.16,
          0.4927,
          0.72
         ],
         "size": 0.31,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F1",
        "exhibition": true,
        "place": {
         "x": 0.02604,
         "y": 0.12963,
         "width": 0.46875,
         "height": 0.36667
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/local.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/local_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/local_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "network",
        "action": "network",
        "text": {
         "text": "online-title",
         "color": "#F4F4F6",
         "box": [
          0.1211,
          0.16,
          0.4705,
          0.72
         ],
         "size": 0.31,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F2",
        "place": {
         "x": 0.50521,
         "y": 0.12963,
         "width": 0.46875,
         "height": 0.36667
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/network.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/network_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/network_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button1",
        "action": "game:Ho_One",
        "text": {
         "text": "’01",
         "color": "#F4F4F6",
         "box": [
          0.1276,
          0.16,
          0.4329,
          0.72
         ],
         "size": 0.46,
         "lines": 1,
         "upper": true
        },
        "place": {
         "x": 0.02604,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button1.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button1_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button1_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button4",
        "action": "game:High_Score",
        "text": {
         "text": "High Score",
         "color": "#F4F4F6",
         "box": [
          0.1276,
          0.16,
          0.4397,
          0.72
         ],
         "size": 0.3,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.26562,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button4.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button4_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button4_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button2",
        "action": "game:Cricket",
        "text": {
         "text": "Cricket",
         "color": "#F4F4F6",
         "box": [
          0.1276,
          0.16,
          0.4783,
          0.72
         ],
         "size": 0.3,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.50521,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button2.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button2_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button2_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button3",
        "action": "game:321_Zlip",
        "text": {
         "text": "321 Zlip",
         "color": "#F4F4F6",
         "box": [
          0.1276,
          0.16,
          0.4329,
          0.72
         ],
         "size": 0.3,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.74479,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button3.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button3_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button3_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "trophees",
        "action": "trophies",
        "text": {
         "text": {
          "fr": "Trophées",
          "en": "Trophies",
          "de": "Trophäen",
          "es": "Trofeos",
          "it": "Trofei",
          "nl": "Trofeeën"
         },
         "color": "#F4F4F6",
         "box": [
          0.3703,
          0.12,
          0.5177,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F5",
        "exhibition": true,
        "place": {
         "x": 0.02604,
         "y": 0.78889,
         "width": 0.15104,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/trophees.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/trophees_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/trophees_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "gallery",
        "action": "gallery",
        "text": {
         "text": "gallery",
         "color": "#F4F4F6",
         "box": [
          0.3768,
          0.12,
          0.5092,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F6",
        "exhibition": true,
        "place": {
         "x": 0.18698,
         "y": 0.78889,
         "width": 0.14844,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/gallery.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/gallery_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/gallery_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "miscellaneous",
        "action": "menu:miscellaneous",
        "text": {
         "text": {
          "fr": "Divers",
          "en": "Misc.",
          "de": "Diverses",
          "es": "Varios",
          "it": "Varie",
          "nl": "Diversen"
         },
         "color": "#F4F4F6",
         "box": [
          0.3348,
          0.12,
          0.5463,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F4",
        "place": {
         "x": 0.34531,
         "y": 0.78889,
         "width": 0.14219,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/miscellaneous.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/miscellaneous_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/miscellaneous_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "quit",
        "action": "desktop",
        "text": {
         "text": {
          "fr": "Bureau",
          "en": "Desktop",
          "de": "Desktop",
          "es": "Escritorio",
          "it": "Desktop",
          "nl": "Bureaublad"
         },
         "color": "#F4F4F6",
         "box": [
          0.3164,
          0.12,
          0.5724,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F12",
        "place": {
         "x": 0.4974,
         "y": 0.78889,
         "width": 0.15208,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/quit.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/quit_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/quit_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "restart",
        "action": "restart",
        "shortcut": "F11",
        "text": {
         "text": {
          "fr": "Redémarrer",
          "en": "Restart",
          "de": "Neu starten",
          "es": "Reiniciar",
          "it": "Riavvia",
          "nl": "Herstarten"
         },
         "color": "#F4F4F6",
         "box": [
          0.2865,
          0.12,
          0.6094,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.65938,
         "y": 0.78889,
         "width": 0.1625,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/restart.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/restart_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/restart_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "shutdown",
        "action": "shutdown",
        "text": {
         "text": "exit",
         "color": "#F4F4F6",
         "box": [
          0.3348,
          0.12,
          0.5463,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "escape",
        "confirm": "realy-stop",
        "place": {
         "x": 0.83177,
         "y": 0.78889,
         "width": 0.14219,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/shutdown.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/shutdown_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/shutdown_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "infos",
        "action": "infos",
        "shortcut": "F9",
        "visible": false
       }
      ],
      "show_version": {
       "x": 0.88542,
       "y": 0.92222,
       "width": 0.09896,
       "height": 0.05556
      },
      "removed": [
       "game-Ho_One",
       "netcreate",
       "netjoin"
      ]
     },
     "miscellaneous": {
      "layout": "tiles",
      "style": "miscellaneous",
      "shortcuts": {
       "show": false
      },
      "title": {
       "text": "parameters",
       "size": 0.5,
       "color": "#F4F4F6",
       "box": [
        0.05,
        0.05,
        0.9,
        0.9
       ],
       "background": {
        "color": "transparent",
        "fit": "contain",
        "image": "images/menus/divers/titre.png"
       },
       "place": {
        "x": 0.04135,
        "y": 0.03724,
        "width": 0.91791,
        "height": 0.08353
       }
      },
      "buttons": [
       {
        "id": "firstnames",
        "action": "favorite_players",
        "text": {
         "text": "my-players",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F1",
        "place": {
         "x": 0.04115,
         "y": 0.1537,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/firstnames.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/firstnames_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/firstnames_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "games",
        "action": "favorite_games",
        "text": {
         "text": "favorites-games",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F2",
        "place": {
         "x": 0.50469,
         "y": 0.1537,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/games.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/games_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/games_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "online-settings",
        "action": "online_settings",
        "text": {
         "text": "online-settings",
         "color": "#F4F4F6",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F3",
        "place": {
         "x": 0.04115,
         "y": 0.25648,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/online.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/online_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/online_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "customization",
        "action": "customization",
        "text": {
         "text": "customization",
         "color": "#F4F4F6",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F4",
        "place": {
         "x": 0.50469,
         "y": 0.25648,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/customization.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/customization_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/customization_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "animations",
        "action": "animations",
        "text": {
         "text": "animations",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F5",
        "place": {
         "x": 0.04115,
         "y": 0.35926,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/animations.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/animations_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/animations_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup",
        "action": "menu:settings",
        "text": {
         "text": "setup",
         "color": "#F4F4F6",
         "box": [
          0.1033,
          0.08,
          0.8667,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F7",
        "place": {
         "x": 0.50469,
         "y": 0.35926,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/setup.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/setup_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/setup_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "backups",
        "action": "backups",
        "text": {
         "text": "backups",
         "color": "#F4F4F6",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F8",
        "place": {
         "x": 0.04115,
         "y": 0.46204,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/backups.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/backups_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/backups_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "exhibition",
        "action": "exhibition",
        "text": {
         "text": "exhibition",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F9",
        "place": {
         "x": 0.50469,
         "y": 0.46204,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/exhibition.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/exhibition_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/exhibition_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "raspy2dmd",
        "action": "raspy2dmd",
        "text": {
         "text": "raspy2dmd",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F10",
        "place": {
         "x": 0.04115,
         "y": 0.56481,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/raspy2dmd.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/raspy2dmd_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/raspy2dmd_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "edit-screens",
        "action": "edit_screens",
        "text": {
         "text": "edit-screens",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F11",
        "place": {
         "x": 0.50469,
         "y": 0.56481,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/edit-screens.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/edit-screens_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/edit-screens_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "autodarts",
        "action": "autodarts",
        "text": {
         "text": "autodarts",
         "color": "#F4F4F6",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F12",
        "place": {
         "x": 0.04115,
         "y": 0.66759,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/autodarts.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/autodarts_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/autodarts_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "granboard",
        "action": "granboard",
        "text": {
         "text": "granboard",
         "color": "#F4F4F6",
         "box": [
          0.101,
          0.08,
          0.869,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "place": {
         "x": 0.50469,
         "y": 0.66759,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/granboard.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/granboard_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/granboard_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "voice",
        "action": "voice",
        "text": {
         "text": "voice",
         "color": "#F4F4F6",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "place": {
         "x": 0.27292,
         "y": 0.77037,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/voice.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/voice_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/voice_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "back",
        "action": "back",
        "text": {
         "text": "back",
         "color": "#F4F4F6",
         "box": [
          0.3012,
          0.08,
          0.6488,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "shortcut": "escape",
        "footer": "left",
        "place": {
         "x": 0.04115,
         "y": 0.89167,
         "width": 0.12187,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/back.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/back_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/back_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "update",
        "action": "update",
        "text": {
         "text": "btn_update",
         "color": "#F4F4F6",
         "box": [
          0.1666,
          0.08,
          0.7834,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "footer": "right",
        "place": {
         "x": 0.73854,
         "y": 0.89167,
         "width": 0.22031,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/update.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/update_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/update_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       }
      ],
      "info": [
       {
        "name": "ips",
        "place": {
         "x": 0.17969,
         "y": 0.91204,
         "width": 0.17708,
         "height": 0.03148
        }
       },
       {
        "name": "rpi_version",
        "place": {
         "x": 0.36719,
         "y": 0.91204,
         "width": 0.17708,
         "height": 0.03148
        }
       },
       {
        "name": "version",
        "place": {
         "x": 0.55469,
         "y": 0.91204,
         "width": 0.17448,
         "height": 0.03148
        }
       }
      ]
     },
     "settings": {
      "layout": "tiles",
      "style": "settings",
      "shortcuts": {
       "show": false
      },
      "title": {
       "text": "setup",
       "size": 0.5,
       "color": "#F4F4F6",
       "box": [
        0.05,
        0.05,
        0.9,
        0.9
       ],
       "background": {
        "color": "transparent",
        "fit": "contain",
        "image": "images/menus/parametrage/titre.png"
       },
       "place": {
        "x": 0.04135,
        "y": 0.03724,
        "width": 0.91791,
        "height": 0.08353
       }
      },
      "buttons": [
       {
        "id": "setup-buttons",
        "action": "setup_buttons",
        "text": {
         "text": "setup-buttons",
         "color": "#F4F4F6",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F1",
        "place": {
         "x": 0.04115,
         "y": 0.1537,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-buttons.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-buttons_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-buttons_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-pinleds",
        "action": "setup_pins_leds",
        "text": {
         "text": "setup-pinsleds",
         "color": "#F4F4F6",
         "box": [
          0.2045,
          0.08,
          0.7655,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F2",
        "place": {
         "x": 0.35,
         "y": 0.1537,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-pinleds.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-pinleds_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-pinleds_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-leds",
        "action": "setup_leds",
        "text": {
         "text": "setup-leds",
         "color": "#F4F4F6",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F3",
        "place": {
         "x": 0.65885,
         "y": 0.1537,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-leds.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-leds_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-leds_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-couleurs-segments",
        "action": "setup_segment_colors",
        "text": {
         "text": "setup-couleurs-segments",
         "color": "#F4F4F6",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F4",
        "place": {
         "x": 0.04115,
         "y": 0.32685,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-couleurs-segments.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-couleurs-segments_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-couleurs-segments_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-cam",
        "action": "setup_camera",
        "text": {
         "text": "setup-cam",
         "color": "#F4F4F6",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F5",
        "place": {
         "x": 0.35,
         "y": 0.32685,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-cam.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-cam_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-cam_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "usb-pads",
        "action": "usb_pads",
        "text": {
         "text": "usb-pads",
         "color": "#F4F4F6",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "place": {
         "x": 0.65885,
         "y": 0.32685,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/usb-pads.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/usb-pads_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/usb-pads_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "coins",
        "action": "coins",
        "text": {
         "text": "coins",
         "color": "#F4F4F6",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "place": {
         "x": 0.19583,
         "y": 0.5,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/coins.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/coins_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/coins_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button-leds",
        "action": "button_leds",
        "text": {
         "text": "button-leds",
         "color": "#F4F4F6",
         "box": [
          0.2045,
          0.08,
          0.7655,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F10",
        "place": {
         "x": 0.50469,
         "y": 0.5,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/button-leds.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/button-leds_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/button-leds_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "test-buttons",
        "action": "test_buttons",
        "text": {
         "text": "test-buttons",
         "color": "#F4F4F6",
         "box": [
          0.2033,
          0.08,
          0.7667,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F6",
        "place": {
         "x": 0.04115,
         "y": 0.70185,
         "width": 0.29948,
         "height": 0.1463
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/test-buttons.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-buttons_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-buttons_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "test-target",
        "action": "test_target",
        "text": {
         "text": "test-target",
         "color": "#F4F4F6",
         "box": [
          0.2033,
          0.08,
          0.7667,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F7",
        "place": {
         "x": 0.35,
         "y": 0.70185,
         "width": 0.29948,
         "height": 0.1463
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/test-target.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-target_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-target_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "test-toys",
        "action": "test_toys",
        "text": {
         "text": "test-toys",
         "color": "#F4F4F6",
         "box": [
          0.1964,
          0.08,
          0.7736,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F8",
        "place": {
         "x": 0.65885,
         "y": 0.70185,
         "width": 0.29948,
         "height": 0.1463
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/test-toys.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-toys_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-toys_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "back",
        "action": "back",
        "text": {
         "text": "back",
         "color": "#F4F4F6",
         "box": [
          0.3012,
          0.08,
          0.6488,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "shortcut": "escape",
        "footer": "left",
        "place": {
         "x": 0.04115,
         "y": 0.89167,
         "width": 0.12187,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/back.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/back_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/back_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "reset",
        "action": "reset",
        "text": {
         "text": "reset",
         "color": "#F4F4F6",
         "box": [
          0.2389,
          0.08,
          0.7111,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "shortcut": "F9",
        "place": {
         "x": 0.80521,
         "y": 0.89167,
         "width": 0.15365,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/reset.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/reset_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#15161A"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/reset_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       }
      ]
     },
     "games": {
      "style": "classic",
      "area": {
       "x": 0.0172,
       "y": 0.1509,
       "width": 0.4141,
       "height": 0.7019
      }
     },
     "players": {
      "places": {
       "sets": {
        "x": 0.0286,
        "y": 0.8815,
        "width": 0.087,
        "height": 0.0815
       },
       "tiles": {
        "x": 0.0,
        "y": 0.1676,
        "width": 1.0,
        "height": 0.738
       },
       "back": {
        "x": 0.7146,
        "y": 0.9056,
        "width": 0.125,
        "height": 0.0574
       },
       "final": {
        "x": 0.8542,
        "y": 0.9056,
        "width": 0.125,
        "height": 0.0602
       }
      },
      "hidden": [
       "mode",
       "shake"
      ]
     },
     "journey": {
      "decor": "theme"
     },
     "categories": {
      "journey": {
       "places": {
        "panels": {
         "x": 0.17708,
         "y": 0.18148,
         "width": 0.80208,
         "height": 0.67963
        },
        "back": {
         "x": 0.19271,
         "y": 0.89444,
         "width": 0.125,
         "height": 0.07407
        }
       }
      }
     }
    }
   }
  },
  "clair": {
   "colors": {
    "border-radius": 10,
    "button-radius": "max",
    "border-size": 0,
    "padding": 2,
    "info-version": null,
    "info-model": null,
    "info-ips": null,
    "tile-bg": null,
    "tile-selected": null,
    "tile-text": null,
    "tile-text-selected": null,
    "tile-border": null,
    "tile-radius": null,
    "tile-border-size": 12,
    "tile-avatar": 74,
    "tile-name": "Bottom",
    "tile-name-size": 20,
    "tile-name-width": 100,
    "tile-name-x": 0,
    "tile-name-y": 0,
    "tile-remove": "TopRight",
    "tile-remove-x": 0,
    "tile-remove-y": 0,
    "tile-remove-size": 20,
    "tile-round-x": 0,
    "tile-round-y": 0,
    "tile-ring": null,
    "tile-ring-size": 6,
    "color-black": [
     0,
     0,
     0
    ],
    "bg-global": false,
    "bg-round-nb": [
     255,
     255,
     255
    ],
    "bg-round-nb-header": [
     107,
     134,
     176
    ],
    "bg-LOGO": [
     0,
     0,
     0
    ],
    "bg-darts-nb": [
     255,
     255,
     255
    ],
    "bg-darts-nb-header": [
     107,
     134,
     176
    ],
    "bg-optionslist-header": [
     107,
     134,
     176
    ],
    "bg-optionslist": [
     255,
     255,
     255
    ],
    "player1": [
     255,
     0,
     0
    ],
    "player2": [
     0,
     255,
     0
    ],
    "player3": [
     0,
     0,
     255
    ],
    "player4": [
     255,
     255,
     0
    ],
    "player5": [
     255,
     0,
     255
    ],
    "player6": [
     0,
     255,
     255
    ],
    "player7": [
     128,
     255,
     0
    ],
    "player8": [
     128,
     0,
     255
    ],
    "player9": [
     0,
     128,
     255
    ],
    "player10": [
     255,
     128,
     0
    ],
    "player11": [
     255,
     0,
     128
    ],
    "player12": [
     0,
     255,
     128
    ],
    "menu-header": [
     21,
     22,
     26
    ],
    "menu-text": [
     244,
     244,
     246
    ],
    "menu-selected": [
     205,
     55,
     70
    ],
    "menu-shortcut": [
     190,
     18,
     42
    ],
    "menu-alternate": [
     190,
     18,
     42
    ],
    "menu-ok": [
     46,
     125,
     70
    ],
    "menu-warning": [
     190,
     105,
     40
    ],
    "menu-ko": [
     176,
     48,
     56
    ],
    "menu-item-white": [
     0,
     0,
     0
    ],
    "menu-item-black": [
     0,
     0,
     0
    ],
    "menu-text-black": [
     21,
     22,
     26
    ],
    "menu-text-white": [
     21,
     22,
     26
    ],
    "menu-buttons": [
     184,
     188,
     200
    ],
    "menu-favorite": [
     176,
     120,
     0
    ],
    "menu-border": [
     21,
     22,
     26
    ],
    "menu-inactive": [
     128,
     128,
     128
    ],
    "description-bg": [
     213,
     206,
     186
    ],
    "description-text": [
     0,
     0,
     0
    ],
    "description-game": [
     0,
     0,
     0
    ],
    "game-bg": [
     250,
     250,
     252
    ],
    "game-score": [
     21,
     22,
     26
    ],
    "game-headers": [
     21,
     22,
     26
    ],
    "game-player": [
     119,
     119,
     118
    ],
    "game-player-name": [
     21,
     22,
     26
    ],
    "game-alt-headers": [
     48,
     48,
     48
    ],
    "game-round": [
     107,
     134,
     176
    ],
    "game-title1": [
     208,
     209,
     214
    ],
    "game-title2": [
     21,
     22,
     26
    ],
    "game-type": [
     255,
     0,
     0
    ],
    "game-table": [
     160,
     160,
     160
    ],
    "game-text": [
     21,
     22,
     26
    ],
    "game-option": [
     160,
     110,
     0
    ],
    "game-darts": [
     160,
     160,
     160
    ],
    "game-inactive": [
     119,
     119,
     118
    ],
    "game-dead": [
     208,
     209,
     214
    ],
    "game-grey": [
     110,
     106,
     94
    ],
    "game-grey2": [
     181,
     181,
     186
    ],
    "game-purple": [
     140,
     108,
     161
    ],
    "game-red": [
     255,
     0,
     0
    ],
    "game-green": [
     0,
     150,
     60
    ],
    "game-blue": [
     0,
     0,
     255
    ],
    "game-gold": [
     176,
     125,
     0
    ],
    "game-silver": [
     120,
     124,
     134
    ],
    "game-bronze": [
     205,
     127,
     50
    ],
    "message-bg": [
     255,
     255,
     255
    ],
    "message-text": [
     0,
     0,
     0
    ],
    "target-sb": [
     255,
     0,
     0
    ],
    "target-db": [
     255,
     0,
     0
    ],
    "target-double1": [
     0,
     0,
     255
    ],
    "target-double2": [
     255,
     0,
     0
    ],
    "target-triple1": [
     0,
     0,
     255
    ],
    "target-triple2": [
     255,
     0,
     0
    ],
    "target-simple1": [
     255,
     255,
     255
    ],
    "target-simple2": [
     255,
     255,
     255
    ],
    "bob27-bg": [
     45,
     78,
     99
    ],
    "bob27-blue": [
     46,
     64,
     76
    ],
    "bob27-green": [
     45,
     108,
     85
    ],
    "bob27-red": [
     124,
     84,
     87
    ],
    "bob27-hit": [
     57,
     209,
     129
    ],
    "bob27-miss": [
     232,
     21,
     37
    ],
    "bob27-text": [
     255,
     255,
     255
    ],
    "fighters-medic": [
     0,
     240,
     0
    ],
    "fighters-actual-player": [
     21,
     22,
     26
    ],
    "fighters-alive-player": [
     150,
     0,
     0
    ],
    "fighters-dead-player": [
     21,
     22,
     26
    ],
    "fighters-targets": [
     21,
     22,
     26
    ],
    "fighters-scores": [
     21,
     22,
     26
    ],
    "fighters-round": [
     21,
     22,
     26
    ],
    "fighters-darts": [
     21,
     22,
     26
    ],
    "suggestion-color-allplayer": null,
    "main-sub-menu-shortcuts": null,
    "main-sub-menu-text-align": "Center",
    "main-sub-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "main-sub-menu-text-valign": "Center",
    "parametrage-menu-shortcuts": null,
    "parametrage-menu-text-align": "Center",
    "parametrage-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "parametrage-menu-text-valign": "Center",
    "players-menu-shortcuts": null,
    "players-menu-text-align": "Center",
    "players-menu-text-position": [
     0,
     0,
     0,
     0
    ],
    "players-menu-text-valign": "Center",
    "game-options-menu-shortcuts": null,
    "game-options-menu-text-align": "Center",
    "target-bgcolor1": [
     0,
     255,
     0
    ],
    "target-bgcolor2": [
     255,
     0,
     0
    ],
    "target-bgcolor3": [
     255,
     255,
     255
    ],
    "journey-tile": [
     0,
     0,
     0,
     0
    ]
   },
   "font": "NotoSansDisplay_SemiCondensed-BoldItalic.ttf",
   "background": "images/background/background.png",
   "menus": {
    "version": 1,
    "resolution": "auto",
    "defaults": {
     "background": {
      "animated": {
       "type": "video",
       "video": "images/background/arena.mp4",
       "rate": "15"
      }
     }
    },
    "styles": {
     "main": {
      "background": {
       "color": "menu-buttons*1.5"
      },
      "text": {
       "size": "auto",
       "color": "menu-text-black",
       "align": "theme"
      },
      "shape": "rectangle"
     },
     "miscellaneous": {
      "background": {
       "color": "menu-buttons*1.5"
      },
      "text": {
       "size": "auto",
       "color": "menu-text-black",
       "align": "theme"
      },
      "shape": "rectangle"
     },
     "settings": {
      "background": {
       "color": "menu-buttons*1.5"
      },
      "text": {
       "size": "auto",
       "color": "menu-text-black",
       "align": "theme"
      },
      "shape": "rectangle"
     }
    },
    "menus": {
     "main": {
      "layout": "tiles",
      "title": false,
      "style": "main",
      "shortcuts": {
       "show": false
      },
      "buttons": [
       {
        "id": "local",
        "action": "local_game",
        "text": {
         "text": "game-type-local",
         "color": "#15161A",
         "box": [
          0.1211,
          0.16,
          0.4927,
          0.72
         ],
         "size": 0.31,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F1",
        "exhibition": true,
        "place": {
         "x": 0.02604,
         "y": 0.12963,
         "width": 0.46875,
         "height": 0.36667
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/local.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/local_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/local_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "network",
        "action": "network",
        "text": {
         "text": "online-title",
         "color": "#15161A",
         "box": [
          0.1211,
          0.16,
          0.4705,
          0.72
         ],
         "size": 0.31,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F2",
        "place": {
         "x": 0.50521,
         "y": 0.12963,
         "width": 0.46875,
         "height": 0.36667
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/network.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/network_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/network_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button1",
        "action": "game:Ho_One",
        "text": {
         "text": "’01",
         "color": "#15161A",
         "box": [
          0.1276,
          0.16,
          0.4329,
          0.72
         ],
         "size": 0.46,
         "lines": 1,
         "upper": true
        },
        "place": {
         "x": 0.02604,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button1.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button1_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button1_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button4",
        "action": "game:High_Score",
        "text": {
         "text": "High Score",
         "color": "#15161A",
         "box": [
          0.1276,
          0.16,
          0.4397,
          0.72
         ],
         "size": 0.3,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.26562,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button4.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button4_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button4_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button2",
        "action": "game:Cricket",
        "text": {
         "text": "Cricket",
         "color": "#15161A",
         "box": [
          0.1276,
          0.16,
          0.4783,
          0.72
         ],
         "size": 0.3,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.50521,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button2.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button2_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button2_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button3",
        "action": "game:321_Zlip",
        "text": {
         "text": "321 Zlip",
         "color": "#15161A",
         "box": [
          0.1276,
          0.16,
          0.4329,
          0.72
         ],
         "size": 0.3,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.74479,
         "y": 0.5463,
         "width": 0.22917,
         "height": 0.18889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/button3.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button3_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/button3_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "trophees",
        "action": "trophies",
        "text": {
         "text": {
          "fr": "Trophées",
          "en": "Trophies",
          "de": "Trophäen",
          "es": "Trofeos",
          "it": "Trofei",
          "nl": "Trofeeën"
         },
         "color": "#15161A",
         "box": [
          0.3703,
          0.12,
          0.5177,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F5",
        "exhibition": true,
        "place": {
         "x": 0.02604,
         "y": 0.78889,
         "width": 0.15104,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/trophees.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/trophees_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/trophees_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "gallery",
        "action": "gallery",
        "text": {
         "text": "gallery",
         "color": "#15161A",
         "box": [
          0.3768,
          0.12,
          0.5092,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F6",
        "exhibition": true,
        "place": {
         "x": 0.18698,
         "y": 0.78889,
         "width": 0.14844,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/gallery.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/gallery_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/gallery_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "miscellaneous",
        "action": "menu:miscellaneous",
        "text": {
         "text": {
          "fr": "Divers",
          "en": "Misc.",
          "de": "Diverses",
          "es": "Varios",
          "it": "Varie",
          "nl": "Diversen"
         },
         "color": "#15161A",
         "box": [
          0.3348,
          0.12,
          0.5463,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F4",
        "place": {
         "x": 0.34531,
         "y": 0.78889,
         "width": 0.14219,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/miscellaneous.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/miscellaneous_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/miscellaneous_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "quit",
        "action": "desktop",
        "text": {
         "text": {
          "fr": "Bureau",
          "en": "Desktop",
          "de": "Desktop",
          "es": "Escritorio",
          "it": "Desktop",
          "nl": "Bureaublad"
         },
         "color": "#15161A",
         "box": [
          0.3164,
          0.12,
          0.5724,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "F12",
        "place": {
         "x": 0.4974,
         "y": 0.78889,
         "width": 0.15208,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/quit.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/quit_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/quit_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "restart",
        "action": "restart",
        "shortcut": "F11",
        "text": {
         "text": {
          "fr": "Redémarrer",
          "en": "Restart",
          "de": "Neu starten",
          "es": "Reiniciar",
          "it": "Riavvia",
          "nl": "Herstarten"
         },
         "color": "#15161A",
         "box": [
          0.2865,
          0.12,
          0.6094,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "place": {
         "x": 0.65938,
         "y": 0.78889,
         "width": 0.1625,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/restart.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/restart_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/restart_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "shutdown",
        "action": "shutdown",
        "text": {
         "text": "exit",
         "color": "#15161A",
         "box": [
          0.3348,
          0.12,
          0.5463,
          0.76
         ],
         "size": 0.36,
         "lines": 2,
         "upper": true
        },
        "shortcut": "escape",
        "confirm": "realy-stop",
        "place": {
         "x": 0.83177,
         "y": 0.78889,
         "width": 0.14219,
         "height": 0.10185
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/main/shutdown.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/shutdown_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/main/shutdown_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "infos",
        "action": "infos",
        "shortcut": "F9",
        "visible": false
       }
      ],
      "show_version": {
       "x": 0.88542,
       "y": 0.92222,
       "width": 0.09896,
       "height": 0.05556
      },
      "removed": [
       "game-Ho_One",
       "netcreate",
       "netjoin"
      ]
     },
     "miscellaneous": {
      "layout": "tiles",
      "style": "miscellaneous",
      "shortcuts": {
       "show": false
      },
      "title": {
       "text": "parameters",
       "size": 0.5,
       "color": "#15161A",
       "box": [
        0.05,
        0.05,
        0.9,
        0.9
       ],
       "background": {
        "color": "transparent",
        "fit": "contain",
        "image": "images/menus/divers/titre.png"
       },
       "place": {
        "x": 0.04135,
        "y": 0.03724,
        "width": 0.91791,
        "height": 0.08353
       }
      },
      "buttons": [
       {
        "id": "firstnames",
        "action": "favorite_players",
        "text": {
         "text": "my-players",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F1",
        "place": {
         "x": 0.04115,
         "y": 0.1537,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/firstnames.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/firstnames_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/firstnames_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "games",
        "action": "favorite_games",
        "text": {
         "text": "favorites-games",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F2",
        "place": {
         "x": 0.50469,
         "y": 0.1537,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/games.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/games_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/games_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "online-settings",
        "action": "online_settings",
        "text": {
         "text": "online-settings",
         "color": "#15161A",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F3",
        "place": {
         "x": 0.04115,
         "y": 0.25648,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/online.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/online_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/online_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "customization",
        "action": "customization",
        "text": {
         "text": "customization",
         "color": "#15161A",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F4",
        "place": {
         "x": 0.50469,
         "y": 0.25648,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/customization.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/customization_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/customization_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "animations",
        "action": "animations",
        "text": {
         "text": "animations",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F5",
        "place": {
         "x": 0.04115,
         "y": 0.35926,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/animations.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/animations_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/animations_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup",
        "action": "menu:settings",
        "text": {
         "text": "setup",
         "color": "#15161A",
         "box": [
          0.1033,
          0.08,
          0.8667,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F7",
        "place": {
         "x": 0.50469,
         "y": 0.35926,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/setup.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/setup_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/setup_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "backups",
        "action": "backups",
        "text": {
         "text": "backups",
         "color": "#15161A",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F8",
        "place": {
         "x": 0.04115,
         "y": 0.46204,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/backups.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/backups_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/backups_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "exhibition",
        "action": "exhibition",
        "text": {
         "text": "exhibition",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F9",
        "place": {
         "x": 0.50469,
         "y": 0.46204,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/exhibition.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/exhibition_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/exhibition_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "raspy2dmd",
        "action": "raspy2dmd",
        "text": {
         "text": "raspy2dmd",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F10",
        "place": {
         "x": 0.04115,
         "y": 0.56481,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/raspy2dmd.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/raspy2dmd_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/raspy2dmd_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "edit-screens",
        "action": "edit_screens",
        "text": {
         "text": "edit-screens",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F11",
        "place": {
         "x": 0.50469,
         "y": 0.56481,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/edit-screens.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/edit-screens_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/edit-screens_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "autodarts",
        "action": "autodarts",
        "text": {
         "text": "autodarts",
         "color": "#15161A",
         "box": [
          0.1021,
          0.08,
          0.8679,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "shortcut": "F12",
        "place": {
         "x": 0.04115,
         "y": 0.66759,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/autodarts.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/autodarts_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/autodarts_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "granboard",
        "action": "granboard",
        "text": {
         "text": "granboard",
         "color": "#15161A",
         "box": [
          0.101,
          0.08,
          0.869,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "place": {
         "x": 0.50469,
         "y": 0.66759,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/granboard.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/granboard_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/granboard_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "voice",
        "action": "voice",
        "text": {
         "text": "voice",
         "color": "#15161A",
         "box": [
          0.0998,
          0.08,
          0.8702,
          0.84
         ],
         "size": 0.42,
         "lines": 1
        },
        "place": {
         "x": 0.27292,
         "y": 0.77037,
         "width": 0.45417,
         "height": 0.08889
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/voice.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/voice_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/voice_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "back",
        "action": "back",
        "text": {
         "text": "back",
         "color": "#15161A",
         "box": [
          0.3012,
          0.08,
          0.6488,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "shortcut": "escape",
        "footer": "left",
        "place": {
         "x": 0.04115,
         "y": 0.89167,
         "width": 0.12187,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/back.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/back_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/back_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "update",
        "action": "update",
        "text": {
         "text": "btn_update",
         "color": "#15161A",
         "box": [
          0.1666,
          0.08,
          0.7834,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "footer": "right",
        "place": {
         "x": 0.73854,
         "y": 0.89167,
         "width": 0.22031,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/divers/update.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/update_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/divers/update_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       }
      ],
      "info": [
       {
        "name": "ips",
        "place": {
         "x": 0.17969,
         "y": 0.91204,
         "width": 0.17708,
         "height": 0.03148
        }
       },
       {
        "name": "rpi_version",
        "place": {
         "x": 0.36719,
         "y": 0.91204,
         "width": 0.17708,
         "height": 0.03148
        }
       },
       {
        "name": "version",
        "place": {
         "x": 0.55469,
         "y": 0.91204,
         "width": 0.17448,
         "height": 0.03148
        }
       }
      ]
     },
     "settings": {
      "layout": "tiles",
      "style": "settings",
      "shortcuts": {
       "show": false
      },
      "title": {
       "text": "setup",
       "size": 0.5,
       "color": "#15161A",
       "box": [
        0.05,
        0.05,
        0.9,
        0.9
       ],
       "background": {
        "color": "transparent",
        "fit": "contain",
        "image": "images/menus/parametrage/titre.png"
       },
       "place": {
        "x": 0.04135,
        "y": 0.03724,
        "width": 0.91791,
        "height": 0.08353
       }
      },
      "buttons": [
       {
        "id": "setup-buttons",
        "action": "setup_buttons",
        "text": {
         "text": "setup-buttons",
         "color": "#15161A",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F1",
        "place": {
         "x": 0.04115,
         "y": 0.1537,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-buttons.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-buttons_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-buttons_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-pinleds",
        "action": "setup_pins_leds",
        "text": {
         "text": "setup-pinsleds",
         "color": "#15161A",
         "box": [
          0.2045,
          0.08,
          0.7655,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F2",
        "place": {
         "x": 0.35,
         "y": 0.1537,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-pinleds.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-pinleds_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-pinleds_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-leds",
        "action": "setup_leds",
        "text": {
         "text": "setup-leds",
         "color": "#15161A",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F3",
        "place": {
         "x": 0.65885,
         "y": 0.1537,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-leds.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-leds_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-leds_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-couleurs-segments",
        "action": "setup_segment_colors",
        "text": {
         "text": "setup-couleurs-segments",
         "color": "#15161A",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F4",
        "place": {
         "x": 0.04115,
         "y": 0.32685,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-couleurs-segments.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-couleurs-segments_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-couleurs-segments_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "setup-cam",
        "action": "setup_camera",
        "text": {
         "text": "setup-cam",
         "color": "#15161A",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F5",
        "place": {
         "x": 0.35,
         "y": 0.32685,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/setup-cam.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-cam_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/setup-cam_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "usb-pads",
        "action": "usb_pads",
        "text": {
         "text": "usb-pads",
         "color": "#15161A",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "place": {
         "x": 0.65885,
         "y": 0.32685,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/usb-pads.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/usb-pads_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/usb-pads_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "coins",
        "action": "coins",
        "text": {
         "text": "coins",
         "color": "#15161A",
         "box": [
          0.2079,
          0.08,
          0.7621,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "place": {
         "x": 0.19583,
         "y": 0.5,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/coins.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/coins_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/coins_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "button-leds",
        "action": "button_leds",
        "text": {
         "text": "button-leds",
         "color": "#15161A",
         "box": [
          0.2045,
          0.08,
          0.7655,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F10",
        "place": {
         "x": 0.50469,
         "y": 0.5,
         "width": 0.29948,
         "height": 0.15648
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/button-leds.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/button-leds_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/button-leds_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "test-buttons",
        "action": "test_buttons",
        "text": {
         "text": "test-buttons",
         "color": "#15161A",
         "box": [
          0.2033,
          0.08,
          0.7667,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F6",
        "place": {
         "x": 0.04115,
         "y": 0.70185,
         "width": 0.29948,
         "height": 0.1463
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/test-buttons.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-buttons_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-buttons_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "test-target",
        "action": "test_target",
        "text": {
         "text": "test-target",
         "color": "#15161A",
         "box": [
          0.2033,
          0.08,
          0.7667,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F7",
        "place": {
         "x": 0.35,
         "y": 0.70185,
         "width": 0.29948,
         "height": 0.1463
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/test-target.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-target_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-target_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "test-toys",
        "action": "test_toys",
        "text": {
         "text": "test-toys",
         "color": "#15161A",
         "box": [
          0.1964,
          0.08,
          0.7736,
          0.84
         ],
         "size": 0.235,
         "lines": 2
        },
        "shortcut": "F8",
        "place": {
         "x": 0.65885,
         "y": 0.70185,
         "width": 0.29948,
         "height": 0.1463
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/test-toys.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-toys_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/test-toys_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "back",
        "action": "back",
        "text": {
         "text": "back",
         "color": "#15161A",
         "box": [
          0.3012,
          0.08,
          0.6488,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "shortcut": "escape",
        "footer": "left",
        "place": {
         "x": 0.04115,
         "y": 0.89167,
         "width": 0.12187,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/back.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/back_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/back_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       },
       {
        "id": "reset",
        "action": "reset",
        "text": {
         "text": "reset",
         "color": "#15161A",
         "box": [
          0.2389,
          0.08,
          0.7111,
          0.84
         ],
         "size": 0.4,
         "lines": 1
        },
        "shortcut": "F9",
        "place": {
         "x": 0.80521,
         "y": 0.89167,
         "width": 0.15365,
         "height": 0.0713
        },
        "shape": "rectangle",
        "background": {
         "color": "transparent",
         "image": "images/menus/parametrage/reset.png",
         "fit": "contain"
        },
        "selected": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/reset_selectionne.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#F4F4F6"
         }
        },
        "pressed": {
         "background": {
          "color": "transparent",
          "image": "images/menus/parametrage/reset_enfonce.png",
          "fit": "contain"
         },
         "border": {
          "width": 0
         },
         "text": {
          "color": "#FFFFFF"
         }
        },
        "border": {
         "width": 0
        }
       }
      ]
     },
     "games": {
      "style": "classic",
      "area": {
       "x": 0.0172,
       "y": 0.1509,
       "width": 0.4141,
       "height": 0.7019
      }
     },
     "players": {
      "places": {
       "sets": {
        "x": 0.0286,
        "y": 0.8815,
        "width": 0.087,
        "height": 0.0815
       },
       "tiles": {
        "x": 0.0,
        "y": 0.1676,
        "width": 1.0,
        "height": 0.738
       },
       "back": {
        "x": 0.7146,
        "y": 0.9056,
        "width": 0.125,
        "height": 0.0574
       },
       "final": {
        "x": 0.8542,
        "y": 0.9056,
        "width": 0.125,
        "height": 0.0602
       }
      },
      "hidden": [
       "mode",
       "shake"
      ]
     },
     "journey": {
      "decor": "theme"
     },
     "categories": {
      "journey": {
       "places": {
        "panels": {
         "x": 0.17708,
         "y": 0.18148,
         "width": 0.80208,
         "height": 0.67963
        },
        "back": {
         "x": 0.19271,
         "y": 0.89444,
         "width": 0.125,
         "height": 0.07407
        }
       }
      }
     }
    }
   }
  }
 },
 "images": {
  "official": {
   "images/avatars/animaux/aigle.png": "assets/img/official/images/avatars/animaux/aigle.webp",
   "images/avatars/humains/femme_01.png": "assets/img/official/images/avatars/humains/femme_01.webp",
   "images/avatars/robots_espace/robot_steampunk.png": "assets/img/official/images/avatars/robots_espace/robot_steampunk.webp",
   "images/icons/player_remove.png": "assets/img/official/images/icons/player_remove.webp",
   "images/logos_menu/321_Zlip.png": "assets/img/official/images/logos_menu/321_Zlip.webp",
   "images/logos_menu/Balltrap.png": "assets/img/official/images/logos_menu/Balltrap.webp",
   "images/logos_menu/Baseball.png": "assets/img/official/images/logos_menu/Baseball.webp",
   "images/logos_menu/Batard.png": "assets/img/official/images/logos_menu/Batard.webp",
   "images/logos_menu/Bermuda_Triangle.png": "assets/img/official/images/logos_menu/Bermuda_Triangle.webp",
   "images/logos_menu/Big6.png": "assets/img/official/images/logos_menu/Big6.webp",
   "images/logos_menu/Bingo.png": "assets/img/official/images/logos_menu/Bingo.webp",
   "images/logos_menu/Bob27.png": "assets/img/official/images/logos_menu/Bob27.webp",
   "images/logos_menu/Bowling.png": "assets/img/official/images/logos_menu/Bowling.webp",
   "images/logos_menu/Bulls.png": "assets/img/official/images/logos_menu/Bulls.webp",
   "images/logos_menu/By_Fives.png": "assets/img/official/images/logos_menu/By_Fives.webp",
   "images/logos_menu/Castle.png": "assets/img/official/images/logos_menu/Castle.webp",
   "images/logos_menu/Challenge.png": "assets/img/official/images/logos_menu/Challenge.webp",
   "images/logos_menu/Chaos.png": "assets/img/official/images/logos_menu/Chaos.webp",
   "images/logos_menu/Chti_501.png": "assets/img/official/images/logos_menu/Chti_501.webp",
   "images/logos_menu/Color.png": "assets/img/official/images/logos_menu/Color.webp",
   "images/logos_menu/Conquer.png": "assets/img/official/images/logos_menu/Conquer.webp",
   "images/logos_menu/Cricket.png": "assets/img/official/images/logos_menu/Cricket.webp",
   "images/logos_menu/Cul_de_chouette.png": "assets/img/official/images/logos_menu/Cul_de_chouette.webp",
   "images/logos_menu/Dragon.png": "assets/img/official/images/logos_menu/Dragon.webp",
   "images/logos_menu/Duel.png": "assets/img/official/images/logos_menu/Duel.webp",
   "images/logos_menu/Dungeon.png": "assets/img/official/images/logos_menu/Dungeon.webp",
   "images/logos_menu/Fiesta.png": "assets/img/official/images/logos_menu/Fiesta.webp",
   "images/logos_menu/Fiesta_0.png": "assets/img/official/images/logos_menu/Fiesta_0.webp",
   "images/logos_menu/Fighters.png": "assets/img/official/images/logos_menu/Fighters.webp",
   "images/logos_menu/Football.png": "assets/img/official/images/logos_menu/Football.webp",
   "images/logos_menu/GameOfGoose.png": "assets/img/official/images/logos_menu/GameOfGoose.webp",
   "images/logos_menu/GameOfGoose_0.png": "assets/img/official/images/logos_menu/GameOfGoose_0.webp",
   "images/logos_menu/Golf.png": "assets/img/official/images/logos_menu/Golf.webp",
   "images/logos_menu/Hangman.png": "assets/img/official/images/logos_menu/Hangman.webp",
   "images/logos_menu/High_Score.png": "assets/img/official/images/logos_menu/High_Score.webp",
   "images/logos_menu/Ho_One.png": "assets/img/official/images/logos_menu/Ho_One.webp",
   "images/logos_menu/Horse.png": "assets/img/official/images/logos_menu/Horse.webp",
   "images/logos_menu/Incendie.png": "assets/img/official/images/logos_menu/Incendie.webp",
   "images/logos_menu/Kapital.png": "assets/img/official/images/logos_menu/Kapital.webp",
   "images/logos_menu/Killer.png": "assets/img/official/images/logos_menu/Killer.webp",
   "images/logos_menu/Kinito.png": "assets/img/official/images/logos_menu/Kinito.webp",
   "images/logos_menu/Low_Score.png": "assets/img/official/images/logos_menu/Low_Score.webp",
   "images/logos_menu/Mickey.png": "assets/img/official/images/logos_menu/Mickey.webp",
   "images/logos_menu/Morpion.png": "assets/img/official/images/logos_menu/Morpion.webp",
   "images/logos_menu/Othello.png": "assets/img/official/images/logos_menu/Othello.webp",
   "images/logos_menu/Pingpong.png": "assets/img/official/images/logos_menu/Pingpong.webp",
   "images/logos_menu/Practice.png": "assets/img/official/images/logos_menu/Practice.webp",
   "images/logos_menu/Puissance4.png": "assets/img/official/images/logos_menu/Puissance4.webp",
   "images/logos_menu/Punch-Out.png": "assets/img/official/images/logos_menu/Punch-Out.webp",
   "images/logos_menu/Pursuit.png": "assets/img/official/images/logos_menu/Pursuit.webp",
   "images/logos_menu/Risk.png": "assets/img/official/images/logos_menu/Risk.webp",
   "images/logos_menu/Robin_Drink.png": "assets/img/official/images/logos_menu/Robin_Drink.webp",
   "images/logos_menu/Robin_Strip.png": "assets/img/official/images/logos_menu/Robin_Strip.webp",
   "images/logos_menu/Round_the_clock.png": "assets/img/official/images/logos_menu/Round_the_clock.webp",
   "images/logos_menu/Routine.png": "assets/img/official/images/logos_menu/Routine.webp",
   "images/logos_menu/Sabotage.png": "assets/img/official/images/logos_menu/Sabotage.webp",
   "images/logos_menu/Scram_Cricket.png": "assets/img/official/images/logos_menu/Scram_Cricket.webp",
   "images/logos_menu/Shanghai.png": "assets/img/official/images/logos_menu/Shanghai.webp",
   "images/logos_menu/Shoot-out.png": "assets/img/official/images/logos_menu/Shoot-out.webp",
   "images/logos_menu/Simon.png": "assets/img/official/images/logos_menu/Simon.webp",
   "images/logos_menu/Slider.png": "assets/img/official/images/logos_menu/Slider.webp",
   "images/logos_menu/Snooker.png": "assets/img/official/images/logos_menu/Snooker.webp",
   "images/logos_menu/Switch.png": "assets/img/official/images/logos_menu/Switch.webp",
   "images/logos_menu/Target.png": "assets/img/official/images/logos_menu/Target.webp",
   "images/logos_menu/Tennis.png": "assets/img/official/images/logos_menu/Tennis.webp",
   "images/logos_menu/Tower.png": "assets/img/official/images/logos_menu/Tower.webp",
   "images/logos_menu/Treasure.png": "assets/img/official/images/logos_menu/Treasure.webp",
   "images/logos_menu/Up_Down_Count_Up.png": "assets/img/official/images/logos_menu/Up_Down_Count_Up.webp",
   "images/logos_menu/Voleur.png": "assets/img/official/images/logos_menu/Voleur.webp",
   "images/logos_menu/Yahtzydarts.png": "assets/img/official/images/logos_menu/Yahtzydarts.webp",
   "images/logos_menu/menu_classic/classic_1.png": "assets/img/official/images/logos_menu/menu_classic/classic_1.webp",
   "images/logos_menu/menu_classic/classic_2.png": "assets/img/official/images/logos_menu/menu_classic/classic_2.webp",
   "images/logos_menu/menu_classic/classics.png": "assets/img/official/images/logos_menu/menu_classic/classics.webp",
   "images/logos_menu/menu_classic/classics_2.png": "assets/img/official/images/logos_menu/menu_classic/classics_2.webp",
   "images/logos_menu/menu_favoris/favoris.png": "assets/img/official/images/logos_menu/menu_favoris/favoris.webp",
   "images/logos_menu/menu_favoris/favoris_2.png": "assets/img/official/images/logos_menu/menu_favoris/favoris_2.webp",
   "images/logos_menu/menu_fun/fun.png": "assets/img/official/images/logos_menu/menu_fun/fun.webp",
   "images/logos_menu/menu_fun/fun_1.png": "assets/img/official/images/logos_menu/menu_fun/fun_1.webp",
   "images/logos_menu/menu_fun/fun_2.png": "assets/img/official/images/logos_menu/menu_fun/fun_2.webp",
   "images/logos_menu/menu_sport/sport_1.png": "assets/img/official/images/logos_menu/menu_sport/sport_1.webp",
   "images/logos_menu/menu_sport/sport_2.png": "assets/img/official/images/logos_menu/menu_sport/sport_2.webp",
   "images/logos_menu/menu_sport/sports.png": "assets/img/official/images/logos_menu/menu_sport/sports.webp",
   "images/logos_menu/menu_sport/sports_2.png": "assets/img/official/images/logos_menu/menu_sport/sports_2.webp",
   "images/type_classic.jpg": "assets/img/official/images/type_classic.jpg",
   "images/type_favoris.jpg": "assets/img/official/images/type_favoris.jpg",
   "images/type_fun.jpg": "assets/img/official/images/type_fun.jpg",
   "images/type_sport.jpg": "assets/img/official/images/type_sport.jpg",
   "images/background.png": "assets/img/official/images/background.jpg",
   "images/background_clear.png": "assets/img/official/images/background_clear.jpg"
  },
  "clear": {},
  "sombre": {
   "images/background/background.png": "assets/img/sombre/images/background/background.jpg",
   "images/logos_menu/321_Zlip.png": "assets/img/sombre/images/logos_menu/321_Zlip.webp",
   "images/logos_menu/Balltrap.png": "assets/img/sombre/images/logos_menu/Balltrap.webp",
   "images/logos_menu/Baseball.png": "assets/img/sombre/images/logos_menu/Baseball.webp",
   "images/logos_menu/Batard.png": "assets/img/sombre/images/logos_menu/Batard.webp",
   "images/logos_menu/Bermuda_Triangle.png": "assets/img/sombre/images/logos_menu/Bermuda_Triangle.webp",
   "images/logos_menu/Big6.png": "assets/img/sombre/images/logos_menu/Big6.webp",
   "images/logos_menu/Bingo.png": "assets/img/sombre/images/logos_menu/Bingo.webp",
   "images/logos_menu/Bob27.png": "assets/img/sombre/images/logos_menu/Bob27.webp",
   "images/logos_menu/Bowling.png": "assets/img/sombre/images/logos_menu/Bowling.webp",
   "images/logos_menu/Bulls.png": "assets/img/sombre/images/logos_menu/Bulls.webp",
   "images/logos_menu/By_Fives.png": "assets/img/sombre/images/logos_menu/By_Fives.webp",
   "images/logos_menu/Castle.png": "assets/img/sombre/images/logos_menu/Castle.webp",
   "images/logos_menu/Challenge.png": "assets/img/sombre/images/logos_menu/Challenge.webp",
   "images/logos_menu/Chaos.png": "assets/img/sombre/images/logos_menu/Chaos.webp",
   "images/logos_menu/Chti_501.png": "assets/img/sombre/images/logos_menu/Chti_501.webp",
   "images/logos_menu/Color.png": "assets/img/sombre/images/logos_menu/Color.webp",
   "images/logos_menu/Conquer.png": "assets/img/sombre/images/logos_menu/Conquer.webp",
   "images/logos_menu/Cricket.png": "assets/img/sombre/images/logos_menu/Cricket.webp",
   "images/logos_menu/Cul_de_chouette.png": "assets/img/sombre/images/logos_menu/Cul_de_chouette.webp",
   "images/logos_menu/Dragon.png": "assets/img/sombre/images/logos_menu/Dragon.webp",
   "images/logos_menu/Duel.png": "assets/img/sombre/images/logos_menu/Duel.webp",
   "images/logos_menu/Dungeon.png": "assets/img/sombre/images/logos_menu/Dungeon.webp",
   "images/logos_menu/Fiesta.png": "assets/img/sombre/images/logos_menu/Fiesta.webp",
   "images/logos_menu/Fighters.png": "assets/img/sombre/images/logos_menu/Fighters.webp",
   "images/logos_menu/Football.png": "assets/img/sombre/images/logos_menu/Football.webp",
   "images/logos_menu/GameOfGoose.png": "assets/img/sombre/images/logos_menu/GameOfGoose.webp",
   "images/logos_menu/Golf.png": "assets/img/sombre/images/logos_menu/Golf.webp",
   "images/logos_menu/Hangman.png": "assets/img/sombre/images/logos_menu/Hangman.webp",
   "images/logos_menu/High_Score.png": "assets/img/sombre/images/logos_menu/High_Score.webp",
   "images/logos_menu/Ho_One.png": "assets/img/sombre/images/logos_menu/Ho_One.webp",
   "images/logos_menu/Horse.png": "assets/img/sombre/images/logos_menu/Horse.webp",
   "images/logos_menu/Incendie.png": "assets/img/sombre/images/logos_menu/Incendie.webp",
   "images/logos_menu/Kapital.png": "assets/img/sombre/images/logos_menu/Kapital.webp",
   "images/logos_menu/Killer.png": "assets/img/sombre/images/logos_menu/Killer.webp",
   "images/logos_menu/Kinito.png": "assets/img/sombre/images/logos_menu/Kinito.webp",
   "images/logos_menu/Low_Score.png": "assets/img/sombre/images/logos_menu/Low_Score.webp",
   "images/logos_menu/Mickey.png": "assets/img/sombre/images/logos_menu/Mickey.webp",
   "images/logos_menu/Morpion.png": "assets/img/sombre/images/logos_menu/Morpion.webp",
   "images/logos_menu/Othello.png": "assets/img/sombre/images/logos_menu/Othello.webp",
   "images/logos_menu/Pingpong.png": "assets/img/sombre/images/logos_menu/Pingpong.webp",
   "images/logos_menu/Practice.png": "assets/img/sombre/images/logos_menu/Practice.webp",
   "images/logos_menu/Puissance4.png": "assets/img/sombre/images/logos_menu/Puissance4.webp",
   "images/logos_menu/Punch-Out.png": "assets/img/sombre/images/logos_menu/Punch-Out.webp",
   "images/logos_menu/Pursuit.png": "assets/img/sombre/images/logos_menu/Pursuit.webp",
   "images/logos_menu/Risk.png": "assets/img/sombre/images/logos_menu/Risk.webp",
   "images/logos_menu/Robin_Drink.png": "assets/img/sombre/images/logos_menu/Robin_Drink.webp",
   "images/logos_menu/Robin_Strip.png": "assets/img/sombre/images/logos_menu/Robin_Strip.webp",
   "images/logos_menu/Round_the_clock.png": "assets/img/sombre/images/logos_menu/Round_the_clock.webp",
   "images/logos_menu/Routine.png": "assets/img/sombre/images/logos_menu/Routine.webp",
   "images/logos_menu/Sabotage.png": "assets/img/sombre/images/logos_menu/Sabotage.webp",
   "images/logos_menu/Scram_Cricket.png": "assets/img/sombre/images/logos_menu/Scram_Cricket.webp",
   "images/logos_menu/Shanghai.png": "assets/img/sombre/images/logos_menu/Shanghai.webp",
   "images/logos_menu/Shoot-out.png": "assets/img/sombre/images/logos_menu/Shoot-out.webp",
   "images/logos_menu/Simon.png": "assets/img/sombre/images/logos_menu/Simon.webp",
   "images/logos_menu/Slider.png": "assets/img/sombre/images/logos_menu/Slider.webp",
   "images/logos_menu/Snooker.png": "assets/img/sombre/images/logos_menu/Snooker.webp",
   "images/logos_menu/Switch.png": "assets/img/sombre/images/logos_menu/Switch.webp",
   "images/logos_menu/Target.png": "assets/img/sombre/images/logos_menu/Target.webp",
   "images/logos_menu/Tennis.png": "assets/img/sombre/images/logos_menu/Tennis.webp",
   "images/logos_menu/Tower.png": "assets/img/sombre/images/logos_menu/Tower.webp",
   "images/logos_menu/Treasure.png": "assets/img/sombre/images/logos_menu/Treasure.webp",
   "images/logos_menu/Up_Down_Count_Up.png": "assets/img/sombre/images/logos_menu/Up_Down_Count_Up.webp",
   "images/logos_menu/Voleur.png": "assets/img/sombre/images/logos_menu/Voleur.webp",
   "images/logos_menu/Yahtzydarts.png": "assets/img/sombre/images/logos_menu/Yahtzydarts.webp",
   "images/logos_menu/menu_classic/classic_1.png": "assets/img/sombre/images/logos_menu/menu_classic/classic_1.webp",
   "images/logos_menu/menu_favoris/favoris.png": "assets/img/sombre/images/logos_menu/menu_favoris/favoris.webp",
   "images/logos_menu/menu_fun/fun.png": "assets/img/sombre/images/logos_menu/menu_fun/fun.webp",
   "images/logos_menu/menu_sport/sport_1.png": "assets/img/sombre/images/logos_menu/menu_sport/sport_1.webp",
   "images/menus/divers/animations.png": "assets/img/sombre/images/menus/divers/animations.webp",
   "images/menus/divers/animations_enfonce.png": "assets/img/sombre/images/menus/divers/animations_enfonce.webp",
   "images/menus/divers/animations_selectionne.png": "assets/img/sombre/images/menus/divers/animations_selectionne.webp",
   "images/menus/divers/autodarts.png": "assets/img/sombre/images/menus/divers/autodarts.webp",
   "images/menus/divers/autodarts_enfonce.png": "assets/img/sombre/images/menus/divers/autodarts_enfonce.webp",
   "images/menus/divers/autodarts_selectionne.png": "assets/img/sombre/images/menus/divers/autodarts_selectionne.webp",
   "images/menus/divers/back.png": "assets/img/sombre/images/menus/divers/back.webp",
   "images/menus/divers/back_enfonce.png": "assets/img/sombre/images/menus/divers/back_enfonce.webp",
   "images/menus/divers/back_selectionne.png": "assets/img/sombre/images/menus/divers/back_selectionne.webp",
   "images/menus/divers/backups.png": "assets/img/sombre/images/menus/divers/backups.webp",
   "images/menus/divers/backups_enfonce.png": "assets/img/sombre/images/menus/divers/backups_enfonce.webp",
   "images/menus/divers/backups_selectionne.png": "assets/img/sombre/images/menus/divers/backups_selectionne.webp",
   "images/menus/divers/customization.png": "assets/img/sombre/images/menus/divers/customization.webp",
   "images/menus/divers/customization_enfonce.png": "assets/img/sombre/images/menus/divers/customization_enfonce.webp",
   "images/menus/divers/customization_selectionne.png": "assets/img/sombre/images/menus/divers/customization_selectionne.webp",
   "images/menus/divers/edit-screens.png": "assets/img/sombre/images/menus/divers/edit-screens.webp",
   "images/menus/divers/edit-screens_enfonce.png": "assets/img/sombre/images/menus/divers/edit-screens_enfonce.webp",
   "images/menus/divers/edit-screens_selectionne.png": "assets/img/sombre/images/menus/divers/edit-screens_selectionne.webp",
   "images/menus/divers/exhibition.png": "assets/img/sombre/images/menus/divers/exhibition.webp",
   "images/menus/divers/exhibition_enfonce.png": "assets/img/sombre/images/menus/divers/exhibition_enfonce.webp",
   "images/menus/divers/exhibition_selectionne.png": "assets/img/sombre/images/menus/divers/exhibition_selectionne.webp",
   "images/menus/divers/firstnames.png": "assets/img/sombre/images/menus/divers/firstnames.webp",
   "images/menus/divers/firstnames_enfonce.png": "assets/img/sombre/images/menus/divers/firstnames_enfonce.webp",
   "images/menus/divers/firstnames_selectionne.png": "assets/img/sombre/images/menus/divers/firstnames_selectionne.webp",
   "images/menus/divers/games.png": "assets/img/sombre/images/menus/divers/games.webp",
   "images/menus/divers/games_enfonce.png": "assets/img/sombre/images/menus/divers/games_enfonce.webp",
   "images/menus/divers/games_selectionne.png": "assets/img/sombre/images/menus/divers/games_selectionne.webp",
   "images/menus/divers/granboard.png": "assets/img/sombre/images/menus/divers/granboard.webp",
   "images/menus/divers/granboard_enfonce.png": "assets/img/sombre/images/menus/divers/granboard_enfonce.webp",
   "images/menus/divers/granboard_selectionne.png": "assets/img/sombre/images/menus/divers/granboard_selectionne.webp",
   "images/menus/divers/online.png": "assets/img/sombre/images/menus/divers/online.webp",
   "images/menus/divers/online_enfonce.png": "assets/img/sombre/images/menus/divers/online_enfonce.webp",
   "images/menus/divers/online_selectionne.png": "assets/img/sombre/images/menus/divers/online_selectionne.webp",
   "images/menus/divers/raspy2dmd.png": "assets/img/sombre/images/menus/divers/raspy2dmd.webp",
   "images/menus/divers/raspy2dmd_enfonce.png": "assets/img/sombre/images/menus/divers/raspy2dmd_enfonce.webp",
   "images/menus/divers/raspy2dmd_selectionne.png": "assets/img/sombre/images/menus/divers/raspy2dmd_selectionne.webp",
   "images/menus/divers/setup.png": "assets/img/sombre/images/menus/divers/setup.webp",
   "images/menus/divers/setup_enfonce.png": "assets/img/sombre/images/menus/divers/setup_enfonce.webp",
   "images/menus/divers/setup_selectionne.png": "assets/img/sombre/images/menus/divers/setup_selectionne.webp",
   "images/menus/divers/titre.png": "assets/img/sombre/images/menus/divers/titre.webp",
   "images/menus/divers/update.png": "assets/img/sombre/images/menus/divers/update.webp",
   "images/menus/divers/update_enfonce.png": "assets/img/sombre/images/menus/divers/update_enfonce.webp",
   "images/menus/divers/update_selectionne.png": "assets/img/sombre/images/menus/divers/update_selectionne.webp",
   "images/menus/divers/voice.png": "assets/img/sombre/images/menus/divers/voice.webp",
   "images/menus/divers/voice_enfonce.png": "assets/img/sombre/images/menus/divers/voice_enfonce.webp",
   "images/menus/divers/voice_selectionne.png": "assets/img/sombre/images/menus/divers/voice_selectionne.webp",
   "images/menus/main/button1.png": "assets/img/sombre/images/menus/main/button1.webp",
   "images/menus/main/button1_enfonce.png": "assets/img/sombre/images/menus/main/button1_enfonce.webp",
   "images/menus/main/button1_selectionne.png": "assets/img/sombre/images/menus/main/button1_selectionne.webp",
   "images/menus/main/button2.png": "assets/img/sombre/images/menus/main/button2.webp",
   "images/menus/main/button2_enfonce.png": "assets/img/sombre/images/menus/main/button2_enfonce.webp",
   "images/menus/main/button2_selectionne.png": "assets/img/sombre/images/menus/main/button2_selectionne.webp",
   "images/menus/main/button3.png": "assets/img/sombre/images/menus/main/button3.webp",
   "images/menus/main/button3_enfonce.png": "assets/img/sombre/images/menus/main/button3_enfonce.webp",
   "images/menus/main/button3_selectionne.png": "assets/img/sombre/images/menus/main/button3_selectionne.webp",
   "images/menus/main/button4.png": "assets/img/sombre/images/menus/main/button4.webp",
   "images/menus/main/button4_enfonce.png": "assets/img/sombre/images/menus/main/button4_enfonce.webp",
   "images/menus/main/button4_selectionne.png": "assets/img/sombre/images/menus/main/button4_selectionne.webp",
   "images/menus/main/gallery.png": "assets/img/sombre/images/menus/main/gallery.webp",
   "images/menus/main/gallery_enfonce.png": "assets/img/sombre/images/menus/main/gallery_enfonce.webp",
   "images/menus/main/gallery_selectionne.png": "assets/img/sombre/images/menus/main/gallery_selectionne.webp",
   "images/menus/main/local.png": "assets/img/sombre/images/menus/main/local.webp",
   "images/menus/main/local_enfonce.png": "assets/img/sombre/images/menus/main/local_enfonce.webp",
   "images/menus/main/local_selectionne.png": "assets/img/sombre/images/menus/main/local_selectionne.webp",
   "images/menus/main/miscellaneous.png": "assets/img/sombre/images/menus/main/miscellaneous.webp",
   "images/menus/main/miscellaneous_enfonce.png": "assets/img/sombre/images/menus/main/miscellaneous_enfonce.webp",
   "images/menus/main/miscellaneous_selectionne.png": "assets/img/sombre/images/menus/main/miscellaneous_selectionne.webp",
   "images/menus/main/network.png": "assets/img/sombre/images/menus/main/network.webp",
   "images/menus/main/network_enfonce.png": "assets/img/sombre/images/menus/main/network_enfonce.webp",
   "images/menus/main/network_selectionne.png": "assets/img/sombre/images/menus/main/network_selectionne.webp",
   "images/menus/main/quit.png": "assets/img/sombre/images/menus/main/quit.webp",
   "images/menus/main/quit_enfonce.png": "assets/img/sombre/images/menus/main/quit_enfonce.webp",
   "images/menus/main/quit_selectionne.png": "assets/img/sombre/images/menus/main/quit_selectionne.webp",
   "images/menus/main/restart.png": "assets/img/sombre/images/menus/main/restart.webp",
   "images/menus/main/restart_enfonce.png": "assets/img/sombre/images/menus/main/restart_enfonce.webp",
   "images/menus/main/restart_selectionne.png": "assets/img/sombre/images/menus/main/restart_selectionne.webp",
   "images/menus/main/shutdown.png": "assets/img/sombre/images/menus/main/shutdown.webp",
   "images/menus/main/shutdown_enfonce.png": "assets/img/sombre/images/menus/main/shutdown_enfonce.webp",
   "images/menus/main/shutdown_selectionne.png": "assets/img/sombre/images/menus/main/shutdown_selectionne.webp",
   "images/menus/main/trophees.png": "assets/img/sombre/images/menus/main/trophees.webp",
   "images/menus/main/trophees_enfonce.png": "assets/img/sombre/images/menus/main/trophees_enfonce.webp",
   "images/menus/main/trophees_selectionne.png": "assets/img/sombre/images/menus/main/trophees_selectionne.webp",
   "images/menus/parametrage/back.png": "assets/img/sombre/images/menus/parametrage/back.webp",
   "images/menus/parametrage/back_enfonce.png": "assets/img/sombre/images/menus/parametrage/back_enfonce.webp",
   "images/menus/parametrage/back_selectionne.png": "assets/img/sombre/images/menus/parametrage/back_selectionne.webp",
   "images/menus/parametrage/button-leds.png": "assets/img/sombre/images/menus/parametrage/button-leds.webp",
   "images/menus/parametrage/button-leds_enfonce.png": "assets/img/sombre/images/menus/parametrage/button-leds_enfonce.webp",
   "images/menus/parametrage/button-leds_selectionne.png": "assets/img/sombre/images/menus/parametrage/button-leds_selectionne.webp",
   "images/menus/parametrage/coins.png": "assets/img/sombre/images/menus/parametrage/coins.webp",
   "images/menus/parametrage/coins_enfonce.png": "assets/img/sombre/images/menus/parametrage/coins_enfonce.webp",
   "images/menus/parametrage/coins_selectionne.png": "assets/img/sombre/images/menus/parametrage/coins_selectionne.webp",
   "images/menus/parametrage/reset.png": "assets/img/sombre/images/menus/parametrage/reset.webp",
   "images/menus/parametrage/reset_enfonce.png": "assets/img/sombre/images/menus/parametrage/reset_enfonce.webp",
   "images/menus/parametrage/reset_selectionne.png": "assets/img/sombre/images/menus/parametrage/reset_selectionne.webp",
   "images/menus/parametrage/setup-buttons.png": "assets/img/sombre/images/menus/parametrage/setup-buttons.webp",
   "images/menus/parametrage/setup-buttons_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-buttons_enfonce.webp",
   "images/menus/parametrage/setup-buttons_selectionne.png": "assets/img/sombre/images/menus/parametrage/setup-buttons_selectionne.webp",
   "images/menus/parametrage/setup-cam.png": "assets/img/sombre/images/menus/parametrage/setup-cam.webp",
   "images/menus/parametrage/setup-cam_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-cam_enfonce.webp",
   "images/menus/parametrage/setup-cam_selectionne.png": "assets/img/sombre/images/menus/parametrage/setup-cam_selectionne.webp",
   "images/menus/parametrage/setup-couleurs-segments.png": "assets/img/sombre/images/menus/parametrage/setup-couleurs-segments.webp",
   "images/menus/parametrage/setup-couleurs-segments_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-couleurs-segments_enfonce.webp",
   "images/menus/parametrage/setup-couleurs-segments_selectionne.png": "assets/img/sombre/images/menus/parametrage/setup-couleurs-segments_selectionne.webp",
   "images/menus/parametrage/setup-leds.png": "assets/img/sombre/images/menus/parametrage/setup-leds.webp",
   "images/menus/parametrage/setup-leds_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-leds_enfonce.webp",
   "images/menus/parametrage/setup-leds_selectionne.png": "assets/img/sombre/images/menus/parametrage/setup-leds_selectionne.webp",
   "images/menus/parametrage/setup-pinleds.png": "assets/img/sombre/images/menus/parametrage/setup-pinleds.webp",
   "images/menus/parametrage/setup-pinleds_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-pinleds_enfonce.webp",
   "images/menus/parametrage/setup-pinleds_selectionne.png": "assets/img/sombre/images/menus/parametrage/setup-pinleds_selectionne.webp",
   "images/menus/parametrage/test-buttons.png": "assets/img/sombre/images/menus/parametrage/test-buttons.webp",
   "images/menus/parametrage/test-buttons_enfonce.png": "assets/img/sombre/images/menus/parametrage/test-buttons_enfonce.webp",
   "images/menus/parametrage/test-buttons_selectionne.png": "assets/img/sombre/images/menus/parametrage/test-buttons_selectionne.webp",
   "images/menus/parametrage/test-target.png": "assets/img/sombre/images/menus/parametrage/test-target.webp",
   "images/menus/parametrage/test-target_enfonce.png": "assets/img/sombre/images/menus/parametrage/test-target_enfonce.webp",
   "images/menus/parametrage/test-target_selectionne.png": "assets/img/sombre/images/menus/parametrage/test-target_selectionne.webp",
   "images/menus/parametrage/test-toys.png": "assets/img/sombre/images/menus/parametrage/test-toys.webp",
   "images/menus/parametrage/test-toys_enfonce.png": "assets/img/sombre/images/menus/parametrage/test-toys_enfonce.webp",
   "images/menus/parametrage/test-toys_selectionne.png": "assets/img/sombre/images/menus/parametrage/test-toys_selectionne.webp",
   "images/menus/parametrage/titre.png": "assets/img/sombre/images/menus/parametrage/titre.webp",
   "images/menus/parametrage/usb-pads.png": "assets/img/sombre/images/menus/parametrage/usb-pads.webp",
   "images/menus/parametrage/usb-pads_enfonce.png": "assets/img/sombre/images/menus/parametrage/usb-pads_enfonce.webp",
   "images/menus/parametrage/usb-pads_selectionne.png": "assets/img/sombre/images/menus/parametrage/usb-pads_selectionne.webp",
   "images/type_classic.jpg": "assets/img/sombre/images/type_classic.jpg",
   "images/type_favoris.jpg": "assets/img/sombre/images/type_favoris.jpg",
   "images/type_fun.jpg": "assets/img/sombre/images/type_fun.jpg",
   "images/type_sport.jpg": "assets/img/sombre/images/type_sport.jpg"
  },
  "clair": {
   "images/background/background.png": "assets/img/clair/images/background/background.jpg",
   "images/logos_menu/321_Zlip.png": "assets/img/clair/images/logos_menu/321_Zlip.webp",
   "images/logos_menu/Balltrap.png": "assets/img/clair/images/logos_menu/Balltrap.webp",
   "images/logos_menu/Baseball.png": "assets/img/clair/images/logos_menu/Baseball.webp",
   "images/logos_menu/Batard.png": "assets/img/clair/images/logos_menu/Batard.webp",
   "images/logos_menu/Bermuda_Triangle.png": "assets/img/clair/images/logos_menu/Bermuda_Triangle.webp",
   "images/logos_menu/Big6.png": "assets/img/clair/images/logos_menu/Big6.webp",
   "images/logos_menu/Bingo.png": "assets/img/clair/images/logos_menu/Bingo.webp",
   "images/logos_menu/Bob27.png": "assets/img/clair/images/logos_menu/Bob27.webp",
   "images/logos_menu/Bowling.png": "assets/img/clair/images/logos_menu/Bowling.webp",
   "images/logos_menu/Bulls.png": "assets/img/clair/images/logos_menu/Bulls.webp",
   "images/logos_menu/By_Fives.png": "assets/img/clair/images/logos_menu/By_Fives.webp",
   "images/logos_menu/Castle.png": "assets/img/clair/images/logos_menu/Castle.webp",
   "images/logos_menu/Challenge.png": "assets/img/clair/images/logos_menu/Challenge.webp",
   "images/logos_menu/Chaos.png": "assets/img/clair/images/logos_menu/Chaos.webp",
   "images/logos_menu/Chti_501.png": "assets/img/clair/images/logos_menu/Chti_501.webp",
   "images/logos_menu/Color.png": "assets/img/clair/images/logos_menu/Color.webp",
   "images/logos_menu/Conquer.png": "assets/img/clair/images/logos_menu/Conquer.webp",
   "images/logos_menu/Cricket.png": "assets/img/clair/images/logos_menu/Cricket.webp",
   "images/logos_menu/Cul_de_chouette.png": "assets/img/clair/images/logos_menu/Cul_de_chouette.webp",
   "images/logos_menu/Dragon.png": "assets/img/clair/images/logos_menu/Dragon.webp",
   "images/logos_menu/Duel.png": "assets/img/clair/images/logos_menu/Duel.webp",
   "images/logos_menu/Dungeon.png": "assets/img/clair/images/logos_menu/Dungeon.webp",
   "images/logos_menu/Fiesta.png": "assets/img/clair/images/logos_menu/Fiesta.webp",
   "images/logos_menu/Fighters.png": "assets/img/clair/images/logos_menu/Fighters.webp",
   "images/logos_menu/Football.png": "assets/img/clair/images/logos_menu/Football.webp",
   "images/logos_menu/GameOfGoose.png": "assets/img/clair/images/logos_menu/GameOfGoose.webp",
   "images/logos_menu/Golf.png": "assets/img/clair/images/logos_menu/Golf.webp",
   "images/logos_menu/Hangman.png": "assets/img/clair/images/logos_menu/Hangman.webp",
   "images/logos_menu/High_Score.png": "assets/img/clair/images/logos_menu/High_Score.webp",
   "images/logos_menu/Ho_One.png": "assets/img/clair/images/logos_menu/Ho_One.webp",
   "images/logos_menu/Horse.png": "assets/img/clair/images/logos_menu/Horse.webp",
   "images/logos_menu/Incendie.png": "assets/img/clair/images/logos_menu/Incendie.webp",
   "images/logos_menu/Kapital.png": "assets/img/clair/images/logos_menu/Kapital.webp",
   "images/logos_menu/Killer.png": "assets/img/clair/images/logos_menu/Killer.webp",
   "images/logos_menu/Kinito.png": "assets/img/clair/images/logos_menu/Kinito.webp",
   "images/logos_menu/Low_Score.png": "assets/img/clair/images/logos_menu/Low_Score.webp",
   "images/logos_menu/Mickey.png": "assets/img/clair/images/logos_menu/Mickey.webp",
   "images/logos_menu/Morpion.png": "assets/img/clair/images/logos_menu/Morpion.webp",
   "images/logos_menu/Othello.png": "assets/img/clair/images/logos_menu/Othello.webp",
   "images/logos_menu/Pingpong.png": "assets/img/clair/images/logos_menu/Pingpong.webp",
   "images/logos_menu/Practice.png": "assets/img/clair/images/logos_menu/Practice.webp",
   "images/logos_menu/Puissance4.png": "assets/img/clair/images/logos_menu/Puissance4.webp",
   "images/logos_menu/Punch-Out.png": "assets/img/clair/images/logos_menu/Punch-Out.webp",
   "images/logos_menu/Pursuit.png": "assets/img/clair/images/logos_menu/Pursuit.webp",
   "images/logos_menu/Risk.png": "assets/img/clair/images/logos_menu/Risk.webp",
   "images/logos_menu/Robin_Drink.png": "assets/img/clair/images/logos_menu/Robin_Drink.webp",
   "images/logos_menu/Robin_Strip.png": "assets/img/clair/images/logos_menu/Robin_Strip.webp",
   "images/logos_menu/Round_the_clock.png": "assets/img/clair/images/logos_menu/Round_the_clock.webp",
   "images/logos_menu/Routine.png": "assets/img/clair/images/logos_menu/Routine.webp",
   "images/logos_menu/Sabotage.png": "assets/img/clair/images/logos_menu/Sabotage.webp",
   "images/logos_menu/Scram_Cricket.png": "assets/img/clair/images/logos_menu/Scram_Cricket.webp",
   "images/logos_menu/Shanghai.png": "assets/img/clair/images/logos_menu/Shanghai.webp",
   "images/logos_menu/Shoot-out.png": "assets/img/clair/images/logos_menu/Shoot-out.webp",
   "images/logos_menu/Simon.png": "assets/img/clair/images/logos_menu/Simon.webp",
   "images/logos_menu/Slider.png": "assets/img/clair/images/logos_menu/Slider.webp",
   "images/logos_menu/Snooker.png": "assets/img/clair/images/logos_menu/Snooker.webp",
   "images/logos_menu/Switch.png": "assets/img/clair/images/logos_menu/Switch.webp",
   "images/logos_menu/Target.png": "assets/img/clair/images/logos_menu/Target.webp",
   "images/logos_menu/Tennis.png": "assets/img/clair/images/logos_menu/Tennis.webp",
   "images/logos_menu/Tower.png": "assets/img/clair/images/logos_menu/Tower.webp",
   "images/logos_menu/Treasure.png": "assets/img/clair/images/logos_menu/Treasure.webp",
   "images/logos_menu/Up_Down_Count_Up.png": "assets/img/clair/images/logos_menu/Up_Down_Count_Up.webp",
   "images/logos_menu/Voleur.png": "assets/img/clair/images/logos_menu/Voleur.webp",
   "images/logos_menu/Yahtzydarts.png": "assets/img/clair/images/logos_menu/Yahtzydarts.webp",
   "images/logos_menu/menu_classic/classic_1.png": "assets/img/sombre/images/logos_menu/menu_classic/classic_1.webp",
   "images/logos_menu/menu_favoris/favoris.png": "assets/img/sombre/images/logos_menu/menu_favoris/favoris.webp",
   "images/logos_menu/menu_fun/fun.png": "assets/img/sombre/images/logos_menu/menu_fun/fun.webp",
   "images/logos_menu/menu_sport/sport_1.png": "assets/img/sombre/images/logos_menu/menu_sport/sport_1.webp",
   "images/menus/divers/animations.png": "assets/img/clair/images/menus/divers/animations.webp",
   "images/menus/divers/animations_enfonce.png": "assets/img/sombre/images/menus/divers/animations_enfonce.webp",
   "images/menus/divers/animations_selectionne.png": "assets/img/clair/images/menus/divers/animations_selectionne.webp",
   "images/menus/divers/autodarts.png": "assets/img/clair/images/menus/divers/autodarts.webp",
   "images/menus/divers/autodarts_enfonce.png": "assets/img/sombre/images/menus/divers/autodarts_enfonce.webp",
   "images/menus/divers/autodarts_selectionne.png": "assets/img/clair/images/menus/divers/autodarts_selectionne.webp",
   "images/menus/divers/back.png": "assets/img/clair/images/menus/divers/back.webp",
   "images/menus/divers/back_enfonce.png": "assets/img/sombre/images/menus/divers/back_enfonce.webp",
   "images/menus/divers/back_selectionne.png": "assets/img/clair/images/menus/divers/back_selectionne.webp",
   "images/menus/divers/backups.png": "assets/img/clair/images/menus/divers/backups.webp",
   "images/menus/divers/backups_enfonce.png": "assets/img/sombre/images/menus/divers/backups_enfonce.webp",
   "images/menus/divers/backups_selectionne.png": "assets/img/clair/images/menus/divers/backups_selectionne.webp",
   "images/menus/divers/customization.png": "assets/img/clair/images/menus/divers/customization.webp",
   "images/menus/divers/customization_enfonce.png": "assets/img/sombre/images/menus/divers/customization_enfonce.webp",
   "images/menus/divers/customization_selectionne.png": "assets/img/clair/images/menus/divers/customization_selectionne.webp",
   "images/menus/divers/edit-screens.png": "assets/img/clair/images/menus/divers/edit-screens.webp",
   "images/menus/divers/edit-screens_enfonce.png": "assets/img/sombre/images/menus/divers/edit-screens_enfonce.webp",
   "images/menus/divers/edit-screens_selectionne.png": "assets/img/clair/images/menus/divers/edit-screens_selectionne.webp",
   "images/menus/divers/exhibition.png": "assets/img/clair/images/menus/divers/exhibition.webp",
   "images/menus/divers/exhibition_enfonce.png": "assets/img/sombre/images/menus/divers/exhibition_enfonce.webp",
   "images/menus/divers/exhibition_selectionne.png": "assets/img/clair/images/menus/divers/exhibition_selectionne.webp",
   "images/menus/divers/firstnames.png": "assets/img/clair/images/menus/divers/firstnames.webp",
   "images/menus/divers/firstnames_enfonce.png": "assets/img/sombre/images/menus/divers/firstnames_enfonce.webp",
   "images/menus/divers/firstnames_selectionne.png": "assets/img/clair/images/menus/divers/firstnames_selectionne.webp",
   "images/menus/divers/games.png": "assets/img/clair/images/menus/divers/games.webp",
   "images/menus/divers/games_enfonce.png": "assets/img/sombre/images/menus/divers/games_enfonce.webp",
   "images/menus/divers/games_selectionne.png": "assets/img/clair/images/menus/divers/games_selectionne.webp",
   "images/menus/divers/granboard.png": "assets/img/clair/images/menus/divers/granboard.webp",
   "images/menus/divers/granboard_enfonce.png": "assets/img/sombre/images/menus/divers/granboard_enfonce.webp",
   "images/menus/divers/granboard_selectionne.png": "assets/img/clair/images/menus/divers/granboard_selectionne.webp",
   "images/menus/divers/online.png": "assets/img/clair/images/menus/divers/online.webp",
   "images/menus/divers/online_enfonce.png": "assets/img/sombre/images/menus/divers/online_enfonce.webp",
   "images/menus/divers/online_selectionne.png": "assets/img/clair/images/menus/divers/online_selectionne.webp",
   "images/menus/divers/raspy2dmd.png": "assets/img/clair/images/menus/divers/raspy2dmd.webp",
   "images/menus/divers/raspy2dmd_enfonce.png": "assets/img/sombre/images/menus/divers/raspy2dmd_enfonce.webp",
   "images/menus/divers/raspy2dmd_selectionne.png": "assets/img/clair/images/menus/divers/raspy2dmd_selectionne.webp",
   "images/menus/divers/setup.png": "assets/img/clair/images/menus/divers/setup.webp",
   "images/menus/divers/setup_enfonce.png": "assets/img/sombre/images/menus/divers/setup_enfonce.webp",
   "images/menus/divers/setup_selectionne.png": "assets/img/clair/images/menus/divers/setup_selectionne.webp",
   "images/menus/divers/titre.png": "assets/img/clair/images/menus/divers/titre.webp",
   "images/menus/divers/update.png": "assets/img/clair/images/menus/divers/update.webp",
   "images/menus/divers/update_enfonce.png": "assets/img/sombre/images/menus/divers/update_enfonce.webp",
   "images/menus/divers/update_selectionne.png": "assets/img/clair/images/menus/divers/update_selectionne.webp",
   "images/menus/divers/voice.png": "assets/img/clair/images/menus/divers/voice.webp",
   "images/menus/divers/voice_enfonce.png": "assets/img/sombre/images/menus/divers/voice_enfonce.webp",
   "images/menus/divers/voice_selectionne.png": "assets/img/clair/images/menus/divers/voice_selectionne.webp",
   "images/menus/main/button1.png": "assets/img/clair/images/menus/main/button1.webp",
   "images/menus/main/button1_enfonce.png": "assets/img/sombre/images/menus/main/button1_enfonce.webp",
   "images/menus/main/button1_selectionne.png": "assets/img/clair/images/menus/main/button1_selectionne.webp",
   "images/menus/main/button2.png": "assets/img/clair/images/menus/main/button2.webp",
   "images/menus/main/button2_enfonce.png": "assets/img/sombre/images/menus/main/button2_enfonce.webp",
   "images/menus/main/button2_selectionne.png": "assets/img/clair/images/menus/main/button2_selectionne.webp",
   "images/menus/main/button3.png": "assets/img/clair/images/menus/main/button3.webp",
   "images/menus/main/button3_enfonce.png": "assets/img/sombre/images/menus/main/button3_enfonce.webp",
   "images/menus/main/button3_selectionne.png": "assets/img/clair/images/menus/main/button3_selectionne.webp",
   "images/menus/main/button4.png": "assets/img/clair/images/menus/main/button4.webp",
   "images/menus/main/button4_enfonce.png": "assets/img/sombre/images/menus/main/button4_enfonce.webp",
   "images/menus/main/button4_selectionne.png": "assets/img/clair/images/menus/main/button4_selectionne.webp",
   "images/menus/main/gallery.png": "assets/img/clair/images/menus/main/gallery.webp",
   "images/menus/main/gallery_enfonce.png": "assets/img/sombre/images/menus/main/gallery_enfonce.webp",
   "images/menus/main/gallery_selectionne.png": "assets/img/clair/images/menus/main/gallery_selectionne.webp",
   "images/menus/main/local.png": "assets/img/clair/images/menus/main/local.webp",
   "images/menus/main/local_enfonce.png": "assets/img/sombre/images/menus/main/local_enfonce.webp",
   "images/menus/main/local_selectionne.png": "assets/img/clair/images/menus/main/local_selectionne.webp",
   "images/menus/main/miscellaneous.png": "assets/img/clair/images/menus/main/miscellaneous.webp",
   "images/menus/main/miscellaneous_enfonce.png": "assets/img/sombre/images/menus/main/miscellaneous_enfonce.webp",
   "images/menus/main/miscellaneous_selectionne.png": "assets/img/clair/images/menus/main/miscellaneous_selectionne.webp",
   "images/menus/main/network.png": "assets/img/clair/images/menus/main/network.webp",
   "images/menus/main/network_enfonce.png": "assets/img/sombre/images/menus/main/network_enfonce.webp",
   "images/menus/main/network_selectionne.png": "assets/img/clair/images/menus/main/network_selectionne.webp",
   "images/menus/main/quit.png": "assets/img/clair/images/menus/main/quit.webp",
   "images/menus/main/quit_enfonce.png": "assets/img/sombre/images/menus/main/quit_enfonce.webp",
   "images/menus/main/quit_selectionne.png": "assets/img/clair/images/menus/main/quit_selectionne.webp",
   "images/menus/main/restart.png": "assets/img/clair/images/menus/main/restart.webp",
   "images/menus/main/restart_enfonce.png": "assets/img/sombre/images/menus/main/restart_enfonce.webp",
   "images/menus/main/restart_selectionne.png": "assets/img/clair/images/menus/main/restart_selectionne.webp",
   "images/menus/main/shutdown.png": "assets/img/clair/images/menus/main/shutdown.webp",
   "images/menus/main/shutdown_enfonce.png": "assets/img/sombre/images/menus/main/shutdown_enfonce.webp",
   "images/menus/main/shutdown_selectionne.png": "assets/img/clair/images/menus/main/shutdown_selectionne.webp",
   "images/menus/main/trophees.png": "assets/img/clair/images/menus/main/trophees.webp",
   "images/menus/main/trophees_enfonce.png": "assets/img/sombre/images/menus/main/trophees_enfonce.webp",
   "images/menus/main/trophees_selectionne.png": "assets/img/clair/images/menus/main/trophees_selectionne.webp",
   "images/menus/parametrage/back.png": "assets/img/clair/images/menus/parametrage/back.webp",
   "images/menus/parametrage/back_enfonce.png": "assets/img/sombre/images/menus/parametrage/back_enfonce.webp",
   "images/menus/parametrage/back_selectionne.png": "assets/img/clair/images/menus/parametrage/back_selectionne.webp",
   "images/menus/parametrage/button-leds.png": "assets/img/clair/images/menus/parametrage/button-leds.webp",
   "images/menus/parametrage/button-leds_enfonce.png": "assets/img/sombre/images/menus/parametrage/button-leds_enfonce.webp",
   "images/menus/parametrage/button-leds_selectionne.png": "assets/img/clair/images/menus/parametrage/button-leds_selectionne.webp",
   "images/menus/parametrage/coins.png": "assets/img/clair/images/menus/parametrage/coins.webp",
   "images/menus/parametrage/coins_enfonce.png": "assets/img/sombre/images/menus/parametrage/coins_enfonce.webp",
   "images/menus/parametrage/coins_selectionne.png": "assets/img/clair/images/menus/parametrage/coins_selectionne.webp",
   "images/menus/parametrage/reset.png": "assets/img/clair/images/menus/parametrage/reset.webp",
   "images/menus/parametrage/reset_enfonce.png": "assets/img/sombre/images/menus/parametrage/reset_enfonce.webp",
   "images/menus/parametrage/reset_selectionne.png": "assets/img/clair/images/menus/parametrage/reset_selectionne.webp",
   "images/menus/parametrage/setup-buttons.png": "assets/img/clair/images/menus/parametrage/setup-buttons.webp",
   "images/menus/parametrage/setup-buttons_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-buttons_enfonce.webp",
   "images/menus/parametrage/setup-buttons_selectionne.png": "assets/img/clair/images/menus/parametrage/setup-buttons_selectionne.webp",
   "images/menus/parametrage/setup-cam.png": "assets/img/clair/images/menus/parametrage/setup-cam.webp",
   "images/menus/parametrage/setup-cam_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-cam_enfonce.webp",
   "images/menus/parametrage/setup-cam_selectionne.png": "assets/img/clair/images/menus/parametrage/setup-cam_selectionne.webp",
   "images/menus/parametrage/setup-couleurs-segments.png": "assets/img/clair/images/menus/parametrage/setup-couleurs-segments.webp",
   "images/menus/parametrage/setup-couleurs-segments_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-couleurs-segments_enfonce.webp",
   "images/menus/parametrage/setup-couleurs-segments_selectionne.png": "assets/img/clair/images/menus/parametrage/setup-couleurs-segments_selectionne.webp",
   "images/menus/parametrage/setup-leds.png": "assets/img/clair/images/menus/parametrage/setup-leds.webp",
   "images/menus/parametrage/setup-leds_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-leds_enfonce.webp",
   "images/menus/parametrage/setup-leds_selectionne.png": "assets/img/clair/images/menus/parametrage/setup-leds_selectionne.webp",
   "images/menus/parametrage/setup-pinleds.png": "assets/img/clair/images/menus/parametrage/setup-pinleds.webp",
   "images/menus/parametrage/setup-pinleds_enfonce.png": "assets/img/sombre/images/menus/parametrage/setup-pinleds_enfonce.webp",
   "images/menus/parametrage/setup-pinleds_selectionne.png": "assets/img/clair/images/menus/parametrage/setup-pinleds_selectionne.webp",
   "images/menus/parametrage/test-buttons.png": "assets/img/clair/images/menus/parametrage/test-buttons.webp",
   "images/menus/parametrage/test-buttons_enfonce.png": "assets/img/sombre/images/menus/parametrage/test-buttons_enfonce.webp",
   "images/menus/parametrage/test-buttons_selectionne.png": "assets/img/clair/images/menus/parametrage/test-buttons_selectionne.webp",
   "images/menus/parametrage/test-target.png": "assets/img/clair/images/menus/parametrage/test-target.webp",
   "images/menus/parametrage/test-target_enfonce.png": "assets/img/sombre/images/menus/parametrage/test-target_enfonce.webp",
   "images/menus/parametrage/test-target_selectionne.png": "assets/img/clair/images/menus/parametrage/test-target_selectionne.webp",
   "images/menus/parametrage/test-toys.png": "assets/img/clair/images/menus/parametrage/test-toys.webp",
   "images/menus/parametrage/test-toys_enfonce.png": "assets/img/sombre/images/menus/parametrage/test-toys_enfonce.webp",
   "images/menus/parametrage/test-toys_selectionne.png": "assets/img/clair/images/menus/parametrage/test-toys_selectionne.webp",
   "images/menus/parametrage/titre.png": "assets/img/clair/images/menus/parametrage/titre.webp",
   "images/menus/parametrage/usb-pads.png": "assets/img/clair/images/menus/parametrage/usb-pads.webp",
   "images/menus/parametrage/usb-pads_enfonce.png": "assets/img/sombre/images/menus/parametrage/usb-pads_enfonce.webp",
   "images/menus/parametrage/usb-pads_selectionne.png": "assets/img/clair/images/menus/parametrage/usb-pads_selectionne.webp",
   "images/type_classic.jpg": "assets/img/sombre/images/type_classic.jpg",
   "images/type_favoris.jpg": "assets/img/sombre/images/type_favoris.jpg",
   "images/type_fun.jpg": "assets/img/sombre/images/type_fun.jpg",
   "images/type_sport.jpg": "assets/img/sombre/images/type_sport.jpg"
  }
 },
 "fonts": {
  "Baldur.ttf": "assets/fonts/Baldur.ttf",
  "Becker.ttf": "assets/fonts/Becker.ttf",
  "Blackwood.ttf": "assets/fonts/Blackwood.ttf",
  "Campfire.ttf": "assets/fonts/Campfire.ttf",
  "CarbonBlock.ttf": "assets/fonts/CarbonBlock.ttf",
  "Chizz.ttf": "assets/fonts/Chizz.ttf",
  "Digital.ttf": "assets/fonts/Digital.ttf",
  "Erika.ttf": "assets/fonts/Erika.ttf",
  "Fabrik.ttf": "assets/fonts/Fabrik.ttf",
  "FreeSansBold.ttf": "assets/fonts/FreeSansBold.ttf",
  "Impact.ttf": "assets/fonts/Impact.ttf",
  "Kamikzon.ttf": "assets/fonts/Kamikzon.ttf",
  "MaPolice.ttf": "assets/fonts/MaPolice.ttf",
  "MagicSchool.ttf": "assets/fonts/MagicSchool.ttf",
  "Magnetob.ttf": "assets/fonts/Magnetob.ttf",
  "Moderna.ttf": "assets/fonts/Moderna.ttf",
  "Monoglyceride.ttf": "assets/fonts/Monoglyceride.ttf",
  "MorrisRoman.ttf": "assets/fonts/MorrisRoman.ttf",
  "PirataOne.ttf": "assets/fonts/PirataOne.ttf",
  "Purisa.ttf": "assets/fonts/Purisa.ttf",
  "SonOfTmU.ttf": "assets/fonts/SonOfTmU.ttf",
  "Unispace.ttf": "assets/fonts/Unispace.ttf",
  "comic-sans-ms.ttf": "assets/fonts/comic-sans-ms.ttf",
  "unicode.compacta.ttf": "assets/fonts/unicode.compacta.ttf",
  "NotoSansDisplay_SemiCondensed-BoldItalic.ttf": "assets/fonts/NotoSansDisplay_SemiCondensed-BoldItalic.ttf",
  "CompactaBT.ttf": "assets/fonts/CompactaBT.ttf"
 },
 "texts": {
  "fr": {
   "Batard-name": "Bâtard",
   "Bermuda_Triangle-name": "Triangle des Bermudes",
   "Big6-name": "Big 6",
   "Bob27-name": "Bob '27",
   "By_Fives-name": "By 5",
   "Chti_501-name": "Ch'ti 501",
   "Ho_One-name": "'01",
   "add-favorite": "Ajouter aux favoris",
   "animated-background": "Fond animé",
   "animated-background-auto": "Automatique ({rate} images/s sur ce Pi)",
   "animated-background-auto-short": "Auto ({rate}/s)",
   "animated-background-auto-still": "Automatique (image fixe sur ce Pi)",
   "animated-background-auto-still-short": "Auto (fixe)",
   "animated-background-choose": "Fond animé : vidéo ou GIF animé, effet, fond dessiné",
   "animated-background-choose-video": "Vidéo ou GIF animé du fond",
   "animated-background-copying": "Copie de la vidéo…",
   "animated-background-cut": "(les {seconds} premières secondes de la vidéo)",
   "animated-background-effect": "Effet dessiné",
   "animated-background-effect-amount": "Quantité",
   "animated-background-effect-color": "Couleur de l'effet",
   "animated-background-effect-speed": "Vitesse",
   "animated-background-fps": "{rate} images/s",
   "animated-background-help": "Le fond animé remplace le fond du thème sur les écrans avant les parties (la vidéo : pas sur ceux qui ont leur propre fond ; l'effet dessiné : sur tous, par-dessus leur fond). La vidéo est préparée une seule fois, en tâche de fond, en pause pendant les parties. Cadence : à régler selon votre borne ; trop d'images par seconde peut la faire ramer.",
   "animated-background-hint": "Valider : changer la ligne (l'aperçu suit) · Sauvegarder pour garder",
   "animated-background-none": "Aucun",
   "animated-background-none-all": "Aucun fond animé",
   "animated-background-preparing": "Préparation de la vidéo : {percent} % (en attendant : une image fixe)",
   "animated-background-rate": "Cadence",
   "animated-background-ready": "Prêt : {frames} images, {seconds} s en boucle",
   "animated-background-saved": "Fond animé enregistré",
   "animated-background-scene": "Fond animé",
   "animated-background-scene-color": "Couleur du fond",
   "animated-background-scenes": "Fonds animés",
   "animated-background-scenes-hint": "Dessinés par la borne, sans vidéo : chacun joué dans l'aperçu",
   "animated-background-state-failed": "Vidéo illisible (voir logs/raspydarts.log) : une image fixe à la place",
   "animated-background-state-none": "Pas de vidéo : le fond du thème",
   "animated-background-state-preparing": "Préparation de la vidéo…",
   "animated-background-state-still": "Image fixe tirée de la vidéo",
   "animated-background-still": "Image fixe",
   "animated-background-type": "Type de fond",
   "animated-background-video": "Média",
   "animated-background-video-none": "À choisir…",
   "animated-effect-amount-few": "Peu",
   "animated-effect-amount-many": "Beaucoup",
   "animated-effect-amount-normal": "Normal",
   "animated-effect-bubbles": "Bulles",
   "animated-effect-color-auto": "Couleurs d'origine",
   "animated-effect-color-blue": "Bleu",
   "animated-effect-color-green": "Vert",
   "animated-effect-color-orange": "Orange",
   "animated-effect-color-purple": "Violet",
   "animated-effect-color-red": "Rouge",
   "animated-effect-color-theme": "Couleur du thème",
   "animated-effect-color-white": "Blanc",
   "animated-effect-color-yellow": "Jaune",
   "animated-effect-confetti": "Confettis",
   "animated-effect-darts": "Fléchettes",
   "animated-effect-fireflies": "Lucioles",
   "animated-effect-hint": "Gauche / droite : changer la valeur · Valider : la liste · Enregistrer pour garder",
   "animated-effect-leaves": "Feuilles d'automne",
   "animated-effect-none": "Aucun",
   "animated-effect-rain": "Pluie",
   "animated-effect-snow": "Neige",
   "animated-effect-sparks": "Étincelles",
   "animated-effect-speed-fast": "Rapide",
   "animated-effect-speed-normal": "Normale",
   "animated-effect-speed-slow": "Lente",
   "animated-effect-twinkles": "Scintillements",
   "animated-scene-dartboard": "Cible lumineuse",
   "animated-scene-fireworks": "Feu d'artifice",
   "animated-scene-logo-bounce": "Logo qui rebondit",
   "animated-scene-logo-spin": "Logo qui tourne",
   "animated-scene-night-sky": "Ciel étoilé",
   "animated-scene-none": "Aucun",
   "animated-scene-shapes": "Formes géométriques",
   "animated-scene-soft-lights": "Lumières douces",
   "animated-scene-starfield": "Voyage dans les étoiles",
   "animated-type-effect": "Effet dessiné",
   "animated-type-help-effect": "Des particules par-dessus le fond de chaque menu (son image ou celle du thème)",
   "animated-type-help-none": "Le fond du thème, sans animation",
   "animated-type-help-scene": "Un fond dessiné par la borne (logo, étoiles, formes), sans vidéo",
   "animated-type-help-scene-effect": "Le fond dessiné par la borne, avec les particules par-dessus",
   "animated-type-help-video": "Une vidéo (MP4, WebM…) ou un GIF animé, préparé une seule fois en tâche de fond",
   "animated-type-none": "Aucun",
   "animated-type-scene": "Fond animé dessiné",
   "animated-type-scene-effect": "Fond animé + effet",
   "animated-type-video": "Vidéo ou GIF animé",
   "animations": "Animations Leds",
   "autodarts": "Autodarts",
   "back": "Retour",
   "back-to-desktop": "Revenir sur le bureau",
   "backups": "Gestion des sauvegardes",
   "btn_update": "Vérifier les mises à jour",
   "button-leds": "LED des boutons",
   "cat-classic": "Classiques",
   "cat-classic-desc": "Les jeux de fléchettes connus : 501, Cricket, Killer…",
   "cat-favorites": "Mes favoris",
   "cat-favorites-desc": "Vos jeux préférés, avec leurs réglages enregistrés",
   "cat-fun": "Fun",
   "cat-fun-desc": "Jeux de société et d'ambiance, joués avec la cible",
   "cat-sport": "Sports",
   "cat-sport-desc": "Le foot, le golf, le bowling… joués aux fléchettes",
   "choice-editor-cards": "Zone des cartes",
   "choice-editor-columns-games": "Jeux par ligne",
   "choice-editor-columns-options": "Colonnes d'options",
   "choice-editor-game-card": "Fiche du jeu",
   "choice-editor-game-title": "Titre du jeu",
   "choice-editor-games": "Zone des jeux",
   "choice-editor-note": "Jeux pâles",
   "choice-editor-option-card": "Descriptif de l'option",
   "choice-editor-options": "Zone des options",
   "choice-editor-portrait": "réglages du mode portrait",
   "choice-editor-reset-all": "Tout remettre comme avant",
   "choice-editor-reset-one": "Remettre comme avant",
   "choice-editor-show-game-card": "Fiche du jeu",
   "choice-editor-show-option-card": "Descriptif de l'option",
   "choose-game": "Choisir ce jeu",
   "chtimiss": "ChtiMISS",
   "coins": "Monnayeur",
   "competition": "Compétition",
   "continue": "Continuer",
   "customization": "Paramétrage du jeu",
   "dmd-backup-menu": "Sauvegardes",
   "dmd-bestwin": "Que le meilleur gagne !",
   "dmd-game-choice": "Choix du jeu",
   "dmd-game-classic": "Jeux classiques",
   "dmd-game-favorites": "Jeux favoris",
   "dmd-game-fun": "Jeux fun",
   "dmd-game-sport": "Jeux de sport",
   "dmd-gif": "GIF des coups",
   "dmd-gif-N": "Non",
   "dmd-gif-O": "Oui",
   "dmd-gif-short-N": "sans GIF",
   "dmd-gif-short-O": "avec GIF",
   "dmd-inherit-general": "Comme pour tous les jeux",
   "dmd-inherit-type": "Comme le type",
   "dmd-my-players": "Mes joueurs",
   "dmd-player-bank": "Banque de joueurs",
   "dmd-player-choice": "Choix des joueurs",
   "dmd-player-favorites": "Joueurs favoris",
   "dmd-score": "Affichage du score",
   "dmd-score-by-game": "Par type et par jeu",
   "dmd-score-general": "Pour tous les jeux",
   "dmd-score-try": "Essayer l'affichage du score",
   "dmd-score-trying": "Essai envoyé à l'afficheur",
   "dmd-score-whole-classic": "Tous les jeux classiques",
   "dmd-score-whole-fun": "Tous les jeux fun",
   "dmd-score-whole-sport": "Tous les jeux sport",
   "dmd-server-favorites": "Serveurs favoris",
   "dmd-style": "Style du score",
   "dmd-style-camera": "Caméra grand écran",
   "dmd-style-cards": "Les cartes",
   "dmd-style-classic": "Classique",
   "dmd-style-drum": "Le tambour",
   "dmd-style-duck": "Chasse aux canards",
   "dmd-style-ducks": "Tir aux canards",
   "dmd-style-help-camera": "Comme Moderne, avec une grande fenêtre de caméra : elle cherche puis filme en gros plan le segment touché. Le tableau est à droite.",
   "dmd-style-help-cards": "Des cartes à jouer révèlent le segment (une carte par multiplicateur), puis une grande carte ; une carte se retourne sur « MISS ».",
   "dmd-style-help-classic": "L'affichage habituel des trois fléchettes, sans fond pendant la partie.",
   "dmd-style-help-drum": "Une baguette frappe le tambour une fois par multiplicateur, la peau s'illumine ; sur un tir manqué, elle frappe le bord.",
   "dmd-style-help-duck": "Un chien de chasse sort des herbes avec le segment touché, et se moque d'un tir manqué. Pendant la partie, fond : ciel de nuit, arbres et herbes.",
   "dmd-style-help-ducks": "Le même stand, avec des canards jaunes qui basculent quand ils sont touchés ; sur un tir manqué, le rideau se déchire.",
   "dmd-style-help-modern": "Une caméra filme la cible : zoom sur le segment touché, la cible explose sur un tir manqué. Pendant la partie, fond : mur de briques et cible.",
   "dmd-style-help-pipes": "Un stand de fête foraine : les pipes éclatent (une par multiplicateur, une rafale pour le bull) ; sur un tir manqué, le rideau se déchire.",
   "dmd-style-help-random": "Un style animé tiré au hasard au début de chaque partie, pour varier l'affichage. Les jeux qui ont leur propre style (Balltrap) le gardent.",
   "dmd-style-help-ringboy": "Le même ring de boxe, avec un ring boy qui présente le segment ; projecteurs et confettis pour le bull, éponge jetée et huées sur un tir manqué. Un nouveau ring boy à chaque joueur.",
   "dmd-style-help-ringgirl": "Un ring de boxe la nuit : une ring girl entre avec un panneau où est écrit le segment, puis il s'affiche en grand ; projecteurs et confettis pour le bull, éponge jetée et huées sur un tir manqué. Une nouvelle ring girl à chaque joueur.",
   "dmd-style-help-shuriken": "Des shurikens se plantent dans des planches (un par multiplicateur, des kunaïs pour le bull) ; sur un tir manqué, ils rebondissent.",
   "dmd-style-help-skater": "Un skateur bombe le segment sur un mur de briques ; sur un tir manqué, il tombe sur un caillou.",
   "dmd-style-help-wave": "Une vague d'estampe japonaise se retire et découvre le segment ; sur un tir manqué, le soleil explose. Pendant la partie : nuages et pétales de cerisier.",
   "dmd-style-modern": "Moderne",
   "dmd-style-pipes": "Tir aux pipes",
   "dmd-style-random": "Aléatoire à chaque partie",
   "dmd-style-ringboy": "Ring boy",
   "dmd-style-ringgirl": "Ring girl",
   "dmd-style-shuriken": "Le shuriken",
   "dmd-style-skater": "Le skateur",
   "dmd-style-wave": "La vague",
   "dmd-version-needed": "Moderne et Chasse aux canards : Raspy2DMD 1.6.2.3 ou plus",
   "dmd-version-needed-1624": "Ce style : Raspy2DMD 1.6.2.4 ou plus",
   "dmd-version-old": "Moderne et Chasse aux canards : Raspy2DMD 1.6.2.3 ou plus (installé : {}) ; le score reste en Classique",
   "dmd-version-old-1624": "Ce style : Raspy2DMD 1.6.2.4 ou plus (installé : {}) ; il est remplacé par Moderne",
   "dmd-wait": "En attente pendant la partie",
   "dmd-wait-N": "Scène du style",
   "dmd-wait-O": "Animation habituelle",
   "down": "Bas",
   "edit-screens": "Modifier les écrans",
   "editor-background": "Fond d'écran",
   "editor-background-all": "Appliquer ce fond à tous les écrans",
   "editor-background-animated": "Fond animé",
   "editor-background-image": "Image",
   "editor-background-theme": "Celui du thème",
   "editor-background-this": "Pour cet écran seulement",
   "editor-delete-button": "Supprimer le bouton « {name} » ?",
   "editor-delete-shown": "Ne plus afficher « {name} » sur cet écran ?",
   "editor-image-default": "Par défaut",
   "editor-name": "Nom",
   "editor-screen-categories": "Type de jeu",
   "editor-screen-games": "Choix du jeu",
   "editor-screen-options": "Options du jeu",
   "editor-screen-players": "Choix des joueurs",
   "exhibition": "Mode exposition",
   "exit": "Quitter",
   "favorite": "Favori",
   "favorite-add-game": "Ajouter aux favoris",
   "favorite-add-options": "Nouveau favori avec ses options",
   "favorite-add-plain": "Nouveau favori sans options",
   "favorite-added": "Ajouté à vos favoris",
   "favorite-already": "Déjà dans vos favoris avec ces réglages",
   "favorite-ask": "Les choisir au lancement",
   "favorite-choose": "Choisir dans la liste des joueurs",
   "favorite-count": "Nombre de joueurs du favori",
   "favorite-define-options": "définir ses options ?",
   "favorite-edit-options": "Modifier les options",
   "favorite-edit-players": "Modifier les joueurs",
   "favorite-empty": "vide",
   "favorite-exists": "Ce favori existe déjà",
   "favorite-generic": "Joueur 1, Joueur 2…",
   "favorite-last": "Les derniers joueurs choisis",
   "favorite-no-options": "Sans options : elles sont choisies à chaque lancement",
   "favorite-not-saved": "Le favori n'a pas pu être enregistré",
   "favorite-numbered": "L'enregistrer aussi comme favori numéroté ?",
   "favorite-numbered-remove": "Retirer ce favori",
   "favorite-numbered-sub": "Favori 1 à 9 : il ne sera dans le menu principal que si le fichier de menus lui donne un bouton (favorite:fav1…)",
   "favorite-options-legend": "Opt. : options définies, sans écran d'options",
   "favorite-options-mark": "Opt.",
   "favorite-options-title": "Options du favori",
   "favorite-pick-sub": "Parmi Mes joueurs",
   "favorite-place-button": "Le placer aussi sur un bouton du menu principal ?",
   "favorite-player": "Joueur",
   "favorite-players": "Joueurs du favori",
   "favorite-players-sub": "Avec quels joueurs le lancer ?",
   "favorite-remove": "Retirer des favoris",
   "favorite-removed": "Favori {number} retiré",
   "favorite-replace": "Remplacer le favori",
   "favorite-save": "Enregistrer",
   "favorite-save-sub": "Choisissez son numéro (un favori déjà enregistré n'est remplacé qu'après confirmation)",
   "favorite-saved": "Favori {number} enregistré",
   "favorite-to-button": "Le placer sur un bouton du menu principal",
   "favorite-too-few": "Il manquera des joueurs. Continuer ?",
   "favorite-too-many": "Les joueurs en trop seront retirés. Continuer ?",
   "favorite-with-options": "avec options",
   "favorite-without-options": "sans options",
   "favorites-games": "Jeux favoris",
   "favorites-players": "Joueurs favoris",
   "favorites-servers": "Serveurs favoris",
   "gallery": "Galerie",
   "game": "Jeu",
   "game-cat": "Catégorie du jeu",
   "game-cat-help": "Touchez une carte, ou visez 20, 3, 11, 6 pour vous déplacer et le centre pour valider",
   "game-list": "Choix du jeu",
   "game-list-help": "Touchez un jeu pour lire sa règle, ou visez 20, 3, 11, 6 pour vous déplacer et le centre pour valider",
   "game-not-playable": "Ne se joue pas à {count} joueurs",
   "game-options": "Options du jeu",
   "game-options-help": "Touchez une option pour la changer, ou visez 20, 3, 11, 6 pour vous déplacer et le centre pour valider",
   "game-playable": "Jouable à {count} joueurs",
   "game-players-only": "{count} joueurs seulement",
   "game-players-pairs": "(par paires)",
   "game-players-range": "Pour : {low} à {high} joueurs",
   "game-players-short": "{low} à {high} joueurs",
   "game-rule": "La règle",
   "game-rule-full": "La règle du jeu",
   "game-type": "Jeu",
   "game-type-local": "Partie simple",
   "game-type-manual": "Créer une partie en réseau",
   "game-type-master": "Rejoindre une partie en réseau",
   "game-type-menu": "Raspydarts",
   "games-count": "{count} jeux",
   "games-count-one": "{count} jeu",
   "granboard": "Cible Bluetooth",
   "journey-decor-game": "Image du jeu",
   "journey-decor-image": "Image choisie",
   "journey-decor-none": "Aucun",
   "journey-decor-theme": "Fond du thème",
   "journey-editor-decor-image": "Image du décor",
   "journey-editor-game": "Le jeu choisi",
   "journey-editor-panel-description": "Description",
   "journey-editor-panel-earlier": "Avancer d'une place",
   "journey-editor-panel-hidden": "caché",
   "journey-editor-panel-image": "Image du volet",
   "journey-editor-panel-later": "Reculer d'une place",
   "journey-editor-panel-logo": "Logo",
   "journey-editor-panel-shown": "affiché",
   "journey-editor-panel-visible": "Affiché",
   "journey-editor-panels": "Volets des types de jeu",
   "journey-editor-panels-edit": "Modifier les volets",
   "journey-editor-players-always": "Choix des joueurs (présentations Cartes et Logos)",
   "journey-editor-row": "Rangée des jeux",
   "journey-editor-rule": "Règle du jeu",
   "journey-editor-screen-players": "Qui joue ? (parcours d'une partie)",
   "journey-editor-title": "Titre de l'écran",
   "journey-editor-veil": "Force du voile",
   "journey-favorite": "Ajouter aux favoris",
   "journey-favorite-direct": "La partie part tout de suite : pas d'écran des options",
   "journey-from-favorite": "Du favori",
   "journey-layout-cards": "Cartes",
   "journey-layout-cards-long": "Cartes (moderne et plus sobre)",
   "journey-layout-journey": "Parcours",
   "journey-layout-journey-long": "Parcours (moderne, avec la colonne des étapes)",
   "journey-layout-tiles": "Logos",
   "journey-layout-tiles-long": "Logos (comme avant : Type de jeu en logos, Choix du jeu et Options en cartes)",
   "journey-more-options": "{count} options de plus",
   "journey-more-options-one": "1 option de plus",
   "journey-more-rule": "+ {count} lignes de règle",
   "journey-more-rule-one": "+ 1 ligne de règle",
   "journey-options": "Derniers réglages",
   "journey-player-one": "1 joueur",
   "journey-players": "{count} joueurs",
   "journey-room": "Quel salon ?",
   "journey-setting-column": "Colonne des étapes",
   "journey-setting-decor": "Décor",
   "journey-setting-layout": "Présentation",
   "journey-step": "Étape {number}",
   "journey-type": "Quel type de jeu ?",
   "journey-values": "Valeurs",
   "journey-who": "Qui joue ?",
   "keep-settings": "Enregistrer ces réglages",
   "launch-game": "Lancer la partie",
   "left": "Reste",
   "leisure": "Loisir",
   "miscellaneous": "Divers (Favoris, paramétrage,...)",
   "mode": "Mode",
   "more-games-below": "encore {count} jeux plus bas",
   "more-games-below-one": "encore 1 jeu plus bas",
   "more-options-below": "encore {count} options plus bas",
   "more-options-below-one": "encore 1 option plus bas",
   "music-player": "Lecteur MP3",
   "music-source": "Source des morceaux",
   "my-players": "Mes joueurs",
   "no": "Non",
   "online-accept": "Accepter",
   "online-change-account": "Changer de compte",
   "online-change-server": "Changer de serveur",
   "online-chat": "Joueurs et chat",
   "online-create": "Créer une partie",
   "online-invite": "Inviter",
   "online-logout": "Déconnexion",
   "online-quick": "Réponses rapides",
   "online-refuse": "Refuser",
   "online-settings": "Réglages jeux en ligne",
   "online-title": "Partie en réseau",
   "online-write": "Écrire",
   "option-advice": "Conseillé : {advice}",
   "option-heading": "Option",
   "option-no-help": "Pas encore d'explication pour cette option : la règle complète la décrit.",
   "option-values": "Valeurs : {values}",
   "options-count": "{count} options",
   "pale-games": "Les jeux pâles ne se jouent pas à {count} ({game} : {players})",
   "parameters": "Paramètres",
   "players-add-player": "Ajouter un joueur",
   "players-add-robot": "Ajouter un robot",
   "players-chip": "{count} joueurs",
   "players-editor-image-add-player": "Image de « Ajouter un joueur »",
   "players-editor-image-add-robot": "Image de « Ajouter un robot »",
   "players-editor-image-remove": "Image du bouton de retrait",
   "players-editor-reset-one": "Remettre à sa place",
   "players-editor-tiles": "Zone des tuiles",
   "players-names": "Choix des joueurs",
   "players-names-subtitle": "Appuyez sur + pour ajouter, - pour supprimer, / pour joueur ordinateur, * pour la couleur du joueur, <Tab> pour mélanger",
   "players-tiles-subtitle": "Choisissez une tuile pour modifier le joueur, + pour ajouter, - pour retirer, * pour changer sa couleur",
   "raspy2dmd": "Afficheur DMD (Raspy2DMD)",
   "realy-stop": "Voulez-vous vraiment quitter ?",
   "remove-favorite": "Supprimer des favoris",
   "reset": "Réinitialiser",
   "restart": "Rejouer",
   "right": "Droite",
   "robot-level-3": "Robot Intermédiaire",
   "robot-name": "Robot",
   "rule-on-phone": "La règle complète sur le téléphone :",
   "save": "Sauvegarder",
   "screens-background": "Fond des écrans",
   "screens-background-replace": "Ces écrans ont un fond à eux : {screens}. Ils prendront ce fond. Continuer ?",
   "sets": "Manches",
   "setup": "Paramétrage matériel",
   "setup-buttons": "Paramétrage des boutons et toys",
   "setup-cam": "Paramétrage de la caméra",
   "setup-card": "Carte et lecture des fléchettes",
   "setup-couleurs-segments": "Paramétrage couleur segment d'origine",
   "setup-leds": "Affectation des leds",
   "setup-pinsleds": "Paramétrage des leds",
   "setup-target-leds": "LED de la cible",
   "shake": "Mélanger",
   "step-game": "Jeu",
   "step-options": "Options",
   "step-play": "Partie",
   "step-players": "Joueurs",
   "step-type": "Type de jeu",
   "tab-camera": "Caméra",
   "tab-devices": "Périphériques",
   "tab-leds": "LED",
   "tab-target": "Cible",
   "tab-tests": "Tests",
   "test-buttons": "Test des boutons",
   "test-target": "Test de la cible",
   "test-toys": "Test des toys",
   "theme-align-center": "Au centre",
   "theme-align-left": "À gauche",
   "theme-align-right": "À droite",
   "theme-back": "Retour",
   "theme-blue": "Bleu",
   "theme-cancel": "Annuler",
   "theme-create": "Créer un thème…",
   "theme-create-bad": "Nom de thème : lettres, chiffres, espaces, - et _ ({most} caractères au plus)",
   "theme-create-copying": "Copie du thème…",
   "theme-create-done": "Thème {name} créé à partir de {theme}",
   "theme-create-exists": "Ce nom est déjà pris par un thème de la borne",
   "theme-create-failed": "Le thème n'a pas pu être créé ou supprimé (voir le journal)",
   "theme-create-name": "Nom du nouveau thème (copie de {theme})",
   "theme-create-space": "Pas assez de place sur la carte ({size} Mo à copier)",
   "theme-customize": "Personnaliser le thème",
   "theme-delete": "Supprimer un thème",
   "theme-delete-done": "Thème {name} supprimé",
   "theme-delete-explain": "Ses fichiers (menus, couleurs, images, sons, vidéos) seront effacés de la borne",
   "theme-delete-none": "Aucun thème à supprimer (le thème utilisé reste)",
   "theme-delete-question": "Supprimer le thème {name} ?",
   "theme-export": "Exporter le thème",
   "theme-export-home": "Sur la borne (Dossier personnel > Exports)",
   "theme-export-media": "Inclure les vidéos et les sons du thème ({size} Mo) ?",
   "theme-export-media-explain": "Non : un fichier bien plus léger (couleurs, menus, images et police)",
   "theme-export-none": "Ce thème n'a pas de dossier à exporter",
   "theme-export-readonly": "Impossible d'écrire dans ce dossier",
   "theme-export-running": "Un export est déjà en cours",
   "theme-export-started": "Export du thème en tâche de fond, vers :",
   "theme-export-to-folder": "Vers un dossier ou une clé USB",
   "theme-export-to-raspyhub": "Vers RaspyHub",
   "theme-export-where": "Exporter le thème : où ?",
   "theme-export-where-hint": "Ouvrez le dossier voulu (une clé USB…), puis « Choisir ce dossier »",
   "theme-fine": "Réglage fin",
   "theme-green": "Vert",
   "theme-group-games": "Jeux",
   "theme-group-general": "Général",
   "theme-group-menus": "Menus",
   "theme-help": "Clic ou flèches : une balise · Clic ou Entrée : changer sa couleur · Échap : les panneaux (* : couleur choisie)",
   "theme-import": "Importer un thème",
   "theme-import-copying": "Copie du thème…",
   "theme-import-exists": "Le thème {theme} existe déjà. Le remplacer ?",
   "theme-import-exists-explain": "Oui : l'ancien est gardé à côté · Non : le nouveau prend un autre nom",
   "theme-import-failed": "Import impossible (voir le journal)",
   "theme-import-folder": "Importer un dossier",
   "theme-import-hint": "Un fichier .zip, ou un dossier ouvert puis « Choisir ce dossier »",
   "theme-import-not-theme": "Ce n'est pas un thème : aucun fichier Colorset.cfg",
   "theme-import-raspyhub": "Télécharger depuis RaspyHub",
   "theme-import-reading": "Lecture du thème…",
   "theme-import-use": "Thème {theme} importé. L'utiliser maintenant ?",
   "theme-import-zip": "Importer un dossier zippé (.zip)",
   "theme-keyboard-mouse": "Molette ou flèches : choisir - Valider : ouvrir ou changer - Appui long ou Échap : retour",
   "theme-new-installed": "Nouveau thème {theme} installé",
   "theme-new-where": "Pour l'utiliser : Paramètres > Modifier les écrans > Thème",
   "theme-none": "Aucune",
   "theme-offer-done": "Thème {theme} mis à jour",
   "theme-offer-explain": "Oui : l'ancien thème est gardé à côté, vos modifications (menus, couleurs) ne sont pas reprises. Non : vous la trouverez plus tard dans Importer un thème.",
   "theme-offer-question": "Une nouvelle version du thème {theme} est disponible ({size} Mo). La télécharger ?",
   "theme-offer-title": "Nouveau thème",
   "theme-origin": "Couleur d'origine du thème",
   "theme-origin-value": "Valeur d'origine du thème",
   "theme-plate-bob27": "Bob's 27",
   "theme-plate-borders": "Bordures et arrondis",
   "theme-plate-description": "Description d'un jeu",
   "theme-plate-fighters": "Fighters / Punch-Out",
   "theme-plate-game": "Écran de jeu",
   "theme-plate-games": "Couleurs utilisées par certains jeux",
   "theme-plate-journey": "Choix d'une partie (parcours)",
   "theme-plate-menus": "Écran principal",
   "theme-plate-messages": "Messages",
   "theme-plate-players": "Couleurs des joueurs",
   "theme-plate-settings": "Listes de réglages et messages d'état",
   "theme-plate-shortcuts": "Raccourcis et alignement des textes",
   "theme-plate-tiles": "Tuiles des joueurs",
   "theme-position-bottom": "Marge en bas",
   "theme-position-left": "Marge à gauche",
   "theme-position-right": "Marge à droite",
   "theme-position-set": "Définir la position…",
   "theme-position-title": "Position du texte dans son emplacement",
   "theme-position-top": "Marge en haut",
   "theme-red": "Rouge",
   "theme-round-max": "Maximum (pilule)",
   "theme-save-question": "Enregistrer le thème ?",
   "theme-shortcut-keys": "Touches F1, F2…",
   "theme-shortcut-none": "Aucun raccourci",
   "theme-tile-auto": "Auto",
   "theme-tile-name-bottom": "Sous l'avatar",
   "theme-tile-name-hidden": "Masqué",
   "theme-tile-name-top": "Au-dessus de l'avatar",
   "theme-tile-remove-bottom-left": "En bas à gauche",
   "theme-tile-remove-bottom-right": "En bas à droite",
   "theme-tile-remove-free": "Position libre",
   "theme-tile-remove-top-left": "En haut à gauche",
   "theme-tile-remove-top-right": "En haut à droite",
   "theme-tile-round": "Rond parfait",
   "theme-tile-round-place": "Position du rond",
   "theme-transparent": "Transparente",
   "theme-valign-bottom": "En bas",
   "theme-valign-top": "En haut",
   "theme-value": "Valeur…",
   "trophees": "Trophées et progression",
   "up": "Haut",
   "usb-pads": "Paramétrage boutons, molettes et manettes USB",
   "voice": "Commande vocale",
   "yes": "Oui"
  },
  "en": {
   "Batard-name": "Bastard",
   "Bermuda_Triangle-name": "Bermuda Triangle",
   "Big6-name": "Big 6",
   "Bob27-name": "Bob '27",
   "By_Fives-name": "By 5",
   "Chti_501-name": "Ch'ti 501",
   "Ho_One-name": "'01",
   "add-favorite": "Add to favourites",
   "animated-background": "Animated background",
   "animated-background-auto": "Automatic ({rate} frames/s on this Pi)",
   "animated-background-auto-short": "Auto ({rate}/s)",
   "animated-background-auto-still": "Automatic (still picture on this Pi)",
   "animated-background-auto-still-short": "Auto (still)",
   "animated-background-choose": "Animated background: video or animated GIF, effect, drawn background",
   "animated-background-choose-video": "Video or animated GIF of the background",
   "animated-background-copying": "Copying the video…",
   "animated-background-cut": "(the first {seconds} seconds of the video)",
   "animated-background-effect": "Drawn effect",
   "animated-background-effect-amount": "Amount",
   "animated-background-effect-color": "Colour of the effect",
   "animated-background-effect-speed": "Speed",
   "animated-background-fps": "{rate} frames/s",
   "animated-background-help": "The animated background replaces the background of the theme on the screens before the games (the video: not on those with a background of their own; the drawn effect: on all of them, over their background). The video is prepared once, in the background, paused during the games. Frame rate: set it to suit your cabinet; too many frames per second can make it lag.",
   "animated-background-hint": "Validate: change the line (the preview follows) · Save to keep it",
   "animated-background-none": "None",
   "animated-background-none-all": "No animated background",
   "animated-background-preparing": "Preparing the video: {percent} % (meanwhile: a still picture)",
   "animated-background-rate": "Frame rate",
   "animated-background-ready": "Ready: {frames} frames, {seconds} s looping",
   "animated-background-saved": "Animated background saved",
   "animated-background-scene": "Animated background",
   "animated-background-scene-color": "Colour of the background",
   "animated-background-scenes": "Animated backgrounds",
   "animated-background-scenes-hint": "Drawn by the cabinet, no video: each played in the preview",
   "animated-background-state-failed": "Unreadable video (see logs/raspydarts.log): a still picture instead",
   "animated-background-state-none": "No video: the background of the theme",
   "animated-background-state-preparing": "Preparing the video…",
   "animated-background-state-still": "A still picture of the video",
   "animated-background-still": "Still picture",
   "animated-background-type": "Kind of background",
   "animated-background-video": "Media",
   "animated-background-video-none": "To choose…",
   "animated-effect-amount-few": "Few",
   "animated-effect-amount-many": "Many",
   "animated-effect-amount-normal": "Normal",
   "animated-effect-bubbles": "Bubbles",
   "animated-effect-color-auto": "Original colours",
   "animated-effect-color-blue": "Blue",
   "animated-effect-color-green": "Green",
   "animated-effect-color-orange": "Orange",
   "animated-effect-color-purple": "Purple",
   "animated-effect-color-red": "Red",
   "animated-effect-color-theme": "Theme colour",
   "animated-effect-color-white": "White",
   "animated-effect-color-yellow": "Yellow",
   "animated-effect-confetti": "Confetti",
   "animated-effect-darts": "Darts",
   "animated-effect-fireflies": "Fireflies",
   "animated-effect-hint": "Left / right: change the value · Validate: the list · Save to keep it",
   "animated-effect-leaves": "Autumn leaves",
   "animated-effect-none": "None",
   "animated-effect-rain": "Rain",
   "animated-effect-snow": "Snow",
   "animated-effect-sparks": "Sparks",
   "animated-effect-speed-fast": "Fast",
   "animated-effect-speed-normal": "Normal",
   "animated-effect-speed-slow": "Slow",
   "animated-effect-twinkles": "Twinkles",
   "animated-scene-dartboard": "Lit dartboard",
   "animated-scene-fireworks": "Fireworks",
   "animated-scene-logo-bounce": "Bouncing logo",
   "animated-scene-logo-spin": "Spinning logo",
   "animated-scene-night-sky": "Starry sky",
   "animated-scene-none": "None",
   "animated-scene-shapes": "Geometric shapes",
   "animated-scene-soft-lights": "Soft lights",
   "animated-scene-starfield": "Travel among the stars",
   "animated-type-effect": "Drawn effect",
   "animated-type-help-effect": "Particles over the background of each menu (its image or that of the theme)",
   "animated-type-help-none": "The background of the theme, without animation",
   "animated-type-help-scene": "A background drawn by the cabinet (logo, stars, shapes), no video",
   "animated-type-help-scene-effect": "The background drawn by the cabinet, with the particles over it",
   "animated-type-help-video": "A video (MP4, WebM…) or an animated GIF, prepared once in the background",
   "animated-type-none": "None",
   "animated-type-scene": "Drawn animated background",
   "animated-type-scene-effect": "Animated background + effect",
   "animated-type-video": "Video or animated GIF",
   "animations": "LED Animations",
   "autodarts": "Autodarts",
   "back": "Back",
   "back-to-desktop": "Back to desktop",
   "backups": "Backup management",
   "btn_update": "Check for updates",
   "button-leds": "Button LEDs",
   "cat-classic": "Classics",
   "cat-classic-desc": "The well-known darts games: 501, Cricket, Killer…",
   "cat-favorites": "My favourites",
   "cat-favorites-desc": "Your favourite games, with their saved settings",
   "cat-fun": "Fun",
   "cat-fun-desc": "Board and party games, played on the dartboard",
   "cat-sport": "Sports",
   "cat-sport-desc": "Football, golf, bowling… played with darts",
   "choice-editor-cards": "Cards area",
   "choice-editor-columns-games": "Games per row",
   "choice-editor-columns-options": "Option columns",
   "choice-editor-game-card": "Game card",
   "choice-editor-game-title": "Game title",
   "choice-editor-games": "Games area",
   "choice-editor-note": "Greyed-out games",
   "choice-editor-option-card": "Option description",
   "choice-editor-options": "Options area",
   "choice-editor-portrait": "portrait mode settings",
   "choice-editor-reset-all": "Put everything back as before",
   "choice-editor-reset-one": "Put back as before",
   "choice-editor-show-game-card": "Game card",
   "choice-editor-show-option-card": "Option description",
   "choose-game": "Choose this game",
   "chtimiss": "ChtiMISS",
   "coins": "Coin mechanism",
   "competition": "Competition",
   "continue": "Continue",
   "customization": "Game setup",
   "dmd-backup-menu": "Backups",
   "dmd-bestwin": "May the best player win!",
   "dmd-game-choice": "Game choice",
   "dmd-game-classic": "Classic games",
   "dmd-game-favorites": "Favorite games",
   "dmd-game-fun": "Fun games",
   "dmd-game-sport": "Sports games",
   "dmd-gif": "GIF of the strokes",
   "dmd-gif-N": "No",
   "dmd-gif-O": "Yes",
   "dmd-gif-short-N": "without GIF",
   "dmd-gif-short-O": "with GIF",
   "dmd-inherit-general": "As for every game",
   "dmd-inherit-type": "As the type",
   "dmd-my-players": "My players",
   "dmd-player-bank": "Player bank",
   "dmd-player-choice": "Player choice",
   "dmd-player-favorites": "Favorite players",
   "dmd-score": "Display of the score",
   "dmd-score-by-game": "By type and by game",
   "dmd-score-general": "For every game",
   "dmd-score-try": "Try the display of the score",
   "dmd-score-trying": "Try sent to the display",
   "dmd-score-whole-classic": "All the classic games",
   "dmd-score-whole-fun": "All the fun games",
   "dmd-score-whole-sport": "All the sport games",
   "dmd-server-favorites": "Favorite servers",
   "dmd-style": "Style of the score",
   "dmd-style-camera": "Large camera",
   "dmd-style-cards": "The cards",
   "dmd-style-classic": "Classic",
   "dmd-style-drum": "The drum",
   "dmd-style-duck": "Duck hunting",
   "dmd-style-ducks": "Duck shooting",
   "dmd-style-help-camera": "Like Modern, with a large camera window: it searches, then films the segment hit in close-up. The scoreboard is on the right.",
   "dmd-style-help-cards": "Playing cards reveal the segment (one card per multiplier), then a large card; a card turns over on \"MISS\".",
   "dmd-style-help-classic": "The usual display of the three darts, no background during the game.",
   "dmd-style-help-drum": "A stick hits the drum once per multiplier and the skin lights up; on a miss, it hits the rim.",
   "dmd-style-help-duck": "A hunting dog comes out of the grass with the segment hit, and laughs at a missed dart. During the game, background: night sky, trees and grass.",
   "dmd-style-help-ducks": "The same stall, with yellow ducks that tip over when hit; on a miss, the curtain tears.",
   "dmd-style-help-modern": "A camera films the board: zoom on the segment hit, the board explodes on a missed dart. During the game, background: brick wall and board.",
   "dmd-style-help-pipes": "A fairground stall: pipes burst (one per multiplier, a burst of fire for the bull); on a miss, the curtain tears.",
   "dmd-style-help-random": "An animated style drawn at random at the start of each game, for variety. Games with their own style (Balltrap) keep it.",
   "dmd-style-help-ringboy": "The same boxing ring, with a ring boy showing the segment; spotlights and confetti for the bull, the towel is thrown and the crowd boos on a miss. A new ring boy for each player.",
   "dmd-style-help-ringgirl": "A boxing ring at night: a ring girl walks in holding a card with the segment, then it is shown in large; spotlights and confetti for the bull, the towel is thrown and the crowd boos on a miss. A new ring girl for each player.",
   "dmd-style-help-shuriken": "Shurikens stick into planks (one per multiplier, kunais for the bull); on a miss, they bounce off.",
   "dmd-style-help-skater": "A skater sprays the segment on a brick wall; on a miss, he trips on a stone.",
   "dmd-style-help-wave": "A Japanese print wave pulls back to reveal the segment; on a miss, the sun explodes. During the game: clouds and cherry petals.",
   "dmd-style-modern": "Modern",
   "dmd-style-pipes": "Pipe shooting",
   "dmd-style-random": "Random each game",
   "dmd-style-ringboy": "Ring boy",
   "dmd-style-ringgirl": "Ring girl",
   "dmd-style-shuriken": "The shuriken",
   "dmd-style-skater": "The skater",
   "dmd-style-wave": "The wave",
   "dmd-version-needed": "Modern and Duck hunting: Raspy2DMD 1.6.2.3 or later",
   "dmd-version-needed-1624": "This style: Raspy2DMD 1.6.2.4 or later",
   "dmd-version-old": "Modern and Duck hunting: Raspy2DMD 1.6.2.3 or later (installed: {}); the score stays Classic",
   "dmd-version-old-1624": "This style: Raspy2DMD 1.6.2.4 or later (installed: {}); Modern is used instead",
   "dmd-wait": "Waiting during the game",
   "dmd-wait-N": "Scene of the style",
   "dmd-wait-O": "Usual animation",
   "down": "Down",
   "edit-screens": "Edit screens",
   "editor-background": "Background",
   "editor-background-all": "Apply this background to all the screens",
   "editor-background-animated": "Animated background",
   "editor-background-image": "Picture",
   "editor-background-theme": "Theme background",
   "editor-background-this": "For this screen only",
   "editor-delete-button": "Delete the button “{name}”?",
   "editor-delete-shown": "Stop showing “{name}” on this screen?",
   "editor-image-default": "Default",
   "editor-name": "Name",
   "editor-screen-categories": "Game type",
   "editor-screen-games": "Game choice",
   "editor-screen-options": "Game options",
   "editor-screen-players": "Choice of players",
   "exhibition": "Exhibition Mode",
   "exit": "Exit",
   "favorite": "Favorite",
   "favorite-add-game": "Add to favorites",
   "favorite-add-options": "New favorite with options",
   "favorite-add-plain": "New favorite without options",
   "favorite-added": "Added to your favourites",
   "favorite-already": "Already in your favourites with these settings",
   "favorite-ask": "Select on launch",
   "favorite-choose": "Choose from player list",
   "favorite-count": "Player count for favorite",
   "favorite-define-options": "define options?",
   "favorite-edit-options": "Edit options",
   "favorite-edit-players": "Edit players",
   "favorite-empty": "empty",
   "favorite-exists": "Favorite already exists",
   "favorite-generic": "Player 1, Player 2…",
   "favorite-last": "Last selected players",
   "favorite-no-options": "Without options: selected on every launch",
   "favorite-not-saved": "Favorite could not be saved",
   "favorite-numbered": "Save as numbered favorite?",
   "favorite-numbered-remove": "Remove this favorite",
   "favorite-numbered-sub": "Favorite 1 to 9: appears in main menu only if configured in menu file (favorite:fav1…)",
   "favorite-options-legend": "Opt. : predefined options without options screen",
   "favorite-options-mark": "Opt.",
   "favorite-options-title": "Favorite options",
   "favorite-pick-sub": "From My players",
   "favorite-place-button": "Add shortcut button to main menu?",
   "favorite-player": "Player",
   "favorite-players": "Favorite players",
   "favorite-players-sub": "Which players to launch with?",
   "favorite-remove": "Remove from favorites",
   "favorite-removed": "Favorite {number} removed",
   "favorite-replace": "Replace favorite",
   "favorite-save": "Save",
   "favorite-save-sub": "Choose favorite number (existing favorite requires confirmation to overwrite)",
   "favorite-saved": "Favorite {number} saved",
   "favorite-to-button": "Add to main menu button",
   "favorite-too-few": "Players missing. Continue?",
   "favorite-too-many": "Extra players will be removed. Continue?",
   "favorite-with-options": "with options",
   "favorite-without-options": "without options",
   "favorites-games": "Favorite games",
   "favorites-players": "Favorite players",
   "favorites-servers": "Favorite servers",
   "gallery": "Gallery",
   "game": "Game",
   "game-cat": "Game category",
   "game-cat-help": "Touch a card, or aim at 20, 3, 11, 6 to move and at the bull to confirm",
   "game-list": "Game choice",
   "game-list-help": "Touch a game to read its rules, or aim at 20, 3, 11, 6 to move and at the bull to confirm",
   "game-not-playable": "Not playable with {count} players",
   "game-options": "Game options",
   "game-options-help": "Touch an option to change it, or aim at 20, 3, 11, 6 to move and at the bull to confirm",
   "game-playable": "Playable with {count} players",
   "game-players-only": "{count} players only",
   "game-players-pairs": "(in pairs)",
   "game-players-range": "For: {low} to {high} players",
   "game-players-short": "{low} to {high} players",
   "game-rule": "The rules",
   "game-rule-full": "The rules of the game",
   "game-type": "Game",
   "game-type-local": "Single game",
   "game-type-manual": "Create network game",
   "game-type-master": "Join network game",
   "game-type-menu": "Raspydarts",
   "games-count": "{count} games",
   "games-count-one": "{count} game",
   "granboard": "Bluetooth board",
   "journey-decor-game": "Game picture",
   "journey-decor-image": "Chosen image",
   "journey-decor-none": "None",
   "journey-decor-theme": "Theme background",
   "journey-editor-decor-image": "Backdrop image",
   "journey-editor-game": "The chosen game",
   "journey-editor-panel-description": "Description",
   "journey-editor-panel-earlier": "Move one place earlier",
   "journey-editor-panel-hidden": "hidden",
   "journey-editor-panel-image": "Panel image",
   "journey-editor-panel-later": "Move one place later",
   "journey-editor-panel-logo": "Logo",
   "journey-editor-panel-shown": "shown",
   "journey-editor-panel-visible": "Shown",
   "journey-editor-panels": "Game type panels",
   "journey-editor-panels-edit": "Edit the panels",
   "journey-editor-players-always": "Player selection (Cards and Logos layouts)",
   "journey-editor-row": "Row of games",
   "journey-editor-rule": "Game rules",
   "journey-editor-screen-players": "Who's playing? (game journey)",
   "journey-editor-title": "Screen title",
   "journey-editor-veil": "Veil strength",
   "journey-favorite": "Add to favourites",
   "journey-favorite-direct": "The game starts straight away: no options screen",
   "journey-from-favorite": "From the favourite",
   "journey-layout-cards": "Cards",
   "journey-layout-cards-long": "Cards (modern and plainer)",
   "journey-layout-journey": "Journey",
   "journey-layout-journey-long": "Journey (modern, with the column of steps)",
   "journey-layout-tiles": "Logos",
   "journey-layout-tiles-long": "Logos (as before: game type as logos, game choice and options as cards)",
   "journey-more-options": "{count} more options",
   "journey-more-options-one": "1 more option",
   "journey-more-rule": "+ {count} more lines of rules",
   "journey-more-rule-one": "+ 1 more line of rules",
   "journey-options": "Final settings",
   "journey-player-one": "1 player",
   "journey-players": "{count} players",
   "journey-room": "Which room?",
   "journey-setting-column": "Steps column",
   "journey-setting-decor": "Backdrop",
   "journey-setting-layout": "Layout",
   "journey-step": "Step {number}",
   "journey-type": "What kind of game?",
   "journey-values": "Values",
   "journey-who": "Who's playing?",
   "keep-settings": "Save these settings",
   "launch-game": "Start the game",
   "left": "Left",
   "leisure": "Casual",
   "miscellaneous": "Miscellaneous (Favorites, settings...)",
   "mode": "Mode",
   "more-games-below": "{count} more games below",
   "more-games-below-one": "1 more game below",
   "more-options-below": "{count} more options below",
   "more-options-below-one": "1 more option below",
   "music-player": "MP3 player",
   "music-source": "Source of the tracks",
   "my-players": "My players",
   "no": "No",
   "online-accept": "Accept",
   "online-change-account": "Change account",
   "online-change-server": "Change server",
   "online-chat": "Players & chat",
   "online-create": "Create game",
   "online-invite": "Invite",
   "online-logout": "Log out",
   "online-quick": "Quick replies",
   "online-refuse": "Decline",
   "online-settings": "Online game settings",
   "online-title": "Network match",
   "online-write": "Write",
   "option-advice": "Advice: {advice}",
   "option-heading": "Option",
   "option-no-help": "No explanation for this option yet: the full rules describe it.",
   "option-values": "Values: {values}",
   "options-count": "{count} options",
   "pale-games": "The pale games cannot be played with {count} ({game}: {players})",
   "parameters": "Settings",
   "players-add-player": "Add a player",
   "players-add-robot": "Add a robot",
   "players-chip": "{count} players",
   "players-editor-image-add-player": "Picture of « Add a player »",
   "players-editor-image-add-robot": "Picture of « Add a robot »",
   "players-editor-image-remove": "Picture of the take-out button",
   "players-editor-reset-one": "Back to its place",
   "players-editor-tiles": "Zone of the tiles",
   "players-names": "Choice of players",
   "players-names-subtitle": "Press + to add, - to remove, / for computer player, * for player color, <Tab> to shuffle",
   "players-tiles-subtitle": "Choose a tile to change the player, + to add, - to take out, * to change the colour",
   "raspy2dmd": "DMD Display (Raspy2DMD)",
   "realy-stop": "Do you really want to quit?",
   "remove-favorite": "Remove from favourites",
   "reset": "Reset",
   "restart": "Play again",
   "right": "Right",
   "robot-level-3": "Intermediate robot",
   "robot-name": "Robot",
   "rule-on-phone": "The full rules on your phone:",
   "save": "Save",
   "screens-background": "Background of the screens",
   "screens-background-replace": "These screens have a background of their own: {screens}. They will take this one. Go on?",
   "sets": "Sets",
   "setup": "Hardware setup",
   "setup-buttons": "Buttons and toys setup",
   "setup-cam": "Camera setup",
   "setup-card": "Card and reading of the darts",
   "setup-couleurs-segments": "Original segment colors setup",
   "setup-leds": "LED assignment",
   "setup-pinsleds": "LEDs setup",
   "setup-target-leds": "LED of the target",
   "shake": "Shuffle",
   "step-game": "Game",
   "step-options": "Options",
   "step-play": "Play",
   "step-players": "Players",
   "step-type": "Game type",
   "tab-camera": "Camera",
   "tab-devices": "Devices",
   "tab-leds": "LED",
   "tab-target": "Target",
   "tab-tests": "Tests",
   "test-buttons": "Buttons test",
   "test-target": "Target test",
   "test-toys": "Toys test",
   "theme-align-center": "Centre",
   "theme-align-left": "Left",
   "theme-align-right": "Right",
   "theme-back": "Back",
   "theme-blue": "Blue",
   "theme-cancel": "Cancel",
   "theme-create": "Create a theme…",
   "theme-create-bad": "Theme name: letters, digits, spaces, - and _ ({most} characters at most)",
   "theme-create-copying": "Copying the theme…",
   "theme-create-done": "Theme {name} created from {theme}",
   "theme-create-exists": "This name is already used by a theme of the cabinet",
   "theme-create-failed": "The theme could not be created or deleted (see the log)",
   "theme-create-name": "Name of the new theme (copy of {theme})",
   "theme-create-space": "Not enough room on the card ({size} MB to copy)",
   "theme-customize": "Customise the theme",
   "theme-delete": "Delete a theme",
   "theme-delete-done": "Theme {name} deleted",
   "theme-delete-explain": "Its files (menus, colours, images, sounds, videos) will be erased from the cabinet",
   "theme-delete-none": "No theme to delete (the theme in use stays)",
   "theme-delete-question": "Delete the theme {name}?",
   "theme-export": "Export the theme",
   "theme-export-home": "On the cabinet (Home folder > Exports)",
   "theme-export-media": "Include the videos and sounds of the theme ({size} MB)?",
   "theme-export-media-explain": "No: a much lighter file (colours, menus, images and font)",
   "theme-export-none": "This theme has no folder to export",
   "theme-export-readonly": "This folder cannot be written",
   "theme-export-running": "An export is already running",
   "theme-export-started": "Exporting the theme in the background, to:",
   "theme-export-to-folder": "To a folder or a USB key",
   "theme-export-to-raspyhub": "To RaspyHub",
   "theme-export-where": "Export the theme: where?",
   "theme-export-where-hint": "Open the folder wanted (a USB key…), then « Choose this folder »",
   "theme-fine": "Fine setting",
   "theme-green": "Green",
   "theme-group-games": "Games",
   "theme-group-general": "General",
   "theme-group-menus": "Menus",
   "theme-help": "Click or arrows: a tag · Click or Enter: change its colour · Escape: the panels (*: colour chosen)",
   "theme-import": "Import a theme",
   "theme-import-copying": "Copying the theme…",
   "theme-import-exists": "Theme {theme} already exists. Replace it?",
   "theme-import-exists-explain": "Yes: the old one is kept aside · No: the new one gets another name",
   "theme-import-failed": "Import failed (see the log)",
   "theme-import-folder": "Import a folder",
   "theme-import-hint": "A .zip file, or a folder opened then « Choose this folder »",
   "theme-import-not-theme": "Not a theme: no Colorset.cfg file",
   "theme-import-raspyhub": "Download from RaspyHub",
   "theme-import-reading": "Reading the theme…",
   "theme-import-use": "Theme {theme} imported. Use it now?",
   "theme-import-zip": "Import a zipped folder (.zip)",
   "theme-keyboard-mouse": "Knob or arrows: choose - Validate: open or change - Long press or Esc: back",
   "theme-new-installed": "New {theme} theme installed",
   "theme-new-where": "To use it: Settings > Edit screens > Theme",
   "theme-none": "None",
   "theme-offer-done": "{theme} theme updated",
   "theme-offer-explain": "Yes: the old theme is kept aside, your changes (menus, colours) are not carried over. No: you will find it later in Import a theme.",
   "theme-offer-question": "A new version of the {theme} theme is available ({size} MB). Download it?",
   "theme-offer-title": "New theme",
   "theme-origin": "Colour of the theme",
   "theme-origin-value": "Value of the theme",
   "theme-plate-bob27": "Bob's 27",
   "theme-plate-borders": "Borders and rounding",
   "theme-plate-description": "Description of a game",
   "theme-plate-fighters": "Fighters / Punch-Out",
   "theme-plate-game": "Game screen",
   "theme-plate-games": "Colours used by some games",
   "theme-plate-journey": "Choosing a game (journey)",
   "theme-plate-menus": "Main screen",
   "theme-plate-messages": "Messages",
   "theme-plate-players": "Colours of the players",
   "theme-plate-settings": "Lists of settings and state messages",
   "theme-plate-shortcuts": "Shortcuts and alignment of the texts",
   "theme-plate-tiles": "Player tiles",
   "theme-position-bottom": "Bottom margin",
   "theme-position-left": "Left margin",
   "theme-position-right": "Right margin",
   "theme-position-set": "Set the position…",
   "theme-position-title": "Position of the text in its place",
   "theme-position-top": "Top margin",
   "theme-red": "Red",
   "theme-round-max": "Maximum (pill)",
   "theme-save-question": "Save the theme?",
   "theme-shortcut-keys": "Keys F1, F2…",
   "theme-shortcut-none": "No shortcut",
   "theme-tile-auto": "Auto",
   "theme-tile-name-bottom": "Under the avatar",
   "theme-tile-name-hidden": "Hidden",
   "theme-tile-name-top": "Above the avatar",
   "theme-tile-remove-bottom-left": "Bottom left",
   "theme-tile-remove-bottom-right": "Bottom right",
   "theme-tile-remove-free": "Free position",
   "theme-tile-remove-top-left": "Top left",
   "theme-tile-remove-top-right": "Top right",
   "theme-tile-round": "Perfect circle",
   "theme-tile-round-place": "Place of the circle",
   "theme-transparent": "Transparent",
   "theme-valign-bottom": "Bottom",
   "theme-valign-top": "Top",
   "theme-value": "Value…",
   "trophees": "Trophies and progress",
   "up": "Up",
   "usb-pads": "USB buttons, knobs and gamepads setup",
   "voice": "Voice control",
   "yes": "Yes"
  },
  "de": {
   "Batard-name": "Bastard",
   "Bermuda_Triangle-name": "Bermudadreieck",
   "Big6-name": "Big 6",
   "Bob27-name": "Bob '27",
   "By_Fives-name": "By 5",
   "Chti_501-name": "Ch'ti 501",
   "Ho_One-name": "'01",
   "add-favorite": "Zu Favoriten hinzufügen",
   "animated-background": "Animierter Hintergrund",
   "animated-background-auto": "Automatisch ({rate} Bilder/s auf diesem Pi)",
   "animated-background-auto-short": "Auto ({rate}/s)",
   "animated-background-auto-still": "Automatisch (Standbild auf diesem Pi)",
   "animated-background-auto-still-short": "Auto (Standbild)",
   "animated-background-choose": "Animierter Hintergrund: Video oder animiertes GIF, Effekt, gezeichneter Hintergrund",
   "animated-background-choose-video": "Video oder animiertes GIF des Hintergrunds",
   "animated-background-copying": "Video wird kopiert…",
   "animated-background-cut": "(die ersten {seconds} Sekunden des Videos)",
   "animated-background-effect": "Gezeichneter Effekt",
   "animated-background-effect-amount": "Menge",
   "animated-background-effect-color": "Farbe des Effekts",
   "animated-background-effect-speed": "Geschwindigkeit",
   "animated-background-fps": "{rate} Bilder/s",
   "animated-background-help": "Der animierte Hintergrund ersetzt den Hintergrund des Themas auf den Bildschirmen vor den Spielen (das Video: nicht auf denen mit eigenem Hintergrund; der gezeichnete Effekt: auf allen, über ihrem Hintergrund). Das Video wird einmal im Hintergrund vorbereitet, während der Spiele pausiert. Bildrate: passend zu Ihrem Automaten einstellen; zu viele Bilder pro Sekunde können ihn ruckeln lassen.",
   "animated-background-hint": "Bestätigen: die Zeile ändern (die Vorschau folgt) · Speichern zum Behalten",
   "animated-background-none": "Keiner",
   "animated-background-none-all": "Kein animierter Hintergrund",
   "animated-background-preparing": "Video wird vorbereitet: {percent} % (bis dahin: ein Standbild)",
   "animated-background-rate": "Bildrate",
   "animated-background-ready": "Bereit: {frames} Bilder, {seconds} s in Schleife",
   "animated-background-saved": "Animierter Hintergrund gespeichert",
   "animated-background-scene": "Animierter Hintergrund",
   "animated-background-scene-color": "Farbe des Hintergrunds",
   "animated-background-scenes": "Animierte Hintergründe",
   "animated-background-scenes-hint": "Vom Automaten gezeichnet, ohne Video: jeder in der Vorschau abgespielt",
   "animated-background-state-failed": "Video nicht lesbar (siehe logs/raspydarts.log): stattdessen ein Standbild",
   "animated-background-state-none": "Kein Video: der Hintergrund des Themas",
   "animated-background-state-preparing": "Video wird vorbereitet…",
   "animated-background-state-still": "Ein Standbild aus dem Video",
   "animated-background-still": "Standbild",
   "animated-background-type": "Art des Hintergrunds",
   "animated-background-video": "Medium",
   "animated-background-video-none": "Zu wählen…",
   "animated-effect-amount-few": "Wenig",
   "animated-effect-amount-many": "Viel",
   "animated-effect-amount-normal": "Normal",
   "animated-effect-bubbles": "Blasen",
   "animated-effect-color-auto": "Ursprüngliche Farben",
   "animated-effect-color-blue": "Blau",
   "animated-effect-color-green": "Grün",
   "animated-effect-color-orange": "Orange",
   "animated-effect-color-purple": "Violett",
   "animated-effect-color-red": "Rot",
   "animated-effect-color-theme": "Farbe des Themas",
   "animated-effect-color-white": "Weiß",
   "animated-effect-color-yellow": "Gelb",
   "animated-effect-confetti": "Konfetti",
   "animated-effect-darts": "Darts",
   "animated-effect-fireflies": "Glühwürmchen",
   "animated-effect-hint": "Links / rechts: Wert ändern · Bestätigen: die Liste · Speichern zum Behalten",
   "animated-effect-leaves": "Herbstblätter",
   "animated-effect-none": "Keiner",
   "animated-effect-rain": "Regen",
   "animated-effect-snow": "Schnee",
   "animated-effect-sparks": "Funken",
   "animated-effect-speed-fast": "Schnell",
   "animated-effect-speed-normal": "Normal",
   "animated-effect-speed-slow": "Langsam",
   "animated-effect-twinkles": "Funkeln",
   "animated-scene-dartboard": "Leuchtende Dartscheibe",
   "animated-scene-fireworks": "Feuerwerk",
   "animated-scene-logo-bounce": "Springendes Logo",
   "animated-scene-logo-spin": "Drehendes Logo",
   "animated-scene-night-sky": "Sternenhimmel",
   "animated-scene-none": "Keiner",
   "animated-scene-shapes": "Geometrische Formen",
   "animated-scene-soft-lights": "Sanfte Lichter",
   "animated-scene-starfield": "Reise durch die Sterne",
   "animated-type-effect": "Gezeichneter Effekt",
   "animated-type-help-effect": "Partikel über dem Hintergrund jedes Menüs (sein Bild oder das des Themas)",
   "animated-type-help-none": "Der Hintergrund des Themas, ohne Animation",
   "animated-type-help-scene": "Ein vom Automaten gezeichneter Hintergrund (Logo, Sterne, Formen), ohne Video",
   "animated-type-help-scene-effect": "Der vom Automaten gezeichnete Hintergrund, mit den Partikeln darüber",
   "animated-type-help-video": "Ein Video (MP4, WebM…) oder ein animiertes GIF, einmal im Hintergrund vorbereitet",
   "animated-type-none": "Keiner",
   "animated-type-scene": "Gezeichneter animierter Hintergrund",
   "animated-type-scene-effect": "Animierter Hintergrund + Effekt",
   "animated-type-video": "Video oder animiertes GIF",
   "animations": "LED-Animationen",
   "autodarts": "Autodarts",
   "back": "Zurück",
   "back-to-desktop": "Zurück zum Desktop",
   "backups": "Sicherungsverwaltung",
   "btn_update": "Nach Updates suchen",
   "button-leds": "Tasten-LEDs",
   "cat-classic": "Klassiker",
   "cat-classic-desc": "Die bekannten Dartspiele: 501, Cricket, Killer…",
   "cat-favorites": "Meine Favoriten",
   "cat-favorites-desc": "Ihre Lieblingsspiele, mit ihren gespeicherten Einstellungen",
   "cat-fun": "Fun",
   "cat-fun-desc": "Gesellschafts- und Partyspiele, auf der Dartscheibe gespielt",
   "cat-sport": "Sport",
   "cat-sport-desc": "Fußball, Golf, Bowling… mit Pfeilen gespielt",
   "choice-editor-cards": "Kartenbereich",
   "choice-editor-columns-games": "Spiele pro Zeile",
   "choice-editor-columns-options": "Optionsspalten",
   "choice-editor-game-card": "Spielbeschreibung",
   "choice-editor-game-title": "Spieltitel",
   "choice-editor-games": "Spielebereich",
   "choice-editor-note": "Blasse Spiele",
   "choice-editor-option-card": "Optionsbeschreibung",
   "choice-editor-options": "Optionsbereich",
   "choice-editor-portrait": "Einstellungen für Hochformat",
   "choice-editor-reset-all": "Alles zurücksetzen",
   "choice-editor-reset-one": "Zurücksetzen",
   "choice-editor-show-game-card": "Spielbeschreibung",
   "choice-editor-show-option-card": "Optionsbeschreibung",
   "choose-game": "Dieses Spiel wählen",
   "chtimiss": "ChtiMISS",
   "coins": "Münzprüfer",
   "competition": "Wettkampf",
   "continue": "Weiter",
   "customization": "Spieleinstellungen",
   "dmd-backup-menu": "Sicherungen",
   "dmd-bestwin": "Möge der Bessere gewinnen!",
   "dmd-game-choice": "Spieleauswahl",
   "dmd-game-classic": "Klassische Spiele",
   "dmd-game-favorites": "Favorisierte Spiele",
   "dmd-game-fun": "Fun-Spiele",
   "dmd-game-sport": "Sportspiele",
   "dmd-gif": "GIF der Würfe",
   "dmd-gif-N": "Nein",
   "dmd-gif-O": "Ja",
   "dmd-gif-short-N": "ohne GIF",
   "dmd-gif-short-O": "mit GIF",
   "dmd-inherit-general": "Wie für alle Spiele",
   "dmd-inherit-type": "Wie der Typ",
   "dmd-my-players": "Meine Spieler",
   "dmd-player-bank": "Spielerbank",
   "dmd-player-choice": "Spielerauswahl",
   "dmd-player-favorites": "Favorisierte Spieler",
   "dmd-score": "Anzeige der Punkte",
   "dmd-score-by-game": "Nach Typ und Spiel",
   "dmd-score-general": "Für alle Spiele",
   "dmd-score-try": "Anzeige der Punkte testen",
   "dmd-score-trying": "Test an die Anzeige gesendet",
   "dmd-score-whole-classic": "Alle klassischen Spiele",
   "dmd-score-whole-fun": "Alle Fun-Spiele",
   "dmd-score-whole-sport": "Alle Sportspiele",
   "dmd-server-favorites": "Favorisierte Server",
   "dmd-style": "Stil der Punkte",
   "dmd-style-camera": "Große Kamera",
   "dmd-style-cards": "Die Karten",
   "dmd-style-classic": "Klassisch",
   "dmd-style-drum": "Die Trommel",
   "dmd-style-duck": "Entenjagd",
   "dmd-style-ducks": "Entenschießen",
   "dmd-style-help-camera": "Wie Modern, mit großem Kamerafenster: Sie sucht und filmt das getroffene Segment in Nahaufnahme. Die Tabelle steht rechts.",
   "dmd-style-help-cards": "Spielkarten zeigen das Segment (eine Karte pro Multiplikator), dann eine große Karte; eine Karte dreht sich auf „MISS“.",
   "dmd-style-help-classic": "Die übliche Anzeige der drei Darts, ohne Hintergrund während des Spiels.",
   "dmd-style-help-drum": "Ein Schlegel schlägt die Trommel einmal pro Multiplikator, das Fell leuchtet auf; bei einem Fehlwurf trifft er den Rand.",
   "dmd-style-help-duck": "Ein Jagdhund kommt mit dem getroffenen Segment aus dem Gras und lacht über einen Fehlwurf. Während des Spiels Hintergrund: Nachthimmel, Bäume und Gras.",
   "dmd-style-help-ducks": "Derselbe Stand mit gelben Enten, die umkippen, wenn sie getroffen werden; bei einem Fehlwurf reißt der Vorhang.",
   "dmd-style-help-modern": "Eine Kamera filmt die Scheibe: Zoom auf das getroffene Segment, die Scheibe explodiert bei einem Fehlwurf. Während des Spiels Hintergrund: Ziegelmauer und Scheibe.",
   "dmd-style-help-pipes": "Ein Jahrmarktstand: Pfeifen zerplatzen (eine pro Multiplikator, eine Salve für das Bull); bei einem Fehlwurf reißt der Vorhang.",
   "dmd-style-help-random": "Zu Beginn jedes Spiels wird ein animierter Stil zufällig gewählt, für Abwechslung. Spiele mit eigenem Stil (Balltrap) behalten ihn.",
   "dmd-style-help-ringboy": "Derselbe Boxring mit einem Ringboy, der das Segment zeigt; Scheinwerfer und Konfetti für das Bull, bei einem Fehlwurf fliegt das Handtuch und das Publikum buht. Für jeden Spieler ein neuer Ringboy.",
   "dmd-style-help-ringgirl": "Ein Boxring bei Nacht: Ein Ringgirl kommt mit einem Schild, auf dem das Segment steht, dann erscheint es groß; Scheinwerfer und Konfetti für das Bull, bei einem Fehlwurf fliegt das Handtuch und das Publikum buht. Für jeden Spieler ein neues Ringgirl.",
   "dmd-style-help-shuriken": "Shuriken bleiben in Brettern stecken (einer pro Multiplikator, Kunais für das Bull); bei einem Fehlwurf prallen sie ab.",
   "dmd-style-help-skater": "Ein Skater sprüht das Segment auf eine Ziegelmauer; bei einem Fehlwurf stolpert er über einen Stein.",
   "dmd-style-help-wave": "Eine Welle im Stil japanischer Holzschnitte zieht sich zurück und zeigt das Segment; bei einem Fehlwurf explodiert die Sonne. Während des Spiels: Wolken und Kirschblüten.",
   "dmd-style-modern": "Modern",
   "dmd-style-pipes": "Pfeifenschießen",
   "dmd-style-random": "Zufällig je Spiel",
   "dmd-style-ringboy": "Ringboy",
   "dmd-style-ringgirl": "Ringgirl",
   "dmd-style-shuriken": "Der Shuriken",
   "dmd-style-skater": "Der Skater",
   "dmd-style-wave": "Die Welle",
   "dmd-version-needed": "Modern und Entenjagd: Raspy2DMD 1.6.2.3 oder neuer",
   "dmd-version-needed-1624": "Dieser Stil: Raspy2DMD 1.6.2.4 oder neuer",
   "dmd-version-old": "Modern und Entenjagd: Raspy2DMD 1.6.2.3 oder neuer (installiert: {}); die Punkte bleiben klassisch",
   "dmd-version-old-1624": "Dieser Stil: Raspy2DMD 1.6.2.4 oder neuer (installiert: {}); stattdessen Modern",
   "dmd-wait": "Warten während des Spiels",
   "dmd-wait-N": "Szene des Stils",
   "dmd-wait-O": "Übliche Animation",
   "down": "Unten",
   "edit-screens": "Bildschirme bearbeiten",
   "editor-background": "Hintergrund",
   "editor-background-all": "Diesen Hintergrund auf alle Bildschirme anwenden",
   "editor-background-animated": "Animierter Hintergrund",
   "editor-background-image": "Bild",
   "editor-background-theme": "Themen-Hintergrund",
   "editor-background-this": "Nur für diesen Bildschirm",
   "editor-delete-button": "Die Taste „{name}“ löschen?",
   "editor-delete-shown": "„{name}“ auf diesem Bildschirm nicht mehr anzeigen?",
   "editor-image-default": "Standard",
   "editor-name": "Name",
   "editor-screen-categories": "Spieltyp",
   "editor-screen-games": "Spielauswahl",
   "editor-screen-options": "Spieloptionen",
   "editor-screen-players": "Spielerauswahl",
   "exhibition": "Ausstellungsmodus",
   "exit": "Beenden",
   "favorite": "Favorit",
   "favorite-add-game": "Zu Favoriten hinzufügen",
   "favorite-add-options": "Neuer Favorit mit Optionen",
   "favorite-add-plain": "Neuer Favorit ohne Optionen",
   "favorite-added": "Zu Ihren Favoriten hinzugefügt",
   "favorite-already": "Mit diesen Einstellungen bereits in Ihren Favoriten",
   "favorite-ask": "Beim Start auswählen",
   "favorite-choose": "Aus Spielerliste wählen",
   "favorite-count": "Spieleranzahl für Favorit",
   "favorite-define-options": "Optionen festlegen?",
   "favorite-edit-options": "Optionen bearbeiten",
   "favorite-edit-players": "Spieler bearbeiten",
   "favorite-empty": "leer",
   "favorite-exists": "Favorit existiert bereits",
   "favorite-generic": "Spieler 1, Spieler 2...",
   "favorite-last": "Zuletzt gewählte Spieler",
   "favorite-no-options": "Keine Optionen: Werden bei jedem Start gewählt",
   "favorite-not-saved": "Favorit konnte nicht gespeichert werden",
   "favorite-numbered": "Als nummerierten Favoriten speichern?",
   "favorite-numbered-remove": "Diesen Favoriten löschen",
   "favorite-numbered-sub": "Favorit 1 bis 9: erscheint nur im Hauptmenü, wenn in Menüdatei konfiguriert (favorite:fav1…)",
   "favorite-options-legend": "Opt.: vordefinierte Optionen ohne Optionsbildschirm",
   "favorite-options-mark": "Opt.",
   "favorite-options-title": "Favoriten-Optionen",
   "favorite-pick-sub": "Aus Meine Spieler",
   "favorite-place-button": "Verknüpfungstaste im Hauptmenü hinzufügen?",
   "favorite-player": "Spieler",
   "favorite-players": "Favorisierte Spieler",
   "favorite-players-sub": "Mit welchen Spielern starten?",
   "favorite-remove": "Aus Favoriten entfernen",
   "favorite-removed": "Favorit {number} gelöscht",
   "favorite-replace": "Favorit ersetzen",
   "favorite-save": "Speichern",
   "favorite-save-sub": "Favoritennummer wählen (bestehender erfordert Bestätigung zum Überschreiben)",
   "favorite-saved": "Favorit {number} gespeichert",
   "favorite-to-button": "Zum Hauptmenü-Button hinzufügen",
   "favorite-too-few": "Es fehlen Spieler. Fortfahren?",
   "favorite-too-many": "Überschüssige Spieler werden entfernt. Fortfahren?",
   "favorite-with-options": "mit Optionen",
   "favorite-without-options": "ohne Optionen",
   "favorites-games": "Favorisierte Spiele",
   "favorites-players": "Favorisierte Spieler",
   "favorites-servers": "Favorisierte Server",
   "gallery": "Galerie",
   "game": "Spiel",
   "game-cat": "Spielkategorie",
   "game-cat-help": "Tippen Sie auf eine Karte oder zielen Sie auf 20, 3, 11, 6 zum Bewegen und auf das Bull zum Bestätigen",
   "game-list": "Spieleauswahl",
   "game-list-help": "Tippen Sie auf ein Spiel, um seine Regeln zu lesen, oder zielen Sie auf 20, 3, 11, 6 zum Bewegen und auf das Bull zum Bestätigen",
   "game-not-playable": "Nicht spielbar mit {count} Spielern",
   "game-options": "Spieloptionen",
   "game-options-help": "Tippen Sie auf eine Option, um sie zu ändern, oder zielen Sie auf 20, 3, 11, 6 zum Bewegen und auf das Bull zum Bestätigen",
   "game-playable": "Spielbar mit {count} Spielern",
   "game-players-only": "nur {count} Spieler",
   "game-players-pairs": "(paarweise)",
   "game-players-range": "Für: {low} bis {high} Spieler",
   "game-players-short": "{low} bis {high} Spieler",
   "game-rule": "Die Regeln",
   "game-rule-full": "Die Spielregeln",
   "game-type": "Spiel",
   "game-type-local": "Einzelspiel",
   "game-type-manual": "Netzwerkspiel erstellen",
   "game-type-master": "Netzwerkspiel beitreten",
   "game-type-menu": "Raspydarts",
   "games-count": "{count} Spiele",
   "games-count-one": "{count} Spiel",
   "granboard": "Bluetooth-Scheibe",
   "journey-decor-game": "Bild des Spiels",
   "journey-decor-image": "Gewähltes Bild",
   "journey-decor-none": "Keiner",
   "journey-decor-theme": "Hintergrund des Themas",
   "journey-editor-decor-image": "Dekorbild",
   "journey-editor-game": "Das gewählte Spiel",
   "journey-editor-panel-description": "Beschreibung",
   "journey-editor-panel-earlier": "Eine Stelle nach vorn",
   "journey-editor-panel-hidden": "ausgeblendet",
   "journey-editor-panel-image": "Bild des Feldes",
   "journey-editor-panel-later": "Eine Stelle nach hinten",
   "journey-editor-panel-logo": "Logo",
   "journey-editor-panel-shown": "angezeigt",
   "journey-editor-panel-visible": "Angezeigt",
   "journey-editor-panels": "Felder der Spieltypen",
   "journey-editor-panels-edit": "Felder bearbeiten",
   "journey-editor-players-always": "Spielerauswahl (Darstellungen Karten und Logos)",
   "journey-editor-row": "Spielereihe",
   "journey-editor-rule": "Spielregel",
   "journey-editor-screen-players": "Wer spielt? (Ablauf)",
   "journey-editor-title": "Bildschirmtitel",
   "journey-editor-veil": "Stärke des Schleiers",
   "journey-favorite": "Zu Favoriten",
   "journey-favorite-direct": "Das Spiel startet sofort: kein Optionsbildschirm",
   "journey-from-favorite": "Vom Favoriten",
   "journey-layout-cards": "Karten",
   "journey-layout-cards-long": "Karten (modern und schlichter)",
   "journey-layout-journey": "Ablauf",
   "journey-layout-journey-long": "Ablauf (modern, mit der Spalte der Schritte)",
   "journey-layout-tiles": "Logos",
   "journey-layout-tiles-long": "Logos (wie früher: Spieltyp als Logos, Spielauswahl und Optionen als Karten)",
   "journey-more-options": "{count} weitere Optionen",
   "journey-more-options-one": "1 weitere Option",
   "journey-more-rule": "+ {count} weitere Regelzeilen",
   "journey-more-rule-one": "+ 1 weitere Regelzeile",
   "journey-options": "Letzte Einstellungen",
   "journey-player-one": "1 Spieler",
   "journey-players": "{count} Spieler",
   "journey-room": "Welcher Raum?",
   "journey-setting-column": "Spalte der Schritte",
   "journey-setting-decor": "Dekor",
   "journey-setting-layout": "Darstellung",
   "journey-step": "Schritt {number}",
   "journey-type": "Welcher Spieltyp?",
   "journey-values": "Werte",
   "journey-who": "Wer spielt?",
   "keep-settings": "Diese Einstellungen speichern",
   "launch-game": "Spiel starten",
   "left": "Verbleibend",
   "leisure": "Freizeit",
   "miscellaneous": "Verschiedenes (Favoriten, Einstellungen...)",
   "mode": "Modus",
   "more-games-below": "noch {count} Spiele weiter unten",
   "more-games-below-one": "noch 1 Spiel weiter unten",
   "more-options-below": "noch {count} Optionen weiter unten",
   "more-options-below-one": "noch 1 Option weiter unten",
   "music-player": "MP3-Player",
   "music-source": "Quelle der Titel",
   "my-players": "Meine Spieler",
   "no": "Nein",
   "online-accept": "Annehmen",
   "online-change-account": "Konto wechseln",
   "online-change-server": "Server wechseln",
   "online-chat": "Spieler und Chat",
   "online-create": "Spiel erstellen",
   "online-invite": "Einladen",
   "online-logout": "Abmelden",
   "online-quick": "Schnellantworten",
   "online-refuse": "Ablehnen",
   "online-settings": "Online-Spiel-Einstellungen",
   "online-title": "Netzwerkspiel",
   "online-write": "Schreiben",
   "option-advice": "Empfohlen: {advice}",
   "option-heading": "Option",
   "option-no-help": "Noch keine Erklärung für diese Option: die vollständigen Regeln beschreiben sie.",
   "option-values": "Werte: {values}",
   "options-count": "{count} Optionen",
   "pale-games": "Die blassen Spiele sind nicht mit {count} spielbar ({game}: {players})",
   "parameters": "Parameter",
   "players-add-player": "Spieler hinzufügen",
   "players-add-robot": "Roboter hinzufügen",
   "players-chip": "{count} Spieler",
   "players-editor-image-add-player": "Bild von « Spieler hinzufügen »",
   "players-editor-image-add-robot": "Bild von « Roboter hinzufügen »",
   "players-editor-image-remove": "Bild der Entfernen-Taste",
   "players-editor-reset-one": "Zurück an seinen Platz",
   "players-editor-tiles": "Kachelbereich",
   "players-names": "Spielerauswahl",
   "players-names-subtitle": "Drücken Sie + zum Hinzufügen, - zum Entfernen, / für KI-Spieler, * für Spielerfarbe, <Tab> zum Mischen",
   "players-tiles-subtitle": "Wähle eine Kachel, um den Spieler zu ändern, + zum Hinzufügen, - zum Entfernen, * für die Farbe",
   "raspy2dmd": "DMD-Bildschirm (Raspy2DMD)",
   "realy-stop": "Möchten Sie wirklich beenden?",
   "remove-favorite": "Aus Favoriten entfernen",
   "reset": "Zurücksetzen",
   "restart": "Nochmal spielen",
   "right": "Rechts",
   "robot-level-3": "Roboter Fortgeschritten",
   "robot-name": "Roboter",
   "rule-on-phone": "Die vollständigen Regeln auf dem Handy:",
   "save": "Speichern",
   "screens-background": "Hintergrund der Bildschirme",
   "screens-background-replace": "Diese Bildschirme haben einen eigenen Hintergrund: {screens}. Sie übernehmen diesen. Weiter?",
   "sets": "Sätze",
   "setup": "Hardware-Einstellungen",
   "setup-buttons": "Tasten- und Toy-Konfiguration",
   "setup-cam": "Kamerakonfiguration",
   "setup-card": "Karte und Erkennung der Pfeile",
   "setup-couleurs-segments": "Konfiguration der Original-Segmentfarben",
   "setup-leds": "LED-Zuweisung",
   "setup-pinsleds": "LED-Konfiguration",
   "setup-target-leds": "LED der Scheibe",
   "shake": "Mischen",
   "step-game": "Spiel",
   "step-options": "Optionen",
   "step-play": "Partie",
   "step-players": "Spieler",
   "step-type": "Spieltyp",
   "tab-camera": "Kamera",
   "tab-devices": "Geräte",
   "tab-leds": "LED",
   "tab-target": "Scheibe",
   "tab-tests": "Tests",
   "test-buttons": "Tastentest",
   "test-target": "Board-Test",
   "test-toys": "Toy-Test",
   "theme-align-center": "Mitte",
   "theme-align-left": "Links",
   "theme-align-right": "Rechts",
   "theme-back": "Zurück",
   "theme-blue": "Blau",
   "theme-cancel": "Abbrechen",
   "theme-create": "Thema erstellen…",
   "theme-create-bad": "Themenname: Buchstaben, Ziffern, Leerzeichen, - und _ (höchstens {most} Zeichen)",
   "theme-create-copying": "Thema wird kopiert…",
   "theme-create-done": "Thema {name} aus {theme} erstellt",
   "theme-create-exists": "Dieser Name wird schon von einem Thema des Automaten verwendet",
   "theme-create-failed": "Das Thema konnte nicht erstellt oder gelöscht werden (siehe Protokoll)",
   "theme-create-name": "Name des neuen Themas (Kopie von {theme})",
   "theme-create-space": "Nicht genug Platz auf der Karte ({size} MB zu kopieren)",
   "theme-customize": "Thema anpassen",
   "theme-delete": "Thema löschen",
   "theme-delete-done": "Thema {name} gelöscht",
   "theme-delete-explain": "Seine Dateien (Menüs, Farben, Bilder, Töne, Videos) werden vom Automaten gelöscht",
   "theme-delete-none": "Kein Thema zum Löschen (das verwendete Thema bleibt)",
   "theme-delete-question": "Das Thema {name} löschen?",
   "theme-export": "Thema exportieren",
   "theme-export-home": "Auf dem Automaten (Persönlicher Ordner > Exports)",
   "theme-export-media": "Videos und Töne des Themas einschließen ({size} MB)?",
   "theme-export-media-explain": "Nein: eine viel kleinere Datei (Farben, Menüs, Bilder und Schrift)",
   "theme-export-none": "Dieses Thema hat keinen Ordner zum Exportieren",
   "theme-export-readonly": "In diesen Ordner kann nicht geschrieben werden",
   "theme-export-running": "Ein Export läuft bereits",
   "theme-export-started": "Thema wird im Hintergrund exportiert, nach:",
   "theme-export-to-folder": "In einen Ordner oder auf einen USB-Stick",
   "theme-export-to-raspyhub": "Zu RaspyHub",
   "theme-export-where": "Thema exportieren: wohin?",
   "theme-export-where-hint": "Öffnen Sie den gewünschten Ordner (USB-Stick…), dann « Diesen Ordner wählen »",
   "theme-fine": "Feineinstellung",
   "theme-green": "Grün",
   "theme-group-games": "Spiele",
   "theme-group-general": "Allgemein",
   "theme-group-menus": "Menüs",
   "theme-help": "Klick oder Pfeile: ein Tag · Klick oder Eingabe: Farbe ändern · Esc: die Tafeln (*: gewählte Farbe)",
   "theme-import": "Thema importieren",
   "theme-import-copying": "Thema wird kopiert…",
   "theme-import-exists": "Das Thema {theme} existiert bereits. Ersetzen?",
   "theme-import-exists-explain": "Ja: das alte wird aufbewahrt · Nein: das neue bekommt einen anderen Namen",
   "theme-import-failed": "Import fehlgeschlagen (siehe Protokoll)",
   "theme-import-folder": "Ordner importieren",
   "theme-import-hint": "Eine .zip-Datei, oder einen Ordner öffnen und dann « Diesen Ordner wählen »",
   "theme-import-not-theme": "Kein Thema: keine Datei Colorset.cfg",
   "theme-import-raspyhub": "Von RaspyHub herunterladen",
   "theme-import-reading": "Thema wird gelesen…",
   "theme-import-use": "Thema {theme} importiert. Jetzt verwenden?",
   "theme-import-zip": "Gezippten Ordner importieren (.zip)",
   "theme-keyboard-mouse": "Drehknopf oder Pfeile: wählen - Bestätigen: öffnen oder ändern - Lang drücken oder Esc: zurück",
   "theme-new-installed": "Neues Thema {theme} installiert",
   "theme-new-where": "Zum Verwenden: Parameter > Bildschirme bearbeiten > Thema",
   "theme-none": "Keine",
   "theme-offer-done": "Thema {theme} aktualisiert",
   "theme-offer-explain": "Ja: Das alte Thema wird aufbewahrt, Ihre Änderungen (Menüs, Farben) werden nicht übernommen. Nein: Sie finden sie später unter „Thema importieren“.",
   "theme-offer-question": "Eine neue Version des Themas {theme} ist verfügbar ({size} MB). Herunterladen?",
   "theme-offer-title": "Neues Thema",
   "theme-origin": "Farbe des Themas",
   "theme-origin-value": "Wert des Themas",
   "theme-plate-bob27": "Bob's 27",
   "theme-plate-borders": "Rahmen und Rundungen",
   "theme-plate-description": "Spielbeschreibung",
   "theme-plate-fighters": "Fighters / Punch-Out",
   "theme-plate-game": "Spielbildschirm",
   "theme-plate-games": "Von manchen Spielen verwendete Farben",
   "theme-plate-journey": "Spielauswahl (Ablauf)",
   "theme-plate-menus": "Hauptbildschirm",
   "theme-plate-messages": "Meldungen",
   "theme-plate-players": "Spielerfarben",
   "theme-plate-settings": "Einstellungslisten und Statusmeldungen",
   "theme-plate-shortcuts": "Tastenkürzel und Textausrichtung",
   "theme-plate-tiles": "Spielerkacheln",
   "theme-position-bottom": "Rand unten",
   "theme-position-left": "Rand links",
   "theme-position-right": "Rand rechts",
   "theme-position-set": "Position festlegen…",
   "theme-position-title": "Position des Textes in seinem Feld",
   "theme-position-top": "Rand oben",
   "theme-red": "Rot",
   "theme-round-max": "Maximum (Pille)",
   "theme-save-question": "Thema speichern?",
   "theme-shortcut-keys": "Tasten F1, F2…",
   "theme-shortcut-none": "Kein Kürzel",
   "theme-tile-auto": "Auto",
   "theme-tile-name-bottom": "Unter dem Avatar",
   "theme-tile-name-hidden": "Ausgeblendet",
   "theme-tile-name-top": "Über dem Avatar",
   "theme-tile-remove-bottom-left": "Unten links",
   "theme-tile-remove-bottom-right": "Unten rechts",
   "theme-tile-remove-free": "Freie Position",
   "theme-tile-remove-top-left": "Oben links",
   "theme-tile-remove-top-right": "Oben rechts",
   "theme-tile-round": "Perfekter Kreis",
   "theme-tile-round-place": "Position des Kreises",
   "theme-transparent": "Transparent",
   "theme-valign-bottom": "Unten",
   "theme-valign-top": "Oben",
   "theme-value": "Wert…",
   "trophees": "Trophäen und Fortschritt",
   "up": "Oben",
   "usb-pads": "USB-Tasten-, Drehregler- und Gamepad-Konfiguration",
   "voice": "Sprachsteuerung",
   "yes": "Ja"
  },
  "es": {
   "Batard-name": "Bastardo",
   "Bermuda_Triangle-name": "Triángulo de las Bermudas",
   "Big6-name": "Big 6",
   "Bob27-name": "Bob '27",
   "By_Fives-name": "By 5",
   "Chti_501-name": "Ch'ti 501",
   "Ho_One-name": "'01",
   "add-favorite": "Añadir a favoritos",
   "animated-background": "Fondo animado",
   "animated-background-auto": "Automático ({rate} imágenes/s en este Pi)",
   "animated-background-auto-short": "Auto ({rate}/s)",
   "animated-background-auto-still": "Automático (imagen fija en este Pi)",
   "animated-background-auto-still-short": "Auto (fija)",
   "animated-background-choose": "Fondo animado: vídeo o GIF animado, efecto, fondo dibujado",
   "animated-background-choose-video": "Vídeo o GIF animado del fondo",
   "animated-background-copying": "Copiando el vídeo…",
   "animated-background-cut": "(los primeros {seconds} segundos del vídeo)",
   "animated-background-effect": "Efecto dibujado",
   "animated-background-effect-amount": "Cantidad",
   "animated-background-effect-color": "Color del efecto",
   "animated-background-effect-speed": "Velocidad",
   "animated-background-fps": "{rate} imágenes/s",
   "animated-background-help": "El fondo animado sustituye al fondo del tema en las pantallas antes de las partidas (el vídeo: no en las que tienen fondo propio; el efecto dibujado: en todas, sobre su fondo). El vídeo se prepara una sola vez, en segundo plano, en pausa durante las partidas. Fotogramas: ajústelos según su máquina; demasiadas imágenes por segundo pueden ralentizarla.",
   "animated-background-hint": "Validar: cambiar la línea (la vista previa sigue) · Guardar para conservar",
   "animated-background-none": "Ninguno",
   "animated-background-none-all": "Sin fondo animado",
   "animated-background-preparing": "Preparando el vídeo: {percent} % (mientras tanto: una imagen fija)",
   "animated-background-rate": "Fotogramas",
   "animated-background-ready": "Listo: {frames} imágenes, {seconds} s en bucle",
   "animated-background-saved": "Fondo animado guardado",
   "animated-background-scene": "Fondo animado",
   "animated-background-scene-color": "Color del fondo",
   "animated-background-scenes": "Fondos animados",
   "animated-background-scenes-hint": "Dibujados por la máquina, sin vídeo: cada uno en la vista previa",
   "animated-background-state-failed": "Vídeo ilegible (ver logs/raspydarts.log): una imagen fija en su lugar",
   "animated-background-state-none": "Sin vídeo: el fondo del tema",
   "animated-background-state-preparing": "Preparando el vídeo…",
   "animated-background-state-still": "Una imagen fija del vídeo",
   "animated-background-still": "Imagen fija",
   "animated-background-type": "Tipo de fondo",
   "animated-background-video": "Medio",
   "animated-background-video-none": "Por elegir…",
   "animated-effect-amount-few": "Poco",
   "animated-effect-amount-many": "Mucho",
   "animated-effect-amount-normal": "Normal",
   "animated-effect-bubbles": "Burbujas",
   "animated-effect-color-auto": "Colores de origen",
   "animated-effect-color-blue": "Azul",
   "animated-effect-color-green": "Verde",
   "animated-effect-color-orange": "Naranja",
   "animated-effect-color-purple": "Violeta",
   "animated-effect-color-red": "Rojo",
   "animated-effect-color-theme": "Color del tema",
   "animated-effect-color-white": "Blanco",
   "animated-effect-color-yellow": "Amarillo",
   "animated-effect-confetti": "Confeti",
   "animated-effect-darts": "Dardos",
   "animated-effect-fireflies": "Luciérnagas",
   "animated-effect-hint": "Izquierda / derecha: cambiar el valor · Validar: la lista · Guardar para conservar",
   "animated-effect-leaves": "Hojas de otoño",
   "animated-effect-none": "Ninguno",
   "animated-effect-rain": "Lluvia",
   "animated-effect-snow": "Nieve",
   "animated-effect-sparks": "Chispas",
   "animated-effect-speed-fast": "Rápida",
   "animated-effect-speed-normal": "Normal",
   "animated-effect-speed-slow": "Lenta",
   "animated-effect-twinkles": "Destellos",
   "animated-scene-dartboard": "Diana luminosa",
   "animated-scene-fireworks": "Fuegos artificiales",
   "animated-scene-logo-bounce": "Logo que rebota",
   "animated-scene-logo-spin": "Logo que gira",
   "animated-scene-night-sky": "Cielo estrellado",
   "animated-scene-none": "Ninguno",
   "animated-scene-shapes": "Formas geométricas",
   "animated-scene-soft-lights": "Luces suaves",
   "animated-scene-starfield": "Viaje entre las estrellas",
   "animated-type-effect": "Efecto dibujado",
   "animated-type-help-effect": "Partículas sobre el fondo de cada menú (su imagen o la del tema)",
   "animated-type-help-none": "El fondo del tema, sin animación",
   "animated-type-help-scene": "Un fondo dibujado por la máquina (logo, estrellas, formas), sin vídeo",
   "animated-type-help-scene-effect": "El fondo dibujado por la máquina, con las partículas encima",
   "animated-type-help-video": "Un vídeo (MP4, WebM…) o un GIF animado, preparado una sola vez en segundo plano",
   "animated-type-none": "Ninguno",
   "animated-type-scene": "Fondo animado dibujado",
   "animated-type-scene-effect": "Fondo animado + efecto",
   "animated-type-video": "Vídeo o GIF animado",
   "animations": "Animaciones LED",
   "autodarts": "Autodarts",
   "back": "Atrás",
   "back-to-desktop": "Volver al escritorio",
   "backups": "Gestión de copias de seguridad",
   "btn_update": "Comprobar actualizaciones",
   "button-leds": "LED de los botones",
   "cat-classic": "Clásicos",
   "cat-classic-desc": "Los juegos de dardos conocidos: 501, Cricket, Killer…",
   "cat-favorites": "Mis favoritos",
   "cat-favorites-desc": "Sus juegos preferidos, con sus ajustes guardados",
   "cat-fun": "Diversión",
   "cat-fun-desc": "Juegos de mesa y de ambiente, jugados en la diana",
   "cat-sport": "Deportes",
   "cat-sport-desc": "Fútbol, golf, bolos… jugados con dardos",
   "choice-editor-cards": "Zona de las tarjetas",
   "choice-editor-columns-games": "Juegos por fila",
   "choice-editor-columns-options": "Columnas de opciones",
   "choice-editor-game-card": "Ficha del juego",
   "choice-editor-game-title": "Título del juego",
   "choice-editor-games": "Zona de los juegos",
   "choice-editor-note": "Juegos atenuados",
   "choice-editor-option-card": "Descripción de la opción",
   "choice-editor-options": "Zona de las opciones",
   "choice-editor-portrait": "ajustes del modo vertical",
   "choice-editor-reset-all": "Dejarlo todo como antes",
   "choice-editor-reset-one": "Dejar como antes",
   "choice-editor-show-game-card": "Ficha del juego",
   "choice-editor-show-option-card": "Descripción de la opción",
   "choose-game": "Elegir este juego",
   "chtimiss": "ChtiMISS",
   "coins": "Monedero",
   "competition": "Competición",
   "continue": "Continuar",
   "customization": "Configuración del juego",
   "dmd-backup-menu": "Copias de seguridad",
   "dmd-bestwin": "¡Que gane el mejor!",
   "dmd-game-choice": "Selección de juego",
   "dmd-game-classic": "Juegos clásicos",
   "dmd-game-favorites": "Juegos favoritos",
   "dmd-game-fun": "Juegos divertidos",
   "dmd-game-sport": "Juegos de deportes",
   "dmd-gif": "GIF de los tiros",
   "dmd-gif-N": "No",
   "dmd-gif-O": "Sí",
   "dmd-gif-short-N": "sin GIF",
   "dmd-gif-short-O": "con GIF",
   "dmd-inherit-general": "Como para todos los juegos",
   "dmd-inherit-type": "Como el tipo",
   "dmd-my-players": "Mis jugadores",
   "dmd-player-bank": "Banco de jugadores",
   "dmd-player-choice": "Selección de jugadores",
   "dmd-player-favorites": "Jugadores favoritos",
   "dmd-score": "Visualización de la puntuación",
   "dmd-score-by-game": "Por tipo y por juego",
   "dmd-score-general": "Para todos los juegos",
   "dmd-score-try": "Probar la visualización de la puntuación",
   "dmd-score-trying": "Prueba enviada a la pantalla",
   "dmd-score-whole-classic": "Todos los juegos clásicos",
   "dmd-score-whole-fun": "Todos los juegos fun",
   "dmd-score-whole-sport": "Todos los juegos de deporte",
   "dmd-server-favorites": "Servidores favoritos",
   "dmd-style": "Estilo de la puntuación",
   "dmd-style-camera": "Cámara grande",
   "dmd-style-cards": "Las cartas",
   "dmd-style-classic": "Clásico",
   "dmd-style-drum": "El tambor",
   "dmd-style-duck": "Caza de patos",
   "dmd-style-ducks": "Tiro a los patos",
   "dmd-style-help-camera": "Como Moderno, con una gran ventana de cámara: busca y filma en primer plano el segmento acertado. El marcador está a la derecha.",
   "dmd-style-help-cards": "Unas cartas revelan el segmento (una por multiplicador) y luego una carta grande; una carta se da la vuelta en «MISS».",
   "dmd-style-help-classic": "La visualización habitual de los tres dardos, sin fondo durante la partida.",
   "dmd-style-help-drum": "Una baqueta golpea el tambor una vez por multiplicador y el parche se ilumina; en un fallo, golpea el borde.",
   "dmd-style-help-duck": "Un perro de caza sale de la hierba con el segmento acertado y se burla de un tiro fallado. Durante la partida, fondo: cielo nocturno, árboles y hierba.",
   "dmd-style-help-ducks": "La misma caseta, con patos amarillos que caen hacia atrás al acertarles; en un fallo, la cortina se rasga.",
   "dmd-style-help-modern": "Una cámara filma la diana: zoom en el segmento acertado, la diana explota con un tiro fallado. Durante la partida, fondo: muro de ladrillos y diana.",
   "dmd-style-help-pipes": "Una caseta de feria: las pipas estallan (una por multiplicador, una ráfaga para el bull); en un fallo, la cortina se rasga.",
   "dmd-style-help-random": "Un estilo animado elegido al azar al empezar cada partida, para variar. Los juegos con estilo propio (Balltrap) lo conservan.",
   "dmd-style-help-ringboy": "El mismo ring de boxeo, con un ring boy que presenta el segmento; focos y confeti para el bull, se tira la toalla y el público abuchea en un fallo. Un ring boy nuevo para cada jugador.",
   "dmd-style-help-ringgirl": "Un ring de boxeo de noche: una ring girl entra con un cartel con el segmento, que luego aparece en grande; focos y confeti para el bull, se tira la toalla y el público abuchea en un fallo. Una ring girl nueva para cada jugador.",
   "dmd-style-help-shuriken": "Los shurikens se clavan en tablas (uno por multiplicador, kunais para el bull); en un fallo, rebotan.",
   "dmd-style-help-skater": "Un skater pinta el segmento con spray en un muro de ladrillos; en un fallo, tropieza con una piedra.",
   "dmd-style-help-wave": "Una ola de estampa japonesa se retira y descubre el segmento; en un fallo, el sol explota. Durante la partida: nubes y pétalos de cerezo.",
   "dmd-style-modern": "Moderno",
   "dmd-style-pipes": "Tiro a las pipas",
   "dmd-style-random": "Aleatorio en cada partida",
   "dmd-style-ringboy": "Ring boy",
   "dmd-style-ringgirl": "Ring girl",
   "dmd-style-shuriken": "El shuriken",
   "dmd-style-skater": "El skater",
   "dmd-style-wave": "La ola",
   "dmd-version-needed": "Moderno y Caza de patos: Raspy2DMD 1.6.2.3 o posterior",
   "dmd-version-needed-1624": "Este estilo: Raspy2DMD 1.6.2.4 o posterior",
   "dmd-version-old": "Moderno y Caza de patos: Raspy2DMD 1.6.2.3 o posterior (instalado: {}); la puntuación queda en Clásico",
   "dmd-version-old-1624": "Este estilo: Raspy2DMD 1.6.2.4 o posterior (instalado: {}); se usa Moderno",
   "dmd-wait": "En espera durante la partida",
   "dmd-wait-N": "Escena del estilo",
   "dmd-wait-O": "Animación habitual",
   "down": "Abajo",
   "edit-screens": "Editar pantallas",
   "editor-background": "Fondo",
   "editor-background-all": "Aplicar este fondo a todas las pantallas",
   "editor-background-animated": "Fondo animado",
   "editor-background-image": "Imagen",
   "editor-background-theme": "Fondo del tema",
   "editor-background-this": "Solo para esta pantalla",
   "editor-delete-button": "¿Eliminar el botón «{name}»?",
   "editor-delete-shown": "¿Dejar de mostrar «{name}» en esta pantalla?",
   "editor-image-default": "Por defecto",
   "editor-name": "Nombre",
   "editor-screen-categories": "Tipo de juego",
   "editor-screen-games": "Elección del juego",
   "editor-screen-options": "Opciones del juego",
   "editor-screen-players": "Elección de jugadores",
   "exhibition": "Modo exposición",
   "exit": "Salir",
   "favorite": "Favorito",
   "favorite-add-game": "Añadir a favoritos",
   "favorite-add-options": "Nuevo favorito con opciones",
   "favorite-add-plain": "Nuevo favorito sin opciones",
   "favorite-added": "Añadido a tus favoritos",
   "favorite-already": "Ya está en tus favoritos con estos ajustes",
   "favorite-ask": "Seleccionar al iniciar",
   "favorite-choose": "Elegir de la lista de jugadores",
   "favorite-count": "Número de jugadores para favorito",
   "favorite-define-options": "¿definir opciones?",
   "favorite-edit-options": "Editar opciones",
   "favorite-edit-players": "Editar jugadores",
   "favorite-empty": "vacío",
   "favorite-exists": "El favorito ya existe",
   "favorite-generic": "Jugador 1, Jugador 2...",
   "favorite-last": "Últimos jugadores seleccionados",
   "favorite-no-options": "Sin opciones: se seleccionan en cada inicio",
   "favorite-not-saved": "El favorito no pudo guardarse",
   "favorite-numbered": "¿Guardar como favorito numerado?",
   "favorite-numbered-remove": "Eliminar este favorito",
   "favorite-numbered-sub": "Favorito 1 a 9: aparece en el menú principal solo si se configura en el archivo de menú (favorite:fav1…)",
   "favorite-options-legend": "Opt. : opciones predefinidas sin pantalla de opciones",
   "favorite-options-mark": "Opt.",
   "favorite-options-title": "Opciones de favorito",
   "favorite-pick-sub": "Entre Mis jugadores",
   "favorite-place-button": "¿Añadir botón de acceso directo al menú principal?",
   "favorite-player": "Jugador",
   "favorite-players": "Jugadores favoritos",
   "favorite-players-sub": "¿Con qué jugadores iniciar?",
   "favorite-remove": "Eliminar de favoritos",
   "favorite-removed": "Favorito {number} eliminado",
   "favorite-replace": "Reemplazar favorito",
   "favorite-save": "Guardar",
   "favorite-save-sub": "Elija el número de favorito (el favorito existente requiere confirmación para sobrescribir)",
   "favorite-saved": "Favorito {number} guardado",
   "favorite-to-button": "Añadir al botón del menú principal",
   "favorite-too-few": "Faltan jugadores. ¿Continuar?",
   "favorite-too-many": "Se eliminarán los jugadores sobrantes. ¿Continuar?",
   "favorite-with-options": "con opciones",
   "favorite-without-options": "sin opciones",
   "favorites-games": "Juegos favoritos",
   "favorites-players": "Jugadores favoritos",
   "favorites-servers": "Servidores favoritos",
   "gallery": "Galería",
   "game": "Juego",
   "game-cat": "Categoría de juego",
   "game-cat-help": "Toque una tarjeta, o apunte al 20, 3, 11, 6 para moverse y al centro para validar",
   "game-list": "Selección de juego",
   "game-list-help": "Toque un juego para leer sus reglas, o apunte al 20, 3, 11, 6 para moverse y al centro para validar",
   "game-not-playable": "No se juega con {count} jugadores",
   "game-options": "Opciones de juego",
   "game-options-help": "Toque una opción para cambiarla, o apunte al 20, 3, 11, 6 para moverse y al centro para validar",
   "game-playable": "Jugable con {count} jugadores",
   "game-players-only": "solo {count} jugadores",
   "game-players-pairs": "(por parejas)",
   "game-players-range": "Para: {low} a {high} jugadores",
   "game-players-short": "{low} a {high} jugadores",
   "game-rule": "Las reglas",
   "game-rule-full": "Las reglas del juego",
   "game-type": "Juego",
   "game-type-local": "Partida individual",
   "game-type-manual": "Crear partida en red",
   "game-type-master": "Unirse a partida en red",
   "game-type-menu": "Raspydarts",
   "games-count": "{count} juegos",
   "games-count-one": "{count} juego",
   "granboard": "Diana Bluetooth",
   "journey-decor-game": "Imagen del juego",
   "journey-decor-image": "Imagen elegida",
   "journey-decor-none": "Ninguno",
   "journey-decor-theme": "Fondo del tema",
   "journey-editor-decor-image": "Imagen del decorado",
   "journey-editor-game": "El juego elegido",
   "journey-editor-panel-description": "Descripción",
   "journey-editor-panel-earlier": "Adelantar un puesto",
   "journey-editor-panel-hidden": "oculto",
   "journey-editor-panel-image": "Imagen del panel",
   "journey-editor-panel-later": "Retrasar un puesto",
   "journey-editor-panel-logo": "Logotipo",
   "journey-editor-panel-shown": "visible",
   "journey-editor-panel-visible": "Visible",
   "journey-editor-panels": "Paneles de tipos de juego",
   "journey-editor-panels-edit": "Modificar los paneles",
   "journey-editor-players-always": "Elección de jugadores (presentaciones Tarjetas y Logotipos)",
   "journey-editor-row": "Fila de juegos",
   "journey-editor-rule": "Reglas del juego",
   "journey-editor-screen-players": "¿Quién juega? (recorrido de la partida)",
   "journey-editor-title": "Título de la pantalla",
   "journey-editor-veil": "Intensidad del velo",
   "journey-favorite": "Añadir a favoritos",
   "journey-favorite-direct": "La partida empieza enseguida: sin pantalla de opciones",
   "journey-from-favorite": "Del favorito",
   "journey-layout-cards": "Tarjetas",
   "journey-layout-cards-long": "Tarjetas (moderno y más sobrio)",
   "journey-layout-journey": "Recorrido",
   "journey-layout-journey-long": "Recorrido (moderno, con la columna de pasos)",
   "journey-layout-tiles": "Logotipos",
   "journey-layout-tiles-long": "Logotipos (como antes: tipo de juego en logotipos, elección del juego y opciones en tarjetas)",
   "journey-more-options": "{count} opciones más",
   "journey-more-options-one": "1 opción más",
   "journey-more-rule": "+ {count} líneas más de reglas",
   "journey-more-rule-one": "+ 1 línea más de reglas",
   "journey-options": "Últimos ajustes",
   "journey-player-one": "1 jugador",
   "journey-players": "{count} jugadores",
   "journey-room": "¿Qué sala?",
   "journey-setting-column": "Columna de pasos",
   "journey-setting-decor": "Decorado",
   "journey-setting-layout": "Presentación",
   "journey-step": "Paso {number}",
   "journey-type": "¿Qué tipo de juego?",
   "journey-values": "Valores",
   "journey-who": "¿Quién juega?",
   "keep-settings": "Guardar estos ajustes",
   "launch-game": "Empezar la partida",
   "left": "Quedan",
   "leisure": "Ocio",
   "miscellaneous": "Varios (Favoritos, ajustes...)",
   "mode": "Modo",
   "more-games-below": "{count} juegos más abajo",
   "more-games-below-one": "1 juego más abajo",
   "more-options-below": "{count} opciones más abajo",
   "more-options-below-one": "1 opción más abajo",
   "music-player": "Reproductor MP3",
   "music-source": "Fuente de las canciones",
   "my-players": "Mis jugadores",
   "no": "No",
   "online-accept": "Aceptar",
   "online-change-account": "Cambiar cuenta",
   "online-change-server": "Cambiar servidor",
   "online-chat": "Jugadores y chat",
   "online-create": "Crear partida",
   "online-invite": "Invitar",
   "online-logout": "Cerrar sesión",
   "online-quick": "Respuestas rápidas",
   "online-refuse": "Rechazar",
   "online-settings": "Ajustes de juego en línea",
   "online-title": "Partida en red",
   "online-write": "Escribir",
   "option-advice": "Consejo: {advice}",
   "option-heading": "Opción",
   "option-no-help": "Todavía no hay explicación para esta opción: las reglas completas la describen.",
   "option-values": "Valores: {values}",
   "options-count": "{count} opciones",
   "pale-games": "Los juegos pálidos no se juegan con {count} ({game}: {players})",
   "parameters": "Parámetros",
   "players-add-player": "Añadir un jugador",
   "players-add-robot": "Añadir un robot",
   "players-chip": "{count} jugadores",
   "players-editor-image-add-player": "Imagen de « Añadir un jugador »",
   "players-editor-image-add-robot": "Imagen de « Añadir un robot »",
   "players-editor-image-remove": "Imagen del botón de quitar",
   "players-editor-reset-one": "Volver a su sitio",
   "players-editor-tiles": "Zona de las fichas",
   "players-names": "Elección de jugadores",
   "players-names-subtitle": "Pulse + para añadir, - para eliminar, / para jugador IA, * para el color del jugador, <Tab> para mezclar",
   "players-tiles-subtitle": "Elige una ficha para cambiar el jugador, + para añadir, - para quitar, * para cambiar su color",
   "raspy2dmd": "Pantalla DMD (Raspy2DMD)",
   "realy-stop": "¿Realmente desea salir?",
   "remove-favorite": "Quitar de favoritos",
   "reset": "Restablecer",
   "restart": "Jugar de nuevo",
   "right": "Derecha",
   "robot-level-3": "Robot Intermedio",
   "robot-name": "Robot",
   "rule-on-phone": "Las reglas completas en el móvil:",
   "save": "Guardar",
   "screens-background": "Fondo de las pantallas",
   "screens-background-replace": "Estas pantallas tienen un fondo propio: {screens}. Tomarán este. ¿Continuar?",
   "sets": "Sets",
   "setup": "Configuración del material",
   "setup-buttons": "Configuración de botones y toys",
   "setup-cam": "Configuración de cámara",
   "setup-card": "Tarjeta y lectura de los dardos",
   "setup-couleurs-segments": "Configuración de colores originales de segmentos",
   "setup-leds": "Asignación de LEDs",
   "setup-pinsleds": "Configuración de LEDs",
   "setup-target-leds": "LED de la diana",
   "shake": "Mezclar",
   "step-game": "Juego",
   "step-options": "Opciones",
   "step-play": "Partida",
   "step-players": "Jugadores",
   "step-type": "Tipo de juego",
   "tab-camera": "Cámara",
   "tab-devices": "Periféricos",
   "tab-leds": "LED",
   "tab-target": "Diana",
   "tab-tests": "Pruebas",
   "test-buttons": "Prueba de botones",
   "test-target": "Prueba de diana",
   "test-toys": "Prueba de toys",
   "theme-align-center": "Al centro",
   "theme-align-left": "A la izquierda",
   "theme-align-right": "A la derecha",
   "theme-back": "Volver",
   "theme-blue": "Azul",
   "theme-cancel": "Cancelar",
   "theme-create": "Crear un tema…",
   "theme-create-bad": "Nombre del tema: letras, cifras, espacios, - y _ ({most} caracteres como máximo)",
   "theme-create-copying": "Copiando el tema…",
   "theme-create-done": "Tema {name} creado a partir de {theme}",
   "theme-create-exists": "Este nombre ya lo usa un tema de la máquina",
   "theme-create-failed": "No se ha podido crear o eliminar el tema (ver el registro)",
   "theme-create-name": "Nombre del nuevo tema (copia de {theme})",
   "theme-create-space": "No hay espacio suficiente en la tarjeta ({size} MB que copiar)",
   "theme-customize": "Personalizar el tema",
   "theme-delete": "Eliminar un tema",
   "theme-delete-done": "Tema {name} eliminado",
   "theme-delete-explain": "Sus archivos (menús, colores, imágenes, sonidos, vídeos) se borrarán de la máquina",
   "theme-delete-none": "Ningún tema que eliminar (el tema en uso se queda)",
   "theme-delete-question": "¿Eliminar el tema {name}?",
   "theme-export": "Exportar el tema",
   "theme-export-home": "En la máquina (Carpeta personal > Exports)",
   "theme-export-media": "¿Incluir los vídeos y sonidos del tema ({size} MB)?",
   "theme-export-media-explain": "No: un archivo mucho más ligero (colores, menús, imágenes y fuente)",
   "theme-export-none": "Este tema no tiene carpeta que exportar",
   "theme-export-readonly": "No se puede escribir en esta carpeta",
   "theme-export-running": "Ya hay una exportación en curso",
   "theme-export-started": "Exportando el tema en segundo plano, a:",
   "theme-export-to-folder": "A una carpeta o una memoria USB",
   "theme-export-to-raspyhub": "A RaspyHub",
   "theme-export-where": "Exportar el tema: ¿dónde?",
   "theme-export-where-hint": "Abra la carpeta deseada (una llave USB…), luego « Elegir esta carpeta »",
   "theme-fine": "Ajuste fino",
   "theme-green": "Verde",
   "theme-group-games": "Juegos",
   "theme-group-general": "General",
   "theme-group-menus": "Menús",
   "theme-help": "Clic o flechas: una etiqueta · Clic o Intro: cambiar su color · Esc: los paneles (*: color elegido)",
   "theme-import": "Importar un tema",
   "theme-import-copying": "Copiando el tema…",
   "theme-import-exists": "El tema {theme} ya existe. ¿Sustituirlo?",
   "theme-import-exists-explain": "Sí: el antiguo se guarda aparte · No: el nuevo recibe otro nombre",
   "theme-import-failed": "Importación imposible (ver el registro)",
   "theme-import-folder": "Importar una carpeta",
   "theme-import-hint": "Un archivo .zip, o una carpeta abierta y luego « Elegir esta carpeta »",
   "theme-import-not-theme": "No es un tema: ningún archivo Colorset.cfg",
   "theme-import-raspyhub": "Descargar desde RaspyHub",
   "theme-import-reading": "Leyendo el tema…",
   "theme-import-use": "Tema {theme} importado. ¿Usarlo ahora?",
   "theme-import-zip": "Importar una carpeta comprimida (.zip)",
   "theme-keyboard-mouse": "Rueda o flechas: elegir - Validar: abrir o cambiar - Pulsación larga o Esc: volver",
   "theme-new-installed": "Nuevo tema {theme} instalado",
   "theme-new-where": "Para usarlo: Parámetros > Editar pantallas > Tema",
   "theme-none": "Ninguno",
   "theme-offer-done": "Tema {theme} actualizado",
   "theme-offer-explain": "Sí: el tema antiguo se guarda aparte, sus cambios (menús, colores) no se conservan. No: la encontrará más tarde en Importar un tema.",
   "theme-offer-question": "Hay una nueva versión del tema {theme} ({size} MB). ¿Descargarla?",
   "theme-offer-title": "Nuevo tema",
   "theme-origin": "Color del tema",
   "theme-origin-value": "Valor del tema",
   "theme-plate-bob27": "Bob's 27",
   "theme-plate-borders": "Bordes y redondeos",
   "theme-plate-description": "Descripción de un juego",
   "theme-plate-fighters": "Fighters / Punch-Out",
   "theme-plate-game": "Pantalla de juego",
   "theme-plate-games": "Colores usados por algunos juegos",
   "theme-plate-journey": "Elección de partida (recorrido)",
   "theme-plate-menus": "Pantalla principal",
   "theme-plate-messages": "Mensajes",
   "theme-plate-players": "Colores de los jugadores",
   "theme-plate-settings": "Listas de ajustes y mensajes de estado",
   "theme-plate-shortcuts": "Atajos y alineación de los textos",
   "theme-plate-tiles": "Fichas de jugadores",
   "theme-position-bottom": "Margen inferior",
   "theme-position-left": "Margen izquierdo",
   "theme-position-right": "Margen derecho",
   "theme-position-set": "Definir la posición…",
   "theme-position-title": "Posición del texto en su espacio",
   "theme-position-top": "Margen superior",
   "theme-red": "Rojo",
   "theme-round-max": "Máximo (píldora)",
   "theme-save-question": "¿Guardar el tema?",
   "theme-shortcut-keys": "Teclas F1, F2…",
   "theme-shortcut-none": "Sin atajo",
   "theme-tile-auto": "Auto",
   "theme-tile-name-bottom": "Debajo del avatar",
   "theme-tile-name-hidden": "Oculto",
   "theme-tile-name-top": "Encima del avatar",
   "theme-tile-remove-bottom-left": "Abajo a la izquierda",
   "theme-tile-remove-bottom-right": "Abajo a la derecha",
   "theme-tile-remove-free": "Posición libre",
   "theme-tile-remove-top-left": "Arriba a la izquierda",
   "theme-tile-remove-top-right": "Arriba a la derecha",
   "theme-tile-round": "Círculo perfecto",
   "theme-tile-round-place": "Posición del círculo",
   "theme-transparent": "Transparente",
   "theme-valign-bottom": "Abajo",
   "theme-valign-top": "Arriba",
   "theme-value": "Valor…",
   "trophees": "Trofeos y progreso",
   "up": "Arriba",
   "usb-pads": "Configuración de botones, mandos y gamepads USB",
   "voice": "Control por voz",
   "yes": "Sí"
  },
  "it": {
   "Batard-name": "Bastardo",
   "Bermuda_Triangle-name": "Triangolo delle Bermude",
   "Big6-name": "Big 6",
   "Bob27-name": "Bob '27",
   "By_Fives-name": "By 5",
   "Chti_501-name": "Ch'ti 501",
   "Ho_One-name": "'01",
   "add-favorite": "Aggiungi ai preferiti",
   "animated-background": "Sfondo animato",
   "animated-background-auto": "Automatico ({rate} immagini/s su questo Pi)",
   "animated-background-auto-short": "Auto ({rate}/s)",
   "animated-background-auto-still": "Automatico (immagine fissa su questo Pi)",
   "animated-background-auto-still-short": "Auto (fissa)",
   "animated-background-choose": "Sfondo animato: video o GIF animata, effetto, sfondo disegnato",
   "animated-background-choose-video": "Video o GIF animata dello sfondo",
   "animated-background-copying": "Copia del video…",
   "animated-background-cut": "(i primi {seconds} secondi del video)",
   "animated-background-effect": "Effetto disegnato",
   "animated-background-effect-amount": "Quantità",
   "animated-background-effect-color": "Colore dell'effetto",
   "animated-background-effect-speed": "Velocità",
   "animated-background-fps": "{rate} immagini/s",
   "animated-background-help": "Lo sfondo animato sostituisce lo sfondo del tema nelle schermate prima delle partite (il video: non in quelle con uno sfondo proprio; l'effetto disegnato: in tutte, sopra il loro sfondo). Il video viene preparato una sola volta, in background, in pausa durante le partite. Fotogrammi: regolateli secondo la vostra macchina; troppe immagini al secondo possono rallentarla.",
   "animated-background-hint": "Convalidare: cambiare la riga (l'anteprima segue) · Salvare per tenerlo",
   "animated-background-none": "Nessuno",
   "animated-background-none-all": "Nessuno sfondo animato",
   "animated-background-preparing": "Preparazione del video: {percent} % (nel frattempo: un'immagine fissa)",
   "animated-background-rate": "Fotogrammi",
   "animated-background-ready": "Pronto: {frames} immagini, {seconds} s in loop",
   "animated-background-saved": "Sfondo animato salvato",
   "animated-background-scene": "Sfondo animato",
   "animated-background-scene-color": "Colore dello sfondo",
   "animated-background-scenes": "Sfondi animati",
   "animated-background-scenes-hint": "Disegnati dalla macchina, senza video: ognuno nell'anteprima",
   "animated-background-state-failed": "Video illeggibile (vedi logs/raspydarts.log): un'immagine fissa al suo posto",
   "animated-background-state-none": "Nessun video: lo sfondo del tema",
   "animated-background-state-preparing": "Preparazione del video…",
   "animated-background-state-still": "Un'immagine fissa del video",
   "animated-background-still": "Immagine fissa",
   "animated-background-type": "Tipo di sfondo",
   "animated-background-video": "Media",
   "animated-background-video-none": "Da scegliere…",
   "animated-effect-amount-few": "Poco",
   "animated-effect-amount-many": "Molto",
   "animated-effect-amount-normal": "Normale",
   "animated-effect-bubbles": "Bolle",
   "animated-effect-color-auto": "Colori d'origine",
   "animated-effect-color-blue": "Blu",
   "animated-effect-color-green": "Verde",
   "animated-effect-color-orange": "Arancione",
   "animated-effect-color-purple": "Viola",
   "animated-effect-color-red": "Rosso",
   "animated-effect-color-theme": "Colore del tema",
   "animated-effect-color-white": "Bianco",
   "animated-effect-color-yellow": "Giallo",
   "animated-effect-confetti": "Coriandoli",
   "animated-effect-darts": "Freccette",
   "animated-effect-fireflies": "Lucciole",
   "animated-effect-hint": "Sinistra / destra: cambiare il valore · Convalidare: l'elenco · Salvare per tenerlo",
   "animated-effect-leaves": "Foglie d'autunno",
   "animated-effect-none": "Nessuno",
   "animated-effect-rain": "Pioggia",
   "animated-effect-snow": "Neve",
   "animated-effect-sparks": "Scintille",
   "animated-effect-speed-fast": "Veloce",
   "animated-effect-speed-normal": "Normale",
   "animated-effect-speed-slow": "Lenta",
   "animated-effect-twinkles": "Scintillii",
   "animated-scene-dartboard": "Bersaglio luminoso",
   "animated-scene-fireworks": "Fuochi d'artificio",
   "animated-scene-logo-bounce": "Logo che rimbalza",
   "animated-scene-logo-spin": "Logo che gira",
   "animated-scene-night-sky": "Cielo stellato",
   "animated-scene-none": "Nessuno",
   "animated-scene-shapes": "Forme geometriche",
   "animated-scene-soft-lights": "Luci soffuse",
   "animated-scene-starfield": "Viaggio tra le stelle",
   "animated-type-effect": "Effetto disegnato",
   "animated-type-help-effect": "Particelle sopra lo sfondo di ogni menu (la sua immagine o quella del tema)",
   "animated-type-help-none": "Lo sfondo del tema, senza animazione",
   "animated-type-help-scene": "Uno sfondo disegnato dalla macchina (logo, stelle, forme), senza video",
   "animated-type-help-scene-effect": "Lo sfondo disegnato dalla macchina, con le particelle sopra",
   "animated-type-help-video": "Un video (MP4, WebM…) o una GIF animata, preparata una sola volta in background",
   "animated-type-none": "Nessuno",
   "animated-type-scene": "Sfondo animato disegnato",
   "animated-type-scene-effect": "Sfondo animato + effetto",
   "animated-type-video": "Video o GIF animata",
   "animations": "Animazioni LED",
   "autodarts": "Autodarts",
   "back": "Indietro",
   "back-to-desktop": "Torna al desktop",
   "backups": "Gestione backup",
   "btn_update": "Cerca aggiornamenti",
   "button-leds": "LED dei pulsanti",
   "cat-classic": "Classici",
   "cat-classic-desc": "I giochi di freccette conosciuti: 501, Cricket, Killer…",
   "cat-favorites": "I miei preferiti",
   "cat-favorites-desc": "I tuoi giochi preferiti, con le loro impostazioni salvate",
   "cat-fun": "Divertimento",
   "cat-fun-desc": "Giochi da tavolo e di festa, giocati sul bersaglio",
   "cat-sport": "Sport",
   "cat-sport-desc": "Calcio, golf, bowling… giocati con le freccette",
   "choice-editor-cards": "Zona delle schede",
   "choice-editor-columns-games": "Giochi per riga",
   "choice-editor-columns-options": "Colonne di opzioni",
   "choice-editor-game-card": "Scheda del gioco",
   "choice-editor-game-title": "Titolo del gioco",
   "choice-editor-games": "Zona dei giochi",
   "choice-editor-note": "Giochi sbiaditi",
   "choice-editor-option-card": "Descrizione dell'opzione",
   "choice-editor-options": "Zona delle opzioni",
   "choice-editor-portrait": "impostazioni della modalità verticale",
   "choice-editor-reset-all": "Rimetti tutto come prima",
   "choice-editor-reset-one": "Rimetti come prima",
   "choice-editor-show-game-card": "Scheda del gioco",
   "choice-editor-show-option-card": "Descrizione dell'opzione",
   "choose-game": "Scegli questo gioco",
   "chtimiss": "ChtiMISS",
   "coins": "Gettoniera",
   "competition": "Competizione",
   "continue": "Continua",
   "customization": "Configurazione del gioco",
   "dmd-backup-menu": "Salvataggi",
   "dmd-bestwin": "Che vinca il migliore!",
   "dmd-game-choice": "Scelta del gioco",
   "dmd-game-classic": "Giochi classici",
   "dmd-game-favorites": "Giochi preferiti",
   "dmd-game-fun": "Giochi divertenti",
   "dmd-game-sport": "Giochi sportivi",
   "dmd-gif": "GIF dei tiri",
   "dmd-gif-N": "No",
   "dmd-gif-O": "Sì",
   "dmd-gif-short-N": "senza GIF",
   "dmd-gif-short-O": "con GIF",
   "dmd-inherit-general": "Come per tutti i giochi",
   "dmd-inherit-type": "Come il tipo",
   "dmd-my-players": "I miei giocatori",
   "dmd-player-bank": "Banca dei giocatori",
   "dmd-player-choice": "Scelta dei giocatori",
   "dmd-player-favorites": "Giocatori preferiti",
   "dmd-score": "Visualizzazione del punteggio",
   "dmd-score-by-game": "Per tipo e per gioco",
   "dmd-score-general": "Per tutti i giochi",
   "dmd-score-try": "Provare la visualizzazione del punteggio",
   "dmd-score-trying": "Prova inviata al display",
   "dmd-score-whole-classic": "Tutti i giochi classici",
   "dmd-score-whole-fun": "Tutti i giochi fun",
   "dmd-score-whole-sport": "Tutti i giochi sport",
   "dmd-server-favorites": "Server preferiti",
   "dmd-style": "Stile del punteggio",
   "dmd-style-camera": "Telecamera grande",
   "dmd-style-cards": "Le carte",
   "dmd-style-classic": "Classico",
   "dmd-style-drum": "Il tamburo",
   "dmd-style-duck": "Caccia alle anatre",
   "dmd-style-ducks": "Tiro alle anatre",
   "dmd-style-help-camera": "Come Moderno, con una grande finestra della telecamera: cerca e riprende da vicino il segmento colpito. Il tabellone è a destra.",
   "dmd-style-help-cards": "Delle carte rivelano il segmento (una per moltiplicatore), poi una carta grande; una carta si gira su «MISS».",
   "dmd-style-help-classic": "La visualizzazione abituale delle tre freccette, senza sfondo durante la partita.",
   "dmd-style-help-drum": "Una bacchetta colpisce il tamburo una volta per moltiplicatore e la pelle si illumina; su un tiro mancato, colpisce il bordo.",
   "dmd-style-help-duck": "Un cane da caccia esce dall'erba con il segmento colpito e prende in giro un tiro mancato. Durante la partita, sfondo: cielo notturno, alberi ed erba.",
   "dmd-style-help-ducks": "Lo stesso baraccone, con anatre gialle che cadono all'indietro quando colpite; su un tiro mancato, la tenda si strappa.",
   "dmd-style-help-modern": "Una telecamera riprende il bersaglio: zoom sul segmento colpito, il bersaglio esplode su un tiro mancato. Durante la partita, sfondo: muro di mattoni e bersaglio.",
   "dmd-style-help-pipes": "Un baraccone da fiera: le pipe esplodono (una per moltiplicatore, una raffica per il bull); su un tiro mancato, la tenda si strappa.",
   "dmd-style-help-random": "Uno stile animato scelto a caso all'inizio di ogni partita, per variare. I giochi con uno stile proprio (Balltrap) lo mantengono.",
   "dmd-style-help-ringboy": "Lo stesso ring di pugilato, con un ring boy che presenta il segmento; riflettori e coriandoli per il bull, su un tiro mancato si getta la spugna e il pubblico fischia. Un nuovo ring boy per ogni giocatore.",
   "dmd-style-help-ringgirl": "Un ring di pugilato di notte: una ring girl entra con un cartello con il segmento, che poi appare in grande; riflettori e coriandoli per il bull, su un tiro mancato si getta la spugna e il pubblico fischia. Una nuova ring girl per ogni giocatore.",
   "dmd-style-help-shuriken": "Gli shuriken si piantano nelle assi (uno per moltiplicatore, kunai per il bull); su un tiro mancato, rimbalzano.",
   "dmd-style-help-skater": "Uno skater dipinge il segmento con la bomboletta su un muro di mattoni; su un tiro mancato, inciampa in un sasso.",
   "dmd-style-help-wave": "Un'onda da stampa giapponese si ritira e scopre il segmento; su un tiro mancato, il sole esplode. Durante la partita: nuvole e petali di ciliegio.",
   "dmd-style-modern": "Moderno",
   "dmd-style-pipes": "Tiro alle pipe",
   "dmd-style-random": "Casuale a ogni partita",
   "dmd-style-ringboy": "Ring boy",
   "dmd-style-ringgirl": "Ring girl",
   "dmd-style-shuriken": "Lo shuriken",
   "dmd-style-skater": "Lo skater",
   "dmd-style-wave": "L'onda",
   "dmd-version-needed": "Moderno e Caccia alle anatre: Raspy2DMD 1.6.2.3 o successivo",
   "dmd-version-needed-1624": "Questo stile: Raspy2DMD 1.6.2.4 o successivo",
   "dmd-version-old": "Moderno e Caccia alle anatre: Raspy2DMD 1.6.2.3 o successivo (installato: {}); il punteggio resta Classico",
   "dmd-version-old-1624": "Questo stile: Raspy2DMD 1.6.2.4 o successivo (installato: {}); al suo posto Moderno",
   "dmd-wait": "In attesa durante la partita",
   "dmd-wait-N": "Scena dello stile",
   "dmd-wait-O": "Animazione abituale",
   "down": "Giù",
   "edit-screens": "Modifica schermi",
   "editor-background": "Sfondo",
   "editor-background-all": "Applica questo sfondo a tutte le schermate",
   "editor-background-animated": "Sfondo animato",
   "editor-background-image": "Immagine",
   "editor-background-theme": "Sfondo del tema",
   "editor-background-this": "Solo per questa schermata",
   "editor-delete-button": "Eliminare il pulsante «{name}»?",
   "editor-delete-shown": "Non mostrare più «{name}» in questa schermata?",
   "editor-image-default": "Predefinita",
   "editor-name": "Nome",
   "editor-screen-categories": "Tipo di gioco",
   "editor-screen-games": "Scelta del gioco",
   "editor-screen-options": "Opzioni del gioco",
   "editor-screen-players": "Scelta dei giocatori",
   "exhibition": "Modalità esposizione",
   "exit": "Esci",
   "favorite": "Preferito",
   "favorite-add-game": "Aggiungi ai preferiti",
   "favorite-add-options": "Nuovo preferito con opzioni",
   "favorite-add-plain": "Nuovo preferito senza opzioni",
   "favorite-added": "Aggiunto ai preferiti",
   "favorite-already": "Già nei preferiti con queste impostazioni",
   "favorite-ask": "Scegli all'avvio",
   "favorite-choose": "Scegli dalla lista giocatori",
   "favorite-count": "Numero di giocatori per il preferito",
   "favorite-define-options": "Definire le opzioni?",
   "favorite-edit-options": "Modifica opzioni",
   "favorite-edit-players": "Modifica giocatori",
   "favorite-empty": "vuoto",
   "favorite-exists": "Il preferito esiste già",
   "favorite-generic": "Giocatore 1, Giocatore 2...",
   "favorite-last": "Ultimi giocatori scelti",
   "favorite-no-options": "Nessuna opzione: scelte a ogni avvio",
   "favorite-not-saved": "Impossibile salvare il preferito",
   "favorite-numbered": "Salva come preferito numerato?",
   "favorite-numbered-remove": "Elimina questo preferito",
   "favorite-numbered-sub": "Preferito da 1 a 9: appare nel menu principale solo se configurato nel file di menu (favorite:fav1…)",
   "favorite-options-legend": "Opt.: opzioni predefinite senza schermata opzioni",
   "favorite-options-mark": "Opt.",
   "favorite-options-title": "Opzioni preferito",
   "favorite-pick-sub": "Tra I miei giocatori",
   "favorite-place-button": "Aggiungere un collegamento nel menu principale?",
   "favorite-player": "Giocatore",
   "favorite-players": "Giocatori preferiti",
   "favorite-players-sub": "Con quali giocatori iniziare?",
   "favorite-remove": "Rimuovi dai preferiti",
   "favorite-removed": "Preferito {number} eliminato",
   "favorite-replace": "Sostituisci preferito",
   "favorite-save": "Salva",
   "favorite-save-sub": "Scegli il numero del preferito (quelli esistenti richiedono conferma per essere sovrascritti)",
   "favorite-saved": "Preferito {number} salvato",
   "favorite-to-button": "Aggiungi al pulsante del menu principale",
   "favorite-too-few": "Mancano dei giocatori. Continuare?",
   "favorite-too-many": "I giocatori in eccesso verranno rimossi. Continuare?",
   "favorite-with-options": "con opzioni",
   "favorite-without-options": "senza opzioni",
   "favorites-games": "Giochi preferiti",
   "favorites-players": "Giocatori preferiti",
   "favorites-servers": "Server preferiti",
   "gallery": "Galleria",
   "game": "Gioco",
   "game-cat": "Categoria di gioco",
   "game-cat-help": "Tocca una carta, oppure mira al 20, 3, 11, 6 per spostarti e al centro per confermare",
   "game-list": "Elenco giochi",
   "game-list-help": "Tocca un gioco per leggerne le regole, oppure mira al 20, 3, 11, 6 per spostarti e al centro per confermare",
   "game-not-playable": "Non si gioca in {count} giocatori",
   "game-options": "Opzioni di gioco",
   "game-options-help": "Tocca un'opzione per cambiarla, oppure mira al 20, 3, 11, 6 per spostarti e al centro per confermare",
   "game-playable": "Giocabile in {count} giocatori",
   "game-players-only": "solo {count} giocatori",
   "game-players-pairs": "(a coppie)",
   "game-players-range": "Per: da {low} a {high} giocatori",
   "game-players-short": "da {low} a {high} giocatori",
   "game-rule": "Le regole",
   "game-rule-full": "Le regole del gioco",
   "game-type": "Gioco",
   "game-type-local": "Partita singola",
   "game-type-manual": "Crea una partita di rete",
   "game-type-master": "Unisciti a una partita di rete",
   "game-type-menu": "Raspydarts",
   "games-count": "{count} giochi",
   "games-count-one": "{count} gioco",
   "granboard": "Bersaglio Bluetooth",
   "journey-decor-game": "Immagine del gioco",
   "journey-decor-image": "Immagine scelta",
   "journey-decor-none": "Nessuno",
   "journey-decor-theme": "Sfondo del tema",
   "journey-editor-decor-image": "Immagine della decorazione",
   "journey-editor-game": "Il gioco scelto",
   "journey-editor-panel-description": "Descrizione",
   "journey-editor-panel-earlier": "Sposta di un posto avanti",
   "journey-editor-panel-hidden": "nascosto",
   "journey-editor-panel-image": "Immagine del pannello",
   "journey-editor-panel-later": "Sposta di un posto indietro",
   "journey-editor-panel-logo": "Logo",
   "journey-editor-panel-shown": "visibile",
   "journey-editor-panel-visible": "Visibile",
   "journey-editor-panels": "Pannelli dei tipi di gioco",
   "journey-editor-panels-edit": "Modifica i pannelli",
   "journey-editor-players-always": "Scelta dei giocatori (presentazioni Schede e Loghi)",
   "journey-editor-row": "Fila dei giochi",
   "journey-editor-rule": "Regole del gioco",
   "journey-editor-screen-players": "Chi gioca? (percorso della partita)",
   "journey-editor-title": "Titolo della schermata",
   "journey-editor-veil": "Intensità del velo",
   "journey-favorite": "Aggiungi ai preferiti",
   "journey-favorite-direct": "La partita parte subito: niente schermata delle opzioni",
   "journey-from-favorite": "Dal preferito",
   "journey-layout-cards": "Schede",
   "journey-layout-cards-long": "Schede (moderno e più sobrio)",
   "journey-layout-journey": "Percorso",
   "journey-layout-journey-long": "Percorso (moderno, con la colonna dei passi)",
   "journey-layout-tiles": "Loghi",
   "journey-layout-tiles-long": "Loghi (come prima: tipo di gioco in loghi, scelta del gioco e opzioni in schede)",
   "journey-more-options": "{count} opzioni in più",
   "journey-more-options-one": "1 opzione in più",
   "journey-more-rule": "+ {count} righe di regole in più",
   "journey-more-rule-one": "+ 1 riga di regole in più",
   "journey-options": "Ultime impostazioni",
   "journey-player-one": "1 giocatore",
   "journey-players": "{count} giocatori",
   "journey-room": "Quale sala?",
   "journey-setting-column": "Colonna dei passi",
   "journey-setting-decor": "Decorazione",
   "journey-setting-layout": "Presentazione",
   "journey-step": "Passo {number}",
   "journey-type": "Che tipo di gioco?",
   "journey-values": "Valori",
   "journey-who": "Chi gioca?",
   "keep-settings": "Salva queste impostazioni",
   "launch-game": "Inizia la partita",
   "left": "Rimasti",
   "leisure": "Svago",
   "miscellaneous": "Varie (Preferiti, impostazioni...)",
   "mode": "Modalità",
   "more-games-below": "altri {count} giochi più in basso",
   "more-games-below-one": "ancora 1 gioco più in basso",
   "more-options-below": "altre {count} opzioni più in basso",
   "more-options-below-one": "ancora 1 opzione più in basso",
   "music-player": "Lettore MP3",
   "music-source": "Sorgente dei brani",
   "my-players": "I miei giocatori",
   "no": "No",
   "online-accept": "Accetta",
   "online-change-account": "Cambia account",
   "online-change-server": "Cambia server",
   "online-chat": "Giocatori e chat",
   "online-create": "Crea partita",
   "online-invite": "Invita",
   "online-logout": "Disconnetti",
   "online-quick": "Risposte rapide",
   "online-refuse": "Rifiuta",
   "online-settings": "Impostazioni gioco online",
   "online-title": "Partita di rete",
   "online-write": "Scrivi",
   "option-advice": "Consigliato: {advice}",
   "option-heading": "Opzione",
   "option-no-help": "Ancora nessuna spiegazione per questa opzione: le regole complete la descrivono.",
   "option-values": "Valori: {values}",
   "options-count": "{count} opzioni",
   "pale-games": "I giochi sbiaditi non si giocano in {count} ({game}: {players})",
   "parameters": "Parametri",
   "players-add-player": "Aggiungi un giocatore",
   "players-add-robot": "Aggiungi un robot",
   "players-chip": "{count} giocatori",
   "players-editor-image-add-player": "Immagine di « Aggiungi un giocatore »",
   "players-editor-image-add-robot": "Immagine di « Aggiungi un robot »",
   "players-editor-image-remove": "Immagine del pulsante per togliere",
   "players-editor-reset-one": "Rimetti al suo posto",
   "players-editor-tiles": "Zona delle tessere",
   "players-names": "Scelta dei giocatori",
   "players-names-subtitle": "Premi + per aggiungere, - per rimuovere, / per IA, * per il colore del giocatore, <Tab> per mescolare",
   "players-tiles-subtitle": "Scegli una tessera per cambiare il giocatore, + per aggiungere, - per togliere, * per cambiare il colore",
   "raspy2dmd": "Schermo DMD (Raspy2DMD)",
   "realy-stop": "Vuoi davvero uscire?",
   "remove-favorite": "Rimuovi dai preferiti",
   "reset": "Ripristina",
   "restart": "Rigioca",
   "right": "Destra",
   "robot-level-3": "Robot Intermedio",
   "robot-name": "Robot",
   "rule-on-phone": "Le regole complete sul telefono:",
   "save": "Salva",
   "screens-background": "Sfondo delle schermate",
   "screens-background-replace": "Queste schermate hanno uno sfondo proprio: {screens}. Prenderanno questo. Continuare?",
   "sets": "Set",
   "setup": "Configurazione hardware",
   "setup-buttons": "Configurazione pulsanti e toys",
   "setup-cam": "Configurazione telecamera",
   "setup-card": "Scheda e lettura delle freccette",
   "setup-couleurs-segments": "Configurazione colori originali dei segmenti",
   "setup-leds": "Assegnazione LED",
   "setup-pinsleds": "Configurazione LED",
   "setup-target-leds": "LED del bersaglio",
   "shake": "Mescola",
   "step-game": "Gioco",
   "step-options": "Opzioni",
   "step-play": "Partita",
   "step-players": "Giocatori",
   "step-type": "Tipo di gioco",
   "tab-camera": "Telecamera",
   "tab-devices": "Periferiche",
   "tab-leds": "LED",
   "tab-target": "Bersaglio",
   "tab-tests": "Test",
   "test-buttons": "Test dei pulsanti",
   "test-target": "Test del bersaglio",
   "test-toys": "Test dei toys",
   "theme-align-center": "Al centro",
   "theme-align-left": "A sinistra",
   "theme-align-right": "A destra",
   "theme-back": "Indietro",
   "theme-blue": "Blu",
   "theme-cancel": "Annulla",
   "theme-create": "Crea un tema…",
   "theme-create-bad": "Nome del tema: lettere, cifre, spazi, - e _ ({most} caratteri al massimo)",
   "theme-create-copying": "Copia del tema…",
   "theme-create-done": "Tema {name} creato a partire da {theme}",
   "theme-create-exists": "Questo nome è già usato da un tema della macchina",
   "theme-create-failed": "Impossibile creare o eliminare il tema (vedere il registro)",
   "theme-create-name": "Nome del nuovo tema (copia di {theme})",
   "theme-create-space": "Spazio insufficiente sulla scheda ({size} MB da copiare)",
   "theme-customize": "Personalizzare il tema",
   "theme-delete": "Elimina un tema",
   "theme-delete-done": "Tema {name} eliminato",
   "theme-delete-explain": "I suoi file (menu, colori, immagini, suoni, video) saranno cancellati dalla macchina",
   "theme-delete-none": "Nessun tema da eliminare (il tema in uso resta)",
   "theme-delete-question": "Eliminare il tema {name}?",
   "theme-export": "Esportare il tema",
   "theme-export-home": "Sulla macchina (Cartella personale > Exports)",
   "theme-export-media": "Includere i video e i suoni del tema ({size} MB)?",
   "theme-export-media-explain": "No: un file molto più leggero (colori, menu, immagini e font)",
   "theme-export-none": "Questo tema non ha una cartella da esportare",
   "theme-export-readonly": "Impossibile scrivere in questa cartella",
   "theme-export-running": "Un'esportazione è già in corso",
   "theme-export-started": "Esportazione del tema in background, verso:",
   "theme-export-to-folder": "In una cartella o una chiavetta USB",
   "theme-export-to-raspyhub": "Su RaspyHub",
   "theme-export-where": "Esportare il tema: dove?",
   "theme-export-where-hint": "Aprite la cartella voluta (una chiavetta USB…), poi « Scegliere questa cartella »",
   "theme-fine": "Regolazione fine",
   "theme-green": "Verde",
   "theme-group-games": "Giochi",
   "theme-group-general": "Generale",
   "theme-group-menus": "Menu",
   "theme-help": "Clic o frecce: un'etichetta · Clic o Invio: cambiare il colore · Esc: i pannelli (*: colore scelto)",
   "theme-import": "Importare un tema",
   "theme-import-copying": "Copia del tema…",
   "theme-import-exists": "Il tema {theme} esiste già. Sostituirlo?",
   "theme-import-exists-explain": "Sì: il vecchio viene conservato · No: il nuovo prende un altro nome",
   "theme-import-failed": "Importazione non riuscita (vedi il log)",
   "theme-import-folder": "Importare una cartella",
   "theme-import-hint": "Un file .zip, o una cartella aperta poi « Scegliere questa cartella »",
   "theme-import-not-theme": "Non è un tema: nessun file Colorset.cfg",
   "theme-import-raspyhub": "Scaricare da RaspyHub",
   "theme-import-reading": "Lettura del tema…",
   "theme-import-use": "Tema {theme} importato. Usarlo ora?",
   "theme-import-zip": "Importare una cartella compressa (.zip)",
   "theme-keyboard-mouse": "Manopola o frecce: scegliere - Convalida: aprire o cambiare - Pressione lunga o Esc: indietro",
   "theme-new-installed": "Nuovo tema {theme} installato",
   "theme-new-where": "Per usarlo: Parametri > Modifica schermi > Tema",
   "theme-none": "Nessuno",
   "theme-offer-done": "Tema {theme} aggiornato",
   "theme-offer-explain": "Sì: il vecchio tema viene conservato, le vostre modifiche (menu, colori) non vengono riprese. No: la troverete più tardi in Importare un tema.",
   "theme-offer-question": "È disponibile una nuova versione del tema {theme} ({size} MB). Scaricarla?",
   "theme-offer-title": "Nuovo tema",
   "theme-origin": "Colore del tema",
   "theme-origin-value": "Valore del tema",
   "theme-plate-bob27": "Bob's 27",
   "theme-plate-borders": "Bordi e arrotondamenti",
   "theme-plate-description": "Descrizione di un gioco",
   "theme-plate-fighters": "Fighters / Punch-Out",
   "theme-plate-game": "Schermata di gioco",
   "theme-plate-games": "Colori usati da alcuni giochi",
   "theme-plate-journey": "Scelta della partita (percorso)",
   "theme-plate-menus": "Schermata principale",
   "theme-plate-messages": "Messaggi",
   "theme-plate-players": "Colori dei giocatori",
   "theme-plate-settings": "Elenchi di impostazioni e messaggi di stato",
   "theme-plate-shortcuts": "Scorciatoie e allineamento dei testi",
   "theme-plate-tiles": "Tessere dei giocatori",
   "theme-position-bottom": "Margine inferiore",
   "theme-position-left": "Margine sinistro",
   "theme-position-right": "Margine destro",
   "theme-position-set": "Definire la posizione…",
   "theme-position-title": "Posizione del testo nel suo spazio",
   "theme-position-top": "Margine superiore",
   "theme-red": "Rosso",
   "theme-round-max": "Massimo (pillola)",
   "theme-save-question": "Salvare il tema?",
   "theme-shortcut-keys": "Tasti F1, F2…",
   "theme-shortcut-none": "Nessuna scorciatoia",
   "theme-tile-auto": "Auto",
   "theme-tile-name-bottom": "Sotto l'avatar",
   "theme-tile-name-hidden": "Nascosto",
   "theme-tile-name-top": "Sopra l'avatar",
   "theme-tile-remove-bottom-left": "In basso a sinistra",
   "theme-tile-remove-bottom-right": "In basso a destra",
   "theme-tile-remove-free": "Posizione libera",
   "theme-tile-remove-top-left": "In alto a sinistra",
   "theme-tile-remove-top-right": "In alto a destra",
   "theme-tile-round": "Cerchio perfetto",
   "theme-tile-round-place": "Posizione del cerchio",
   "theme-transparent": "Trasparente",
   "theme-valign-bottom": "In basso",
   "theme-valign-top": "In alto",
   "theme-value": "Valore…",
   "trophees": "Trofei e progressi",
   "up": "Su",
   "usb-pads": "Configurazione pulsanti, manopole e gamepad USB",
   "voice": "Comandi vocali",
   "yes": "Sì"
  },
  "nl": {
   "Batard-name": "Bastaard",
   "Bermuda_Triangle-name": "Bermudadriehoek",
   "Big6-name": "Big 6",
   "Bob27-name": "Bob '27",
   "By_Fives-name": "By 5",
   "Chti_501-name": "Ch'ti 501",
   "Ho_One-name": "'01",
   "add-favorite": "Aan favorieten toevoegen",
   "animated-background": "Geanimeerde achtergrond",
   "animated-background-auto": "Automatisch ({rate} beelden/s op deze Pi)",
   "animated-background-auto-short": "Auto ({rate}/s)",
   "animated-background-auto-still": "Automatisch (stilstaand beeld op deze Pi)",
   "animated-background-auto-still-short": "Auto (stilstaand)",
   "animated-background-choose": "Geanimeerde achtergrond: video of geanimeerde GIF, effect, getekende achtergrond",
   "animated-background-choose-video": "Video of geanimeerde GIF van de achtergrond",
   "animated-background-copying": "Video wordt gekopieerd…",
   "animated-background-cut": "(de eerste {seconds} seconden van de video)",
   "animated-background-effect": "Getekend effect",
   "animated-background-effect-amount": "Hoeveelheid",
   "animated-background-effect-color": "Kleur van het effect",
   "animated-background-effect-speed": "Snelheid",
   "animated-background-fps": "{rate} beelden/s",
   "animated-background-help": "De geanimeerde achtergrond vervangt de achtergrond van het thema op de schermen vóór de spellen (de video: niet op schermen met een eigen achtergrond; het getekende effect: op alle, over hun achtergrond). De video wordt één keer op de achtergrond voorbereid, gepauzeerd tijdens de spellen. Beeldsnelheid: stel die af op uw kast; te veel beelden per seconde kan hem laten haperen.",
   "animated-background-hint": "Bevestigen: de regel wijzigen (het voorbeeld volgt) · Opslaan om te bewaren",
   "animated-background-none": "Geen",
   "animated-background-none-all": "Geen geanimeerde achtergrond",
   "animated-background-preparing": "Video wordt voorbereid: {percent} % (intussen: een stilstaand beeld)",
   "animated-background-rate": "Beeldsnelheid",
   "animated-background-ready": "Klaar: {frames} beelden, {seconds} s in een lus",
   "animated-background-saved": "Geanimeerde achtergrond opgeslagen",
   "animated-background-scene": "Geanimeerde achtergrond",
   "animated-background-scene-color": "Kleur van de achtergrond",
   "animated-background-scenes": "Geanimeerde achtergronden",
   "animated-background-scenes-hint": "Getekend door de kast, zonder video: elk afgespeeld in het voorbeeld",
   "animated-background-state-failed": "Onleesbare video (zie logs/raspydarts.log): in plaats daarvan een stilstaand beeld",
   "animated-background-state-none": "Geen video: de achtergrond van het thema",
   "animated-background-state-preparing": "Video wordt voorbereid…",
   "animated-background-state-still": "Een stilstaand beeld uit de video",
   "animated-background-still": "Stilstaand beeld",
   "animated-background-type": "Soort achtergrond",
   "animated-background-video": "Media",
   "animated-background-video-none": "Te kiezen…",
   "animated-effect-amount-few": "Weinig",
   "animated-effect-amount-many": "Veel",
   "animated-effect-amount-normal": "Normaal",
   "animated-effect-bubbles": "Bellen",
   "animated-effect-color-auto": "Oorspronkelijke kleuren",
   "animated-effect-color-blue": "Blauw",
   "animated-effect-color-green": "Groen",
   "animated-effect-color-orange": "Oranje",
   "animated-effect-color-purple": "Paars",
   "animated-effect-color-red": "Rood",
   "animated-effect-color-theme": "Kleur van het thema",
   "animated-effect-color-white": "Wit",
   "animated-effect-color-yellow": "Geel",
   "animated-effect-confetti": "Confetti",
   "animated-effect-darts": "Darts",
   "animated-effect-fireflies": "Vuurvliegjes",
   "animated-effect-hint": "Links / rechts: waarde wijzigen · Bevestigen: de lijst · Opslaan om te bewaren",
   "animated-effect-leaves": "Herfstbladeren",
   "animated-effect-none": "Geen",
   "animated-effect-rain": "Regen",
   "animated-effect-snow": "Sneeuw",
   "animated-effect-sparks": "Vonken",
   "animated-effect-speed-fast": "Snel",
   "animated-effect-speed-normal": "Normaal",
   "animated-effect-speed-slow": "Langzaam",
   "animated-effect-twinkles": "Fonkelingen",
   "animated-scene-dartboard": "Verlicht dartbord",
   "animated-scene-fireworks": "Vuurwerk",
   "animated-scene-logo-bounce": "Stuiterend logo",
   "animated-scene-logo-spin": "Draaiend logo",
   "animated-scene-night-sky": "Sterrenhemel",
   "animated-scene-none": "Geen",
   "animated-scene-shapes": "Geometrische vormen",
   "animated-scene-soft-lights": "Zachte lichtjes",
   "animated-scene-starfield": "Reis door de sterren",
   "animated-type-effect": "Getekend effect",
   "animated-type-help-effect": "Deeltjes over de achtergrond van elk menu (zijn afbeelding of die van het thema)",
   "animated-type-help-none": "De achtergrond van het thema, zonder animatie",
   "animated-type-help-scene": "Een achtergrond getekend door de kast (logo, sterren, vormen), zonder video",
   "animated-type-help-scene-effect": "De achtergrond getekend door de kast, met de deeltjes erover",
   "animated-type-help-video": "Een video (MP4, WebM…) of een geanimeerde GIF, één keer op de achtergrond voorbereid",
   "animated-type-none": "Geen",
   "animated-type-scene": "Getekende geanimeerde achtergrond",
   "animated-type-scene-effect": "Geanimeerde achtergrond + effect",
   "animated-type-video": "Video of geanimeerde GIF",
   "animations": "Led-animaties",
   "autodarts": "Autodarts",
   "back": "Terug",
   "back-to-desktop": "Terug naar bureaublad",
   "backups": "Back-upbeheer",
   "btn_update": "Controleren op updates",
   "button-leds": "Knop-leds",
   "cat-classic": "Klassiekers",
   "cat-classic-desc": "De bekende darts-spellen: 501, Cricket, Killer…",
   "cat-favorites": "Mijn favorieten",
   "cat-favorites-desc": "Uw favoriete spellen, met hun opgeslagen instellingen",
   "cat-fun": "Fun",
   "cat-fun-desc": "Gezelschaps- en feestspellen, gespeeld op het dartbord",
   "cat-sport": "Sport",
   "cat-sport-desc": "Voetbal, golf, bowling… gespeeld met pijlen",
   "choice-editor-cards": "Kaartenzone",
   "choice-editor-columns-games": "Spellen per rij",
   "choice-editor-columns-options": "Optiekolommen",
   "choice-editor-game-card": "Spelkaart",
   "choice-editor-game-title": "Speltitel",
   "choice-editor-games": "Spellenzone",
   "choice-editor-note": "Vervaagde spellen",
   "choice-editor-option-card": "Optiebeschrijving",
   "choice-editor-options": "Optiezone",
   "choice-editor-portrait": "instellingen voor staande stand",
   "choice-editor-reset-all": "Alles terugzetten",
   "choice-editor-reset-one": "Terugzetten",
   "choice-editor-show-game-card": "Spelkaart",
   "choice-editor-show-option-card": "Optiebeschrijving",
   "choose-game": "Dit spel kiezen",
   "chtimiss": "ChtiMISS",
   "coins": "Muntinworp",
   "competition": "Competitie",
   "continue": "Doorgaan",
   "customization": "Spelinstellingen",
   "dmd-backup-menu": "Back-ups",
   "dmd-bestwin": "Moge de beste winnen!",
   "dmd-game-choice": "Spelkeuze",
   "dmd-game-classic": "Klassieke spellen",
   "dmd-game-favorites": "Favoriete spellen",
   "dmd-game-fun": "Fun spellen",
   "dmd-game-sport": "Sportspellen",
   "dmd-gif": "GIF van de worpen",
   "dmd-gif-N": "Nee",
   "dmd-gif-O": "Ja",
   "dmd-gif-short-N": "zonder GIF",
   "dmd-gif-short-O": "met GIF",
   "dmd-inherit-general": "Zoals voor alle spellen",
   "dmd-inherit-type": "Zoals het type",
   "dmd-my-players": "Mijn spelers",
   "dmd-player-bank": "Spelersbank",
   "dmd-player-choice": "Spelerskeuze",
   "dmd-player-favorites": "Favoriete spelers",
   "dmd-score": "Weergave van de score",
   "dmd-score-by-game": "Per type en per spel",
   "dmd-score-general": "Voor alle spellen",
   "dmd-score-try": "Weergave van de score proberen",
   "dmd-score-trying": "Test naar het display gestuurd",
   "dmd-score-whole-classic": "Alle klassieke spellen",
   "dmd-score-whole-fun": "Alle fun-spellen",
   "dmd-score-whole-sport": "Alle sportspellen",
   "dmd-server-favorites": "Favoriete servers",
   "dmd-style": "Stijl van de score",
   "dmd-style-camera": "Grote camera",
   "dmd-style-cards": "De kaarten",
   "dmd-style-classic": "Klassiek",
   "dmd-style-drum": "De trommel",
   "dmd-style-duck": "Eendenjacht",
   "dmd-style-ducks": "Eendjes schieten",
   "dmd-style-help-camera": "Zoals Modern, met een groot camerabeeld: de camera zoekt en filmt het geraakte segment van dichtbij. Het scorebord staat rechts.",
   "dmd-style-help-cards": "Speelkaarten tonen het segment (één kaart per vermenigvuldiger), daarna een grote kaart; een kaart draait om op \"MISS\".",
   "dmd-style-help-classic": "De gewone weergave van de drie pijlen, zonder achtergrond tijdens het spel.",
   "dmd-style-help-drum": "Een stok slaat één keer per vermenigvuldiger op de trommel en het vel licht op; bij een misser raakt hij de rand.",
   "dmd-style-help-duck": "Een jachthond komt uit het gras met het geraakte segment en lacht om een misser. Tijdens het spel achtergrond: nachtelijke hemel, bomen en gras.",
   "dmd-style-help-ducks": "Dezelfde kraam, met gele eendjes die omkiepen als ze geraakt worden; bij een misser scheurt het gordijn.",
   "dmd-style-help-modern": "Een camera filmt het bord: zoom op het geraakte segment, het bord ontploft bij een misser. Tijdens het spel achtergrond: bakstenen muur en bord.",
   "dmd-style-help-pipes": "Een kermiskraam: pijpjes spatten uiteen (één per vermenigvuldiger, een salvo voor de bull); bij een misser scheurt het gordijn.",
   "dmd-style-help-random": "Aan het begin van elk spel wordt willekeurig een geanimeerde stijl gekozen, voor afwisseling. Spellen met een eigen stijl (Balltrap) houden die.",
   "dmd-style-help-ringboy": "Dezelfde boksring, met een ringboy die het segment toont; spots en confetti voor de bull, bij een misser wordt de handdoek gegooid en joelt het publiek. Een nieuwe ringboy voor elke speler.",
   "dmd-style-help-ringgirl": "Een boksring bij nacht: een ringgirl komt op met een bord waarop het segment staat, daarna verschijnt het groot; spots en confetti voor de bull, bij een misser wordt de handdoek gegooid en joelt het publiek. Een nieuw ringgirl voor elke speler.",
   "dmd-style-help-shuriken": "Shurikens blijven in planken steken (één per vermenigvuldiger, kunais voor de bull); bij een misser stuiteren ze terug.",
   "dmd-style-help-skater": "Een skater spuit het segment op een bakstenen muur; bij een misser struikelt hij over een steen.",
   "dmd-style-help-wave": "Een golf in Japanse prentstijl trekt zich terug en toont het segment; bij een misser ontploft de zon. Tijdens het spel: wolken en kersenbloesem.",
   "dmd-style-modern": "Modern",
   "dmd-style-pipes": "Pijpjes schieten",
   "dmd-style-random": "Willekeurig per spel",
   "dmd-style-ringboy": "Ringboy",
   "dmd-style-ringgirl": "Ringgirl",
   "dmd-style-shuriken": "De shuriken",
   "dmd-style-skater": "De skater",
   "dmd-style-wave": "De golf",
   "dmd-version-needed": "Modern en Eendenjacht: Raspy2DMD 1.6.2.3 of nieuwer",
   "dmd-version-needed-1624": "Deze stijl: Raspy2DMD 1.6.2.4 of nieuwer",
   "dmd-version-old": "Modern en Eendenjacht: Raspy2DMD 1.6.2.3 of nieuwer (geïnstalleerd: {}); de score blijft Klassiek",
   "dmd-version-old-1624": "Deze stijl: Raspy2DMD 1.6.2.4 of nieuwer (geïnstalleerd: {}); in plaats daarvan Modern",
   "dmd-wait": "Wachten tijdens het spel",
   "dmd-wait-N": "Scène van de stijl",
   "dmd-wait-O": "Gewone animatie",
   "down": "Omlaag",
   "edit-screens": "Schermen bewerken",
   "editor-background": "Achtergrond",
   "editor-background-all": "Deze achtergrond op alle schermen toepassen",
   "editor-background-animated": "Geanimeerde achtergrond",
   "editor-background-image": "Afbeelding",
   "editor-background-theme": "Van het thema",
   "editor-background-this": "Alleen voor dit scherm",
   "editor-delete-button": "De knop ‘{name}’ verwijderen?",
   "editor-delete-shown": "‘{name}’ niet meer op dit scherm tonen?",
   "editor-image-default": "Standaard",
   "editor-name": "Naam",
   "editor-screen-categories": "Speltype",
   "editor-screen-games": "Spelkeuze",
   "editor-screen-options": "Spelopties",
   "editor-screen-players": "Spelerskeuze",
   "exhibition": "Tentoonstellingsmodus",
   "exit": "Afsluiten",
   "favorite": "Favoriet",
   "favorite-add-game": "Toevoegen aan favorieten",
   "favorite-add-options": "Nieuwe favoriet met opties",
   "favorite-add-plain": "Nieuwe favoriet zonder opties",
   "favorite-added": "Toegevoegd aan je favorieten",
   "favorite-already": "Staat al in je favorieten met deze instellingen",
   "favorite-ask": "Kiezen bij opstarten",
   "favorite-choose": "Kiezen uit de spelerslijst",
   "favorite-count": "Aantal spelers van de favoriet",
   "favorite-define-options": "opties instellen?",
   "favorite-edit-options": "Opties bewerken",
   "favorite-edit-players": "Spelers bewerken",
   "favorite-empty": "leeg",
   "favorite-exists": "Deze favoriet bestaat al",
   "favorite-generic": "Speler 1, Speler 2…",
   "favorite-last": "Laatst gekozen spelers",
   "favorite-no-options": "Zonder opties: deze worden bij elke start gekozen",
   "favorite-not-saved": "Favoriet kon niet worden opgeslagen",
   "favorite-numbered": "Ook opslaan als genummerde favoriet?",
   "favorite-numbered-remove": "Deze favoriet verwijderen",
   "favorite-numbered-sub": "Favoriet 1 t/m 9: verschijnt alleen in het hoofdmenu als het menubestand er een knop voor heeft (favorite:fav1…)",
   "favorite-options-legend": "Opt.: ingestelde opties, zonder optiesscherm",
   "favorite-options-mark": "Opt.",
   "favorite-options-title": "Opties van favoriet",
   "favorite-pick-sub": "Uit Mijn spelers",
   "favorite-place-button": "Ook op een knop in het hoofdmenu plaatsen?",
   "favorite-player": "Speler",
   "favorite-players": "Spelers van de favoriet",
   "favorite-players-sub": "Met welke spelers starten?",
   "favorite-remove": "Verwijderen uit favorieten",
   "favorite-removed": "Favoriet {number} verwijderd",
   "favorite-replace": "Favoriet vervangen",
   "favorite-save": "Opslaan",
   "favorite-save-sub": "Kies het nummer (een al opgeslagen favoriet wordt pas na bevestiging vervangen)",
   "favorite-saved": "Favoriet {number} opgeslagen",
   "favorite-to-button": "Plaatsen op een knop in het hoofdmenu",
   "favorite-too-few": "Er ontbreken spelers. Doorgaan?",
   "favorite-too-many": "Overtollige spelers worden verwijderd. Doorgaan?",
   "favorite-with-options": "met opties",
   "favorite-without-options": "zonder opties",
   "favorites-games": "Favoriete spellen",
   "favorites-players": "Favoriete spelers",
   "favorites-servers": "Favoriete servers",
   "gallery": "Galerij",
   "game": "Spel",
   "game-cat": "Spelcategorie",
   "game-cat-help": "Tik op een kaart, of mik op 20, 3, 11, 6 om te bewegen en op de bull om te bevestigen",
   "game-list": "Spelkeuze",
   "game-list-help": "Tik op een spel om de regels te lezen, of mik op 20, 3, 11, 6 om te bewegen en op de bull om te bevestigen",
   "game-not-playable": "Niet speelbaar met {count} spelers",
   "game-options": "Spelopties",
   "game-options-help": "Tik op een optie om ze te wijzigen, of mik op 20, 3, 11, 6 om te bewegen en op de bull om te bevestigen",
   "game-playable": "Speelbaar met {count} spelers",
   "game-players-only": "alleen {count} spelers",
   "game-players-pairs": "(in paren)",
   "game-players-range": "Voor: {low} tot {high} spelers",
   "game-players-short": "{low} tot {high} spelers",
   "game-rule": "De regels",
   "game-rule-full": "De spelregels",
   "game-type": "Spel",
   "game-type-local": "Lokaal spel",
   "game-type-manual": "Netwerkspel aanmaken",
   "game-type-master": "Deelnemen aan netwerkspel",
   "game-type-menu": "Raspydarts",
   "games-count": "{count} spellen",
   "games-count-one": "{count} spel",
   "granboard": "Bluetooth-bord",
   "journey-decor-game": "Afbeelding van het spel",
   "journey-decor-image": "Gekozen afbeelding",
   "journey-decor-none": "Geen",
   "journey-decor-theme": "Achtergrond van het thema",
   "journey-editor-decor-image": "Decorafbeelding",
   "journey-editor-game": "Het gekozen spel",
   "journey-editor-panel-description": "Beschrijving",
   "journey-editor-panel-earlier": "Eén plaats naar voren",
   "journey-editor-panel-hidden": "verborgen",
   "journey-editor-panel-image": "Afbeelding van het paneel",
   "journey-editor-panel-later": "Eén plaats naar achteren",
   "journey-editor-panel-logo": "Logo",
   "journey-editor-panel-shown": "getoond",
   "journey-editor-panel-visible": "Getoond",
   "journey-editor-panels": "Panelen van de speltypes",
   "journey-editor-panels-edit": "Panelen wijzigen",
   "journey-editor-players-always": "Spelerskeuze (weergaven Kaarten en Logo's)",
   "journey-editor-row": "Rij met spellen",
   "journey-editor-rule": "Spelregels",
   "journey-editor-screen-players": "Wie speelt er? (parcours)",
   "journey-editor-title": "Schermtitel",
   "journey-editor-veil": "Sterkte van de sluier",
   "journey-favorite": "Als favoriet",
   "journey-favorite-direct": "Het spel start meteen: geen optiescherm",
   "journey-from-favorite": "Van de favoriet",
   "journey-layout-cards": "Kaarten",
   "journey-layout-cards-long": "Kaarten (modern en soberder)",
   "journey-layout-journey": "Parcours",
   "journey-layout-journey-long": "Parcours (modern, met de kolom van de stappen)",
   "journey-layout-tiles": "Logo's",
   "journey-layout-tiles-long": "Logo's (zoals vroeger: speltype als logo's, spelkeuze en opties als kaarten)",
   "journey-more-options": "{count} opties meer",
   "journey-more-options-one": "1 optie meer",
   "journey-more-rule": "+ {count} regels meer",
   "journey-more-rule-one": "+ 1 regel meer",
   "journey-options": "Laatste instellingen",
   "journey-player-one": "1 speler",
   "journey-players": "{count} spelers",
   "journey-room": "Welke kamer?",
   "journey-setting-column": "Kolom met stappen",
   "journey-setting-decor": "Decor",
   "journey-setting-layout": "Weergave",
   "journey-step": "Stap {number}",
   "journey-type": "Welk speltype?",
   "journey-values": "Waarden",
   "journey-who": "Wie speelt er?",
   "keep-settings": "Deze instellingen opslaan",
   "launch-game": "Spel starten",
   "left": "Resterend",
   "leisure": "Recreatie",
   "miscellaneous": "Diversen (Favorieten, instellingen,...)",
   "mode": "Modus",
   "more-games-below": "nog {count} spellen lager",
   "more-games-below-one": "nog 1 spel verderop",
   "more-options-below": "nog {count} opties lager",
   "more-options-below-one": "nog 1 optie verderop",
   "music-player": "MP3-speler",
   "music-source": "Bron van de nummers",
   "my-players": "Mijn spelers",
   "no": "Nee",
   "online-accept": "Accepteren",
   "online-change-account": "Van account veranderen",
   "online-change-server": "Van server veranderen",
   "online-chat": "Spelers en chat",
   "online-create": "Spel aanmaken",
   "online-invite": "Uitnodigen",
   "online-logout": "Afmelden",
   "online-quick": "Snelle antwoorden",
   "online-refuse": "Weigeren",
   "online-settings": "Instellingen online spelen",
   "online-title": "Netwerkspel",
   "online-write": "Schrijven",
   "option-advice": "Aanbevolen: {advice}",
   "option-heading": "Optie",
   "option-no-help": "Nog geen uitleg voor deze optie: de volledige regels beschrijven haar.",
   "option-values": "Waarden: {values}",
   "options-count": "{count} opties",
   "pale-games": "De vervaagde spellen zijn niet speelbaar met {count} ({game}: {players})",
   "parameters": "Parameters",
   "players-add-player": "Speler toevoegen",
   "players-add-robot": "Robot toevoegen",
   "players-chip": "{count} spelers",
   "players-editor-image-add-player": "Afbeelding van « Speler toevoegen »",
   "players-editor-image-add-robot": "Afbeelding van « Robot toevoegen »",
   "players-editor-image-remove": "Afbeelding van de verwijderknop",
   "players-editor-reset-one": "Terug op zijn plaats",
   "players-editor-tiles": "Zone van de tegels",
   "players-names": "Spelerskeuze",
   "players-names-subtitle": "Druk op + om toe te voegen, - om te verwijderen, / voor computerspeler, * voor spelerkleur, <Tab> om te schudden",
   "players-tiles-subtitle": "Kies een tegel om de speler te wijzigen, + om toe te voegen, - om te verwijderen, * voor de kleur",
   "raspy2dmd": "DMD-display (Raspy2DMD)",
   "realy-stop": "Weet u zeker dat u wilt afsluiten?",
   "remove-favorite": "Uit favorieten verwijderen",
   "reset": "Resetten",
   "restart": "Opnieuw spelen",
   "right": "Rechts",
   "robot-level-3": "Robot Gevorderd",
   "robot-name": "Robot",
   "rule-on-phone": "De volledige regels op je telefoon:",
   "save": "Opslaan",
   "screens-background": "Achtergrond van de schermen",
   "screens-background-replace": "Deze schermen hebben een eigen achtergrond: {screens}. Ze krijgen deze. Doorgaan?",
   "sets": "Sets",
   "setup": "Hardware-instellingen",
   "setup-buttons": "Knoppen- en toys-instellingen",
   "setup-cam": "Camerainstellingen",
   "setup-card": "Kaart en uitlezen van de pijlen",
   "setup-couleurs-segments": "Instellingen originele segmentkleur",
   "setup-leds": "Led-toewijzing",
   "setup-pinsleds": "Led-instellingen",
   "setup-target-leds": "LED van het bord",
   "shake": "Schudden",
   "step-game": "Spel",
   "step-options": "Opties",
   "step-play": "Spelen",
   "step-players": "Spelers",
   "step-type": "Speltype",
   "tab-camera": "Camera",
   "tab-devices": "Apparaten",
   "tab-leds": "LED",
   "tab-target": "Bord",
   "tab-tests": "Tests",
   "test-buttons": "Knoppentest",
   "test-target": "Bordtest",
   "test-toys": "Toystest",
   "theme-align-center": "Midden",
   "theme-align-left": "Links",
   "theme-align-right": "Rechts",
   "theme-back": "Terug",
   "theme-blue": "Blauw",
   "theme-cancel": "Annuleren",
   "theme-create": "Thema maken…",
   "theme-create-bad": "Themanaam: letters, cijfers, spaties, - en _ (hoogstens {most} tekens)",
   "theme-create-copying": "Thema wordt gekopieerd…",
   "theme-create-done": "Thema {name} gemaakt op basis van {theme}",
   "theme-create-exists": "Deze naam wordt al gebruikt door een thema van de kast",
   "theme-create-failed": "Het thema kon niet worden gemaakt of verwijderd (zie het logboek)",
   "theme-create-name": "Naam van het nieuwe thema (kopie van {theme})",
   "theme-create-space": "Niet genoeg ruimte op de kaart ({size} MB te kopiëren)",
   "theme-customize": "Thema aanpassen",
   "theme-delete": "Thema verwijderen",
   "theme-delete-done": "Thema {name} verwijderd",
   "theme-delete-explain": "De bestanden (menu's, kleuren, afbeeldingen, geluiden, video's) worden van de kast gewist",
   "theme-delete-none": "Geen thema om te verwijderen (het gebruikte thema blijft)",
   "theme-delete-question": "Het thema {name} verwijderen?",
   "theme-export": "Thema exporteren",
   "theme-export-home": "Op de kast (Persoonlijke map > Exports)",
   "theme-export-media": "Video's en geluiden van het thema meenemen ({size} MB)?",
   "theme-export-media-explain": "Nee: een veel lichter bestand (kleuren, menu's, afbeeldingen en lettertype)",
   "theme-export-none": "Dit thema heeft geen map om te exporteren",
   "theme-export-readonly": "Kan niet in deze map schrijven",
   "theme-export-running": "Er loopt al een export",
   "theme-export-started": "Thema wordt op de achtergrond geëxporteerd, naar:",
   "theme-export-to-folder": "Naar een map of een USB-stick",
   "theme-export-to-raspyhub": "Naar RaspyHub",
   "theme-export-where": "Thema exporteren: waar?",
   "theme-export-where-hint": "Open de gewenste map (een USB-stick…), dan « Deze map kiezen »",
   "theme-fine": "Fijnafstelling",
   "theme-green": "Groen",
   "theme-group-games": "Spellen",
   "theme-group-general": "Algemeen",
   "theme-group-menus": "Menu's",
   "theme-help": "Klik of pijlen: een label · Klik of Enter: kleur wijzigen · Esc: de panelen (*: gekozen kleur)",
   "theme-import": "Thema importeren",
   "theme-import-copying": "Thema wordt gekopieerd…",
   "theme-import-exists": "Thema {theme} bestaat al. Vervangen?",
   "theme-import-exists-explain": "Ja: het oude wordt bewaard · Nee: het nieuwe krijgt een andere naam",
   "theme-import-failed": "Importeren mislukt (zie het logboek)",
   "theme-import-folder": "Map importeren",
   "theme-import-hint": "Een .zip-bestand, of een geopende map en dan « Deze map kiezen »",
   "theme-import-not-theme": "Geen thema: geen bestand Colorset.cfg",
   "theme-import-raspyhub": "Downloaden van RaspyHub",
   "theme-import-reading": "Thema wordt gelezen…",
   "theme-import-use": "Thema {theme} geïmporteerd. Nu gebruiken?",
   "theme-import-zip": "Gezipte map importeren (.zip)",
   "theme-keyboard-mouse": "Draaiknop of pijlen: kiezen - Bevestigen: openen of wijzigen - Lang drukken of Esc: terug",
   "theme-new-installed": "Nieuw thema {theme} geïnstalleerd",
   "theme-new-where": "Om het te gebruiken: Parameters > Schermen bewerken > Thema",
   "theme-none": "Geen",
   "theme-offer-done": "Thema {theme} bijgewerkt",
   "theme-offer-explain": "Ja: het oude thema wordt bewaard, uw wijzigingen (menu's, kleuren) worden niet overgenomen. Nee: u vindt ze later bij Thema importeren.",
   "theme-offer-question": "Er is een nieuwe versie van het thema {theme} ({size} MB). Downloaden?",
   "theme-offer-title": "Nieuw thema",
   "theme-origin": "Kleur van het thema",
   "theme-origin-value": "Waarde van het thema",
   "theme-plate-bob27": "Bob's 27",
   "theme-plate-borders": "Randen en afrondingen",
   "theme-plate-description": "Beschrijving van een spel",
   "theme-plate-fighters": "Fighters / Punch-Out",
   "theme-plate-game": "Spelscherm",
   "theme-plate-games": "Kleuren die sommige spellen gebruiken",
   "theme-plate-journey": "Spelkeuze (parcours)",
   "theme-plate-menus": "Hoofdscherm",
   "theme-plate-messages": "Berichten",
   "theme-plate-players": "Kleuren van de spelers",
   "theme-plate-settings": "Instellingslijsten en statusberichten",
   "theme-plate-shortcuts": "Sneltoetsen en uitlijning van de teksten",
   "theme-plate-tiles": "Spelertegels",
   "theme-position-bottom": "Marge onder",
   "theme-position-left": "Marge links",
   "theme-position-right": "Marge rechts",
   "theme-position-set": "Positie instellen…",
   "theme-position-title": "Positie van de tekst in zijn vak",
   "theme-position-top": "Marge boven",
   "theme-red": "Rood",
   "theme-round-max": "Maximaal (pil)",
   "theme-save-question": "Thema opslaan?",
   "theme-shortcut-keys": "Toetsen F1, F2…",
   "theme-shortcut-none": "Geen sneltoets",
   "theme-tile-auto": "Auto",
   "theme-tile-name-bottom": "Onder de avatar",
   "theme-tile-name-hidden": "Verborgen",
   "theme-tile-name-top": "Boven de avatar",
   "theme-tile-remove-bottom-left": "Linksonder",
   "theme-tile-remove-bottom-right": "Rechtsonder",
   "theme-tile-remove-free": "Vrije positie",
   "theme-tile-remove-top-left": "Linksboven",
   "theme-tile-remove-top-right": "Rechtsboven",
   "theme-tile-round": "Perfecte cirkel",
   "theme-tile-round-place": "Positie van de cirkel",
   "theme-transparent": "Transparant",
   "theme-valign-bottom": "Onder",
   "theme-valign-top": "Boven",
   "theme-value": "Waarde…",
   "trophees": "Trofeeën en voortgang",
   "up": "Omhoog",
   "usb-pads": "Instellingen USB-knoppen, draaiknoppen en gamepads",
   "voice": "Spraakbesturing",
   "yes": "Ja"
  }
 },
 "styleDefaults": {
  "shape": "rounded",
  "radius": 0.25,
  "background": {
   "color": "menu-buttons",
   "image": null,
   "fit": "stretch",
   "position": "center",
   "offset": [
    0,
    0
   ],
   "size": [
    1.0,
    1.0
   ],
   "opacity": 1.0,
   "slice": 12
  },
  "border": {
   "width": 0,
   "color": "menu-border"
  },
  "shadow": false,
  "text": {
   "font": null,
   "size": "4.5%",
   "color": "menu-text",
   "align": "center",
   "position": "center",
   "offset": [
    0,
    0
   ],
   "shadow": false,
   "bold": false
  },
  "icon": {
   "position": "left",
   "size": 0.7,
   "fit": "contain"
  },
  "selected": {
   "background": {
    "color": "menu-selected"
   },
   "text": {
    "color": "menu-text-white"
   }
  },
  "disabled": {
   "background": {
    "color": "#808080"
   },
   "text": {
    "color": "#C0C0C0"
   }
  },
  "pressed": {
   "scale": 0.96
  }
 },
 "layoutDefaults": {
  "list": {
   "area": {
    "x": "25%",
    "y": "18%",
    "width": "50%",
    "height": "72%"
   },
   "columns": 1,
   "button_size": {
    "width": 1.0,
    "height": "9%"
   }
  },
  "grid": {
   "area": {
    "x": "10%",
    "y": "18%",
    "width": "80%",
    "height": "72%"
   },
   "columns": 3,
   "button_size": {
    "width": 1.0,
    "height": "9%"
   }
  },
  "cards": {
   "area": {
    "x": "5%",
    "y": "21%",
    "width": "90%",
    "height": "59%"
   },
   "columns": 4,
   "button_size": {
    "width": 1.0,
    "height": "59%"
   }
  },
  "tiles": {
   "area": {
    "x": "10%",
    "y": "18%",
    "width": "80%",
    "height": "72%"
   },
   "columns": 3,
   "button_size": {
    "width": 1.0,
    "height": null
   }
  }
 },
 "gapDefault": {
  "x": "2%",
  "y": "1.5%"
 },
 "themeEditor": {
  "plates": [
   {
    "name": "theme-plate-menus",
    "tags": [
     "menu-header",
     "menu-text",
     "menu-shortcut",
     "menu-border",
     "menu-favorite",
     "menu-inactive",
     "menu-selected",
     "menu-text-white",
     "menu-buttons",
     "menu-text-black"
    ],
    "points": [
     [
      "menu-header",
      0.15,
      0.06
     ],
     [
      "menu-text",
      0.5,
      0.06
     ],
     [
      "menu-shortcut",
      0.24,
      0.23
     ],
     [
      "menu-border",
      0.2,
      0.28
     ],
     [
      "menu-favorite",
      0.55,
      0.71
     ],
     [
      "menu-inactive",
      0.85,
      0.87
     ],
     [
      "menu-selected",
      0.8,
      0.23
     ],
     [
      "menu-text-white",
      0.55,
      0.23
     ],
     [
      "menu-buttons",
      0.85,
      0.39
     ],
     [
      "menu-text-black",
      0.6,
      0.39
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "box",
      "x": 0.0,
      "y": 0.02,
      "w": 1.0,
      "h": 0.08,
      "tag": "menu-header",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Raspydarts",
      "x": 0.0,
      "y": 0.02,
      "w": 1.0,
      "h": 0.08,
      "tag": "menu-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.17,
      "w": 0.7,
      "h": 0.12,
      "tag": "menu-selected",
      "radius": 0.009,
      "border": "menu-border",
      "borderWidth": 0.0045
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.17,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-shortcut",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "F1",
      "x": 0.2,
      "y": 0.17,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Partie simple",
      "x": 0.2967,
      "y": 0.17,
      "w": 0.6033,
      "h": 0.12,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.33,
      "w": 0.7,
      "h": 0.12,
      "tag": "menu-buttons",
      "radius": 0.009
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.33,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-shortcut",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "F2",
      "x": 0.2,
      "y": 0.33,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Partie en réseau",
      "x": 0.2967,
      "y": 0.33,
      "w": 0.6033,
      "h": 0.12,
      "tag": "menu-text-black",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.49,
      "w": 0.7,
      "h": 0.12,
      "tag": "menu-buttons",
      "radius": 0.009
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.49,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-shortcut",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "F3",
      "x": 0.2,
      "y": 0.49,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Divers",
      "x": 0.2967,
      "y": 0.49,
      "w": 0.6033,
      "h": 0.12,
      "tag": "menu-text-black",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.65,
      "w": 0.7,
      "h": 0.12,
      "tag": "menu-buttons",
      "radius": 0.009
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.65,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-shortcut",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "F4",
      "x": 0.2,
      "y": 0.65,
      "w": 0.0967,
      "h": 0.12,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Cricket (favori)",
      "x": 0.2967,
      "y": 0.65,
      "w": 0.6033,
      "h": 0.12,
      "tag": "menu-favorite",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.2,
      "y": 0.81,
      "w": 0.7,
      "h": 0.12,
      "tag": "menu-inactive",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "Revenir sur le bureau",
      "x": 0.2,
      "y": 0.81,
      "w": 0.7,
      "h": 0.12,
      "tag": "menu-text-black",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-settings",
    "tags": [
     "menu-alternate",
     "menu-item-black",
     "menu-item-white",
     "info-model",
     "info-ips",
     "info-version",
     "menu-ok",
     "menu-warning",
     "menu-ko"
    ],
    "points": [
     [
      "menu-alternate",
      0.2,
      0.22
     ],
     [
      "menu-item-black",
      0.12,
      0.62
     ],
     [
      "menu-item-white",
      0.5,
      0.6
     ],
     [
      "info-model",
      0.2,
      0.81
     ],
     [
      "info-ips",
      0.2,
      0.87
     ],
     [
      "info-version",
      0.2,
      0.93
     ],
     [
      "menu-ok",
      0.8,
      0.82
     ],
     [
      "menu-warning",
      0.8,
      0.88
     ],
     [
      "menu-ko",
      0.8,
      0.94
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.12,
      "w": 0.9,
      "h": 0.1,
      "tag": "menu-buttons",
      "radius": 0.009
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.12,
      "w": 0.225,
      "h": 0.1,
      "tag": "menu-alternate",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "Oui",
      "x": 0.05,
      "y": 0.12,
      "w": 0.225,
      "h": 0.1,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Afficher le segment touché",
      "x": 0.275,
      "y": 0.12,
      "w": 0.675,
      "h": 0.1,
      "tag": "menu-text-black",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.26,
      "w": 0.9,
      "h": 0.1,
      "tag": "menu-buttons",
      "radius": 0.009
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.26,
      "w": 0.225,
      "h": 0.1,
      "tag": "menu-alternate",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "20",
      "x": 0.05,
      "y": 0.26,
      "w": 0.225,
      "h": 0.1,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Nombre de tours",
      "x": 0.275,
      "y": 0.26,
      "w": 0.675,
      "h": 0.1,
      "tag": "menu-text-black",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.4,
      "w": 0.9,
      "h": 0.1,
      "tag": "menu-buttons",
      "radius": 0.009
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.4,
      "w": 0.225,
      "h": 0.1,
      "tag": "menu-alternate",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "Non",
      "x": 0.05,
      "y": 0.4,
      "w": 0.225,
      "h": 0.1,
      "tag": "menu-text-white",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Mode compétition",
      "x": 0.275,
      "y": 0.4,
      "w": 0.675,
      "h": 0.1,
      "tag": "menu-text-black",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.05,
      "y": 0.52,
      "w": 0.55,
      "h": 0.22,
      "tag": "menu-item-black",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "Nouveautés…",
      "x": 0.05,
      "y": 0.52,
      "w": 0.55,
      "h": 0.22,
      "tag": "menu-item-white",
      "size": 0.3,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Pi 3 Model B Plus",
      "x": 0.05,
      "y": 0.79,
      "w": 0.4,
      "h": 0.055,
      "tag": "info-model",
      "size": 0.8,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "192.168.1.20",
      "x": 0.05,
      "y": 0.855,
      "w": 0.4,
      "h": 0.055,
      "tag": "info-ips",
      "size": 0.8,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "V4.6.9",
      "x": 0.05,
      "y": 0.92,
      "w": 0.4,
      "h": 0.055,
      "tag": "info-version",
      "size": 0.8,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.62,
      "y": 0.79,
      "w": 0.36,
      "h": 0.055,
      "tag": "menu-ok",
      "radius": 0.0045
     },
     {
      "op": "text",
      "text": "Enregistré",
      "x": 0.62,
      "y": 0.79,
      "w": 0.36,
      "h": 0.055,
      "tag": "menu-text-white",
      "size": 0.7,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.62,
      "y": 0.855,
      "w": 0.36,
      "h": 0.055,
      "tag": "menu-warning",
      "radius": 0.0045
     },
     {
      "op": "text",
      "text": "Attention",
      "x": 0.62,
      "y": 0.855,
      "w": 0.36,
      "h": 0.055,
      "tag": "menu-text-white",
      "size": 0.7,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.62,
      "y": 0.92,
      "w": 0.36,
      "h": 0.055,
      "tag": "menu-ko",
      "radius": 0.0045
     },
     {
      "op": "text",
      "text": "Erreur",
      "x": 0.62,
      "y": 0.92,
      "w": 0.36,
      "h": 0.055,
      "tag": "menu-text-white",
      "size": 0.7,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-description",
    "tags": [
     "description-bg",
     "description-game",
     "description-text"
    ],
    "points": [
     [
      "description-bg",
      0.62,
      0.7
     ],
     [
      "description-game",
      0.75,
      0.2
     ],
     [
      "description-text",
      0.75,
      0.42
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.205,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.205,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.205,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.205,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.205,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.205,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.405,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.405,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.405,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.405,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.405,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.405,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.605,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.605,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.605,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.605,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.605,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.605,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.805,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.095,
      "cy": 0.805,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.805,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.225,
      "cy": 0.805,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.805,
      "r": 0.055,
      "color": [
       180,
       30,
       30
      ]
     },
     {
      "op": "circle",
      "cx": 0.355,
      "cy": 0.805,
      "r": 0.0275,
      "color": [
       240,
       240,
       240
      ]
     },
     {
      "op": "box",
      "x": 0.45,
      "y": 0.12,
      "w": 0.52,
      "h": 0.12,
      "tag": "description-bg",
      "radius": 0.018
     },
     {
      "op": "text",
      "text": "Cricket",
      "x": 0.45,
      "y": 0.12,
      "w": 0.52,
      "h": 0.12,
      "tag": "description-game",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.45,
      "y": 0.28,
      "w": 0.52,
      "h": 0.62,
      "tag": "description-bg",
      "radius": 0.0269
     },
     {
      "op": "text",
      "text": "Fermez les chiffres de 15 à 20…",
      "x": 0.47,
      "y": 0.32,
      "w": 0.48,
      "h": 0.06,
      "tag": "description-text",
      "size": 0.7,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Fermez les chiffres de 15 à 20…",
      "x": 0.47,
      "y": 0.39,
      "w": 0.48,
      "h": 0.06,
      "tag": "description-text",
      "size": 0.7,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Fermez les chiffres de 15 à 20…",
      "x": 0.47,
      "y": 0.46,
      "w": 0.48,
      "h": 0.06,
      "tag": "description-text",
      "size": 0.7,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Fermez les chiffres de 15 à 20…",
      "x": 0.47,
      "y": 0.53,
      "w": 0.48,
      "h": 0.06,
      "tag": "description-text",
      "size": 0.7,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Fermez les chiffres de 15 à 20…",
      "x": 0.47,
      "y": 0.6,
      "w": 0.48,
      "h": 0.06,
      "tag": "description-text",
      "size": 0.7,
      "align": "left",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-messages",
    "tags": [
     "message-bg",
     "message-text"
    ],
    "points": [
     [
      "message-bg",
      0.2,
      0.5
     ],
     [
      "message-text",
      0.6,
      0.5
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "box",
      "x": 0.0,
      "y": 0.42,
      "w": 1.0,
      "h": 0.16,
      "tag": "message-bg",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Retirez les fléchettes et appuyez sur « Joueur suivant »",
      "x": 0.0,
      "y": 0.42,
      "w": 1.0,
      "h": 0.16,
      "tag": "message-text",
      "size": 0.45,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-game",
    "tags": [
     "game-bg",
     "bg-round-nb-header",
     "bg-round-nb",
     "game-round",
     "bg-darts-nb-header",
     "bg-darts-nb",
     "game-darts",
     "game-type",
     "game-option",
     "game-headers",
     "game-alt-headers",
     "game-player",
     "game-player-name",
     "game-score",
     "game-inactive",
     "game-dead",
     "game-table",
     "game-text",
     "game-title1",
     "game-title2"
    ],
    "points": [
     [
      "game-bg",
      0.05,
      0.5
     ],
     [
      "bg-round-nb-header",
      0.12,
      0.08
     ],
     [
      "bg-round-nb",
      0.12,
      0.2
     ],
     [
      "game-round",
      0.12,
      0.2
     ],
     [
      "bg-darts-nb-header",
      0.12,
      0.36
     ],
     [
      "bg-darts-nb",
      0.12,
      0.47
     ],
     [
      "game-darts",
      0.12,
      0.47
     ],
     [
      "game-type",
      0.12,
      0.66
     ],
     [
      "game-option",
      0.12,
      0.74
     ],
     [
      "game-headers",
      0.6,
      0.06
     ],
     [
      "game-alt-headers",
      0.85,
      0.06
     ],
     [
      "game-player",
      0.85,
      0.2
     ],
     [
      "game-player-name",
      0.5,
      0.2
     ],
     [
      "game-score",
      0.95,
      0.2
     ],
     [
      "game-inactive",
      0.85,
      0.34
     ],
     [
      "game-dead",
      0.85,
      0.48
     ],
     [
      "game-table",
      0.6,
      0.66
     ],
     [
      "game-text",
      0.75,
      0.8
     ],
     [
      "game-title1",
      0.6,
      0.93
     ],
     [
      "game-title2",
      0.6,
      0.93
     ]
    ],
    "drawing": [
     {
      "op": "fill",
      "tag": "game-bg"
     },
     {
      "op": "box",
      "x": 0.02,
      "y": 0.03,
      "w": 0.2,
      "h": 0.08,
      "tag": "bg-round-nb-header",
      "radius": 0.006
     },
     {
      "op": "text",
      "text": "Round",
      "x": 0.02,
      "y": 0.03,
      "w": 0.2,
      "h": 0.08,
      "tag": "game-headers",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.02,
      "y": 0.12,
      "w": 0.2,
      "h": 0.16,
      "tag": "bg-round-nb",
      "radius": 0.006
     },
     {
      "op": "text",
      "text": "1 / 20",
      "x": 0.02,
      "y": 0.12,
      "w": 0.2,
      "h": 0.16,
      "tag": "game-round",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.02,
      "y": 0.32,
      "w": 0.2,
      "h": 0.08,
      "tag": "bg-darts-nb-header",
      "radius": 0.006
     },
     {
      "op": "text",
      "text": "Darts",
      "x": 0.02,
      "y": 0.32,
      "w": 0.2,
      "h": 0.08,
      "tag": "game-headers",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.02,
      "y": 0.41,
      "w": 0.2,
      "h": 0.12,
      "tag": "bg-darts-nb",
      "radius": 0.006
     },
     {
      "op": "text",
      "text": "3",
      "x": 0.02,
      "y": 0.41,
      "w": 0.2,
      "h": 0.12,
      "tag": "game-darts",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Cricket",
      "x": 0.02,
      "y": 0.62,
      "w": 0.2,
      "h": 0.08,
      "tag": "game-type",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Paye ton coup : 200",
      "x": 0.02,
      "y": 0.71,
      "w": 0.2,
      "h": 0.06,
      "tag": "game-option",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.3,
      "y": 0.02,
      "w": 0.68,
      "h": 0.08,
      "tag": "game-alt-headers",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Joueur          Score",
      "x": 0.3,
      "y": 0.02,
      "w": 0.68,
      "h": 0.08,
      "tag": "game-headers",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.3,
      "y": 0.13,
      "w": 0.68,
      "h": 0.12,
      "tag": "game-player",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Joueur 1",
      "x": 0.3,
      "y": 0.13,
      "w": 0.408,
      "h": 0.12,
      "tag": "game-player-name",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "120",
      "x": 0.708,
      "y": 0.13,
      "w": 0.272,
      "h": 0.12,
      "tag": "game-score",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.3,
      "y": 0.27,
      "w": 0.68,
      "h": 0.12,
      "tag": "game-inactive",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Joueur 2",
      "x": 0.3,
      "y": 0.27,
      "w": 0.408,
      "h": 0.12,
      "tag": "game-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "80",
      "x": 0.708,
      "y": 0.27,
      "w": 0.272,
      "h": 0.12,
      "tag": "game-score",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.3,
      "y": 0.41,
      "w": 0.68,
      "h": 0.12,
      "tag": "game-dead",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Joueur 3",
      "x": 0.3,
      "y": 0.41,
      "w": 0.408,
      "h": 0.12,
      "tag": "game-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "0",
      "x": 0.708,
      "y": 0.41,
      "w": 0.272,
      "h": 0.12,
      "tag": "game-score",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "line",
      "x1": 0.3,
      "y1": 0.58,
      "x2": 0.98,
      "y2": 0.58,
      "tag": "game-table",
      "width": 0.003
     },
     {
      "op": "line",
      "x1": 0.3,
      "y1": 0.64,
      "x2": 0.98,
      "y2": 0.64,
      "tag": "game-table",
      "width": 0.003
     },
     {
      "op": "line",
      "x1": 0.3,
      "y1": 0.7,
      "x2": 0.98,
      "y2": 0.7,
      "tag": "game-table",
      "width": 0.003
     },
     {
      "op": "line",
      "x1": 0.3,
      "y1": 0.76,
      "x2": 0.98,
      "y2": 0.76,
      "tag": "game-table",
      "width": 0.003
     },
     {
      "op": "text",
      "text": "20   19   18   17",
      "x": 0.3,
      "y": 0.77,
      "w": 0.68,
      "h": 0.06,
      "tag": "game-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.3,
      "y": 0.88,
      "w": 0.68,
      "h": 0.1,
      "tag": "game-title1",
      "radius": 0.0
     },
     {
      "op": "text",
      "text": "Le gagnant est…",
      "x": 0.3,
      "y": 0.88,
      "w": 0.68,
      "h": 0.1,
      "tag": "game-title2",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-players",
    "tags": [
     "player1",
     "player2",
     "player3",
     "player4",
     "player5",
     "player6",
     "player7",
     "player8",
     "player9",
     "player10",
     "player11",
     "player12"
    ],
    "points": [
     [
      "player1",
      0.08,
      0.3
     ],
     [
      "player2",
      0.25,
      0.3
     ],
     [
      "player3",
      0.42000000000000004,
      0.3
     ],
     [
      "player4",
      0.59,
      0.3
     ],
     [
      "player5",
      0.76,
      0.3
     ],
     [
      "player6",
      0.93,
      0.3
     ],
     [
      "player7",
      0.08,
      0.7
     ],
     [
      "player8",
      0.25,
      0.7
     ],
     [
      "player9",
      0.42000000000000004,
      0.7
     ],
     [
      "player10",
      0.59,
      0.7
     ],
     [
      "player11",
      0.76,
      0.7
     ],
     [
      "player12",
      0.93,
      0.7
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "box",
      "x": 0.02,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "player1",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "1",
      "x": 0.02,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.19,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "player2",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "2",
      "x": 0.19,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.36,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "player3",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "3",
      "x": 0.36,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.53,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "player4",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "4",
      "x": 0.53,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.7,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "player5",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "5",
      "x": 0.7,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.87,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "player6",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "6",
      "x": 0.87,
      "y": 0.2,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.02,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "player7",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "7",
      "x": 0.02,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.19,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "player8",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "8",
      "x": 0.19,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.36,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "player9",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "9",
      "x": 0.36,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.53,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "player10",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "10",
      "x": 0.53,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.7,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "player11",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "11",
      "x": 0.7,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.87,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "player12",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "12",
      "x": 0.87,
      "y": 0.6,
      "w": 0.12,
      "h": 0.2,
      "tag": "color-black",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-games",
    "tags": [
     "game-red",
     "game-green",
     "game-blue",
     "game-purple",
     "game-grey",
     "game-grey2",
     "game-gold",
     "game-silver",
     "game-bronze",
     "suggestion-color-allplayer"
    ],
    "points": [
     [
      "game-red",
      0.1,
      0.3
     ],
     [
      "game-green",
      0.3,
      0.3
     ],
     [
      "game-blue",
      0.5,
      0.3
     ],
     [
      "game-purple",
      0.7,
      0.3
     ],
     [
      "game-grey",
      0.9,
      0.3
     ],
     [
      "game-grey2",
      0.1,
      0.7
     ],
     [
      "game-gold",
      0.3,
      0.7
     ],
     [
      "game-silver",
      0.5,
      0.7
     ],
     [
      "game-bronze",
      0.7,
      0.7
     ],
     [
      "suggestion-color-allplayer",
      0.9,
      0.7
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "swatch",
      "x": 0.03,
      "y": 0.2,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-red",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.23,
      "y": 0.2,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-green",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.43,
      "y": 0.2,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-blue",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.63,
      "y": 0.2,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-purple",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.83,
      "y": 0.2,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-grey",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.03,
      "y": 0.6,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-grey2",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.23,
      "y": 0.6,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-gold",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.43,
      "y": 0.6,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-silver",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.63,
      "y": 0.6,
      "w": 0.14,
      "h": 0.2,
      "tag": "game-bronze",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     },
     {
      "op": "swatch",
      "x": 0.83,
      "y": 0.6,
      "w": 0.14,
      "h": 0.2,
      "tag": "suggestion-color-allplayer",
      "radius": 0.012,
      "outline": [
       90,
       90,
       90
      ],
      "outlineWidth": 0.003
     }
    ]
   },
   {
    "name": "theme-plate-bob27",
    "tags": [
     "bob27-bg",
     "bob27-blue",
     "bob27-green",
     "bob27-red",
     "bob27-hit",
     "bob27-miss",
     "bob27-text"
    ],
    "points": [
     [
      "bob27-bg",
      0.05,
      0.5
     ],
     [
      "bob27-blue",
      0.3,
      0.25
     ],
     [
      "bob27-green",
      0.3,
      0.5
     ],
     [
      "bob27-red",
      0.3,
      0.75
     ],
     [
      "bob27-hit",
      0.7,
      0.25
     ],
     [
      "bob27-miss",
      0.7,
      0.5
     ],
     [
      "bob27-text",
      0.62,
      0.75
     ]
    ],
    "drawing": [
     {
      "op": "fill",
      "tag": "bob27-bg"
     },
     {
      "op": "box",
      "x": 0.15,
      "y": 0.18,
      "w": 0.4,
      "h": 0.15,
      "tag": "bob27-blue",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "D1   D2   D3",
      "x": 0.15,
      "y": 0.18,
      "w": 0.4,
      "h": 0.15,
      "tag": "bob27-text",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.15,
      "y": 0.43,
      "w": 0.4,
      "h": 0.15,
      "tag": "bob27-green",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "27 points",
      "x": 0.15,
      "y": 0.43,
      "w": 0.4,
      "h": 0.15,
      "tag": "bob27-text",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.15,
      "y": 0.68,
      "w": 0.4,
      "h": 0.15,
      "tag": "bob27-red",
      "radius": 0.009
     },
     {
      "op": "text",
      "text": "Touché / Raté",
      "x": 0.15,
      "y": 0.68,
      "w": 0.4,
      "h": 0.15,
      "tag": "bob27-text",
      "size": 0.5,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "D1 : OK",
      "x": 0.6,
      "y": 0.18,
      "w": 0.25,
      "h": 0.15,
      "tag": "bob27-hit",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "D2 : X",
      "x": 0.6,
      "y": 0.43,
      "w": 0.25,
      "h": 0.15,
      "tag": "bob27-miss",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-fighters",
    "tags": [
     "fighters-actual-player",
     "fighters-alive-player",
     "fighters-dead-player",
     "fighters-medic",
     "fighters-targets",
     "fighters-scores",
     "fighters-darts",
     "fighters-round"
    ],
    "points": [
     [
      "fighters-actual-player",
      0.3,
      0.15
     ],
     [
      "fighters-alive-player",
      0.3,
      0.35
     ],
     [
      "fighters-dead-player",
      0.3,
      0.55
     ],
     [
      "fighters-medic",
      0.3,
      0.75
     ],
     [
      "fighters-targets",
      0.75,
      0.15
     ],
     [
      "fighters-scores",
      0.75,
      0.35
     ],
     [
      "fighters-darts",
      0.75,
      0.55
     ],
     [
      "fighters-round",
      0.75,
      0.75
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "text",
      "text": "> Joueur 1",
      "x": 0.05,
      "y": 0.08,
      "w": 0.45,
      "h": 0.15,
      "tag": "fighters-actual-player",
      "size": 0.55,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Joueur 2",
      "x": 0.05,
      "y": 0.28,
      "w": 0.45,
      "h": 0.15,
      "tag": "fighters-alive-player",
      "size": 0.55,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Joueur 3 (KO)",
      "x": 0.05,
      "y": 0.48,
      "w": 0.45,
      "h": 0.15,
      "tag": "fighters-dead-player",
      "size": 0.55,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "+ Soin",
      "x": 0.05,
      "y": 0.68,
      "w": 0.45,
      "h": 0.15,
      "tag": "fighters-medic",
      "size": 0.55,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "20  19  18",
      "x": 0.55,
      "y": 0.08,
      "w": 0.4,
      "h": 0.15,
      "tag": "fighters-targets",
      "size": 0.55,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "120",
      "x": 0.55,
      "y": 0.28,
      "w": 0.4,
      "h": 0.15,
      "tag": "fighters-scores",
      "size": 0.55,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "o  o  o",
      "x": 0.55,
      "y": 0.48,
      "w": 0.4,
      "h": 0.15,
      "tag": "fighters-darts",
      "size": 0.55,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Round 3",
      "x": 0.55,
      "y": 0.68,
      "w": 0.4,
      "h": 0.15,
      "tag": "fighters-round",
      "size": 0.55,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-borders",
    "tags": [
     "border-size",
     "padding",
     "border-radius",
     "button-radius"
    ],
    "points": [
     [
      "border-size",
      0.25,
      0.26
     ],
     [
      "padding",
      0.3,
      0.32
     ],
     [
      "border-radius",
      0.88,
      0.5
     ],
     [
      "button-radius",
      0.8,
      0.84
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "shapedRow",
      "x": 0.15,
      "y": 0.2,
      "w": 0.7,
      "h": 0.13,
      "label": "Partie simple",
      "chosen": true
     },
     {
      "op": "shapedRow",
      "x": 0.15,
      "y": 0.38,
      "w": 0.7,
      "h": 0.13,
      "label": "Partie en réseau",
      "chosen": false
     },
     {
      "op": "shapedRow",
      "x": 0.15,
      "y": 0.56,
      "w": 0.7,
      "h": 0.13,
      "label": "Divers",
      "chosen": false
     },
     {
      "op": "shapedButton",
      "x": 0.62,
      "y": 0.8,
      "w": 0.3,
      "h": 0.09,
      "label": "Sauvegarder"
     }
    ]
   },
   {
    "name": "theme-plate-tiles",
    "tags": [
     "tile-selected",
     "tile-text-selected",
     "tile-border",
     "tile-bg",
     "tile-text",
     "tile-remove",
     "tile-remove-size",
     "tile-ring",
     "tile-radius",
     "tile-round-position",
     "tile-border-size",
     "tile-avatar",
     "tile-ring-size",
     "tile-name",
     "tile-name-size",
     "tile-name-width"
    ],
    "points": [
     [
      "tile-selected",
      0.1,
      0.68
     ],
     [
      "tile-text-selected",
      0.19,
      0.62
     ],
     [
      "tile-border",
      0.065,
      0.45
     ],
     [
      "tile-bg",
      0.42,
      0.69
     ],
     [
      "tile-text",
      0.5,
      0.62
     ],
     [
      "tile-remove",
      0.29,
      0.32
     ],
     [
      "tile-remove-size",
      0.28,
      0.33
     ],
     [
      "tile-ring",
      0.08,
      0.5
     ],
     [
      "tile-radius",
      0.925,
      0.29
     ],
     [
      "tile-round-position",
      0.9,
      0.3
     ],
     [
      "tile-border-size",
      0.935,
      0.5
     ],
     [
      "tile-avatar",
      0.56,
      0.4
     ],
     [
      "tile-ring-size",
      0.6,
      0.45
     ],
     [
      "tile-name",
      0.81,
      0.62
     ],
     [
      "tile-name-size",
      0.86,
      0.6
     ],
     [
      "tile-name-width",
      0.72,
      0.62
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "shapedTile",
      "x": 0.06,
      "y": 0.27,
      "w": 0.26,
      "h": 0.46,
      "label": "Rémi",
      "kind": "chosen"
     },
     {
      "op": "shapedTile",
      "x": 0.37,
      "y": 0.27,
      "w": 0.26,
      "h": 0.46,
      "label": "Maïté",
      "kind": "player"
     },
     {
      "op": "shapedTile",
      "x": 0.68,
      "y": 0.27,
      "w": 0.26,
      "h": 0.46,
      "label": "Ajouter un joueur",
      "kind": "add"
     }
    ]
   },
   {
    "name": "theme-plate-journey",
    "tags": [
     "journey-muted",
     "journey-done",
     "journey-accent",
     "journey-todo",
     "journey-column",
     "journey-column-alpha",
     "journey-title",
     "journey-text",
     "journey-ok",
     "journey-tile",
     "journey-button",
     "journey-button-text",
     "journey-veil",
     "journey-glass",
     "journey-glass-alpha",
     "journey-ko",
     "journey-tile-selected",
     "journey-tile-text-selected",
     "journey-favorite"
    ],
    "points": [
     [
      "journey-muted",
      0.1,
      0.05
     ],
     [
      "journey-done",
      0.05,
      0.165
     ],
     [
      "journey-accent",
      0.05,
      0.325
     ],
     [
      "journey-todo",
      0.05,
      0.47
     ],
     [
      "journey-column",
      0.1,
      0.7
     ],
     [
      "journey-column-alpha",
      0.1,
      0.8
     ],
     [
      "journey-title",
      0.35,
      0.09
     ],
     [
      "journey-text",
      0.4,
      0.245
     ],
     [
      "journey-ok",
      0.37,
      0.415
     ],
     [
      "journey-tile",
      0.31,
      0.69
     ],
     [
      "journey-button",
      0.28,
      0.905
     ],
     [
      "journey-button-text",
      0.35,
      0.905
     ],
     [
      "journey-veil",
      0.85,
      0.45
     ],
     [
      "journey-glass",
      0.7,
      0.22
     ],
     [
      "journey-glass-alpha",
      0.72,
      0.5
     ],
     [
      "journey-ko",
      0.61,
      0.415
     ],
     [
      "journey-tile-selected",
      0.445,
      0.62
     ],
     [
      "journey-tile-text-selected",
      0.445,
      0.72
     ],
     [
      "journey-favorite",
      0.66,
      0.63
     ]
    ],
    "drawing": [
     {
      "op": "fill",
      "tag": "journey-veil"
     },
     {
      "op": "box",
      "x": 0.0,
      "y": 0.0,
      "w": 0.2,
      "h": 1.0,
      "tag": "journey-column",
      "radius": 0.0,
      "alphaTag": "journey-column-alpha"
     },
     {
      "op": "text",
      "text": "RASPYDARTS",
      "x": 0.02,
      "y": 0.02,
      "w": 0.16,
      "h": 0.06,
      "tag": "journey-muted",
      "size": 0.6,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.015,
      "y": 0.1,
      "w": 0.17,
      "h": 0.13,
      "tag": "journey-done",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "Joueurs",
      "x": 0.015,
      "y": 0.1,
      "w": 0.17,
      "h": 0.13,
      "tag": "journey-text",
      "size": 0.4,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.15,
      "y": 0.12,
      "w": 0.025,
      "h": 0.035,
      "tag": "journey-ok",
      "radius": 0.006
     },
     {
      "op": "box",
      "x": 0.015,
      "y": 0.26,
      "w": 0.17,
      "h": 0.13,
      "tag": "journey-accent",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "Jeu",
      "x": 0.015,
      "y": 0.26,
      "w": 0.17,
      "h": 0.13,
      "tag": "journey-text",
      "size": 0.4,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.015,
      "y": 0.42,
      "w": 0.17,
      "h": 0.13,
      "tag": "journey-todo",
      "radius": 0.012
     },
     {
      "op": "text",
      "text": "Options",
      "x": 0.015,
      "y": 0.42,
      "w": 0.17,
      "h": 0.13,
      "tag": "journey-muted",
      "size": 0.4,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Choix du jeu",
      "x": 0.25,
      "y": 0.03,
      "w": 0.7,
      "h": 0.12,
      "tag": "journey-title",
      "size": 0.8,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.25,
      "y": 0.18,
      "w": 0.5,
      "h": 0.36,
      "tag": "journey-glass",
      "radius": 0.015,
      "alphaTag": "journey-glass-alpha"
     },
     {
      "op": "text",
      "text": "Le Cricket classique",
      "x": 0.27,
      "y": 0.21,
      "w": 0.46,
      "h": 0.07,
      "tag": "journey-text",
      "size": 0.6,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "text",
      "text": "Pour : 1 à 8 joueurs",
      "x": 0.27,
      "y": 0.29,
      "w": 0.46,
      "h": 0.06,
      "tag": "journey-muted",
      "size": 0.6,
      "align": "left",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.27,
      "y": 0.38,
      "w": 0.2,
      "h": 0.07,
      "tag": "journey-ok",
      "radius": 0.021
     },
     {
      "op": "text",
      "text": "Jouable",
      "x": 0.27,
      "y": 0.38,
      "w": 0.2,
      "h": 0.07,
      "tag": "journey-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.5,
      "y": 0.38,
      "w": 0.22,
      "h": 0.07,
      "tag": "journey-ko",
      "radius": 0.021
     },
     {
      "op": "text",
      "text": "Pas jouable",
      "x": 0.5,
      "y": 0.38,
      "w": 0.22,
      "h": 0.07,
      "tag": "journey-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.25,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-tile",
      "radius": 0.015
     },
     {
      "op": "text",
      "text": "501",
      "x": 0.25,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-text",
      "size": 0.3,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.385,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-tile-selected",
      "radius": 0.015
     },
     {
      "op": "text",
      "text": "Cricket",
      "x": 0.385,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-tile-text-selected",
      "size": 0.3,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.52,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-tile",
      "radius": 0.015
     },
     {
      "op": "text",
      "text": "Killer",
      "x": 0.52,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-text",
      "size": 0.3,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.655,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-tile",
      "radius": 0.015
     },
     {
      "op": "text",
      "text": "Bob 27",
      "x": 0.655,
      "y": 0.6,
      "w": 0.12,
      "h": 0.17,
      "tag": "journey-text",
      "size": 0.3,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.665,
      "y": 0.61,
      "w": 0.025,
      "h": 0.035,
      "tag": "journey-favorite",
      "radius": 0.006
     },
     {
      "op": "box",
      "x": 0.25,
      "y": 0.86,
      "w": 0.2,
      "h": 0.09,
      "tag": "journey-button",
      "radius": 0.0299
     },
     {
      "op": "text",
      "text": "Retour",
      "x": 0.25,
      "y": 0.86,
      "w": 0.2,
      "h": 0.09,
      "tag": "journey-button-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     },
     {
      "op": "box",
      "x": 0.68,
      "y": 0.86,
      "w": 0.28,
      "h": 0.09,
      "tag": "journey-accent",
      "radius": 0.0299
     },
     {
      "op": "text",
      "text": "Choisir ce jeu",
      "x": 0.68,
      "y": 0.86,
      "w": 0.28,
      "h": 0.09,
      "tag": "journey-button-text",
      "size": 0.6,
      "align": "center",
      "valign": "center"
     }
    ]
   },
   {
    "name": "theme-plate-shortcuts",
    "tags": [
     "main-sub-menu-shortcuts",
     "main-sub-menu-text-position",
     "parametrage-menu-shortcuts",
     "parametrage-menu-text-position",
     "players-menu-shortcuts",
     "players-menu-text-position",
     "game-options-menu-shortcuts",
     "main-sub-menu-text-align",
     "main-sub-menu-text-valign",
     "parametrage-menu-text-align",
     "parametrage-menu-text-valign",
     "players-menu-text-align",
     "players-menu-text-valign",
     "game-options-menu-text-align"
    ],
    "points": [
     [
      "main-sub-menu-shortcuts",
      0.08,
      0.15
     ],
     [
      "main-sub-menu-text-position",
      0.3,
      0.15
     ],
     [
      "parametrage-menu-shortcuts",
      0.08,
      0.4
     ],
     [
      "parametrage-menu-text-position",
      0.3,
      0.4
     ],
     [
      "players-menu-shortcuts",
      0.08,
      0.65
     ],
     [
      "players-menu-text-position",
      0.3,
      0.65
     ],
     [
      "game-options-menu-shortcuts",
      0.08,
      0.88
     ],
     [
      "main-sub-menu-text-align",
      0.7,
      0.15
     ],
     [
      "main-sub-menu-text-valign",
      0.7,
      0.2
     ],
     [
      "parametrage-menu-text-align",
      0.7,
      0.4
     ],
     [
      "parametrage-menu-text-valign",
      0.7,
      0.45
     ],
     [
      "players-menu-text-align",
      0.7,
      0.65
     ],
     [
      "players-menu-text-valign",
      0.7,
      0.7
     ],
     [
      "game-options-menu-text-align",
      0.7,
      0.88
     ]
    ],
    "drawing": [
     {
      "op": "fill"
     },
     {
      "op": "exampleRow",
      "x": 0.05,
      "y": 0.08,
      "w": 0.9,
      "h": 0.15,
      "prefix": "main-sub-menu",
      "label": "Partie simple",
      "radius": 0.009
     },
     {
      "op": "exampleRow",
      "x": 0.05,
      "y": 0.32,
      "w": 0.9,
      "h": 0.15,
      "prefix": "parametrage-menu",
      "label": "Paramétrage",
      "radius": 0.009
     },
     {
      "op": "exampleRow",
      "x": 0.05,
      "y": 0.56,
      "w": 0.9,
      "h": 0.15,
      "prefix": "players-menu",
      "label": "Joueur 1",
      "radius": 0.009
     },
     {
      "op": "exampleRow",
      "x": 0.05,
      "y": 0.8,
      "w": 0.9,
      "h": 0.15,
      "prefix": "game-options-menu",
      "label": "Nombre de tours",
      "radius": 0.009
     }
    ]
   }
  ],
  "mockup": {
   "reference": {
    "screen": [
     1920,
     1080
    ],
    "mockup": [
     912,
     668
    ]
   },
   "units": "x, w, cx, x1, x2, r : parts de la largeur de la maquette ; y, h, cy, y1, y2 : parts de sa hauteur ; radius, width, borderWidth, outlineWidth : parts de sa hauteur (pixels du jeu / 668)",
   "frame": {
    "color": [
     90,
     90,
     90
    ],
    "width": 0.003
   },
   "background": [
    40,
    40,
    44
   ],
   "rules": {
    "tag": "une couleur nommee (etiquette du Colorset) ; une etiquette a Aucune (None) : rien n'est dessine",
    "fill": "fond de toute la maquette : couleur de tag ; background sans tag, ou si tag est a Aucune",
    "box": "rectangle plein de tag (arrondi radius), puis, si border, son contour de border (epaisseur borderWidth)",
    "swatch": "si tag est a Aucune : contour outline (epaisseur outlineWidth, arrondi radius) ; sinon box de tag",
    "rect": "rectangle de couleur (tag ou color fixe) ; width 0 : plein, sinon contour de cette epaisseur",
    "text": "police du jeu, taille = max(8 px, (height si donne, sinon h) x size) ; un texte plus large que w - textSqueeze est ecrase en largeur a w - textSqueeze ; centre dans le rectangle, ou align left : a x + textMargin, right : a droite - textMargin ; valign top : colle en haut, bottom : en bas",
    "circle": "disque de couleur fixe color, centre (cx, cy), rayon r",
    "line": "trait de tag (ou color), de (x1, y1) a (x2, y2), epaisseur width",
    "shapedRow": "item de menu avec les formes du moment, s = referenceHeight (1080). Arrondi R : border-radius 'max' -> h / 2, sinon min(h / 2, border-radius / s) (une valeur illisible : 0). chosen : contour menu-border d'epaisseur B = 2 x border-size / s (si B > 0, arrondi R), puis l'interieur = le rectangle reduit de B + P de chaque cote (P = 2 x padding / s), plein de menu-selected, arrondi max(0, R - B - P), texte label (size 0.6) en menu-text-white dans l'interieur. Sinon : plein de menu-buttons arrondi R, texte label en menu-text-black",
    "shapedTile": "tuile de l'ecran des joueurs (include/cplayersscreen.py tile_look et tile_layout) ; kind : chosen (tile-selected, texte tile-text-selected, joueur player1), player (tile-bg, tile-text, joueur player2), add (tile-bg, un rond et un + au lieu de l'avatar). Couleurs a Auto (None) : tile-bg = menu-buttons, tile-selected = menu-selected, tile-text = menu-text-black, tile-text-selected = menu-text-white ; Transparente (r, g, b, 0) : fond non dessine. Arrondi : tile-radius % de h (None : min(0,12 h, border-radius x h / (0,41 x 1080))). Bordure : epaisseur tile-border-size x w / 340 (+ max(2, un quart) pour chosen), couleur tile-border, sinon celle du joueur (add : menu-border). Avatar : carre de cote min(w x tile-avatar / 100, h x 0,6 x tile-avatar / 74 ; 0,8 si le nom est masque), centre en largeur, jamais hors de la tuile ; un anneau derriere (voir plus loin). Nom (hauteur 0,2 h, texte 0,6 de cette hauteur) : tile-name Bottom sous l'avatar (avatar a 0,07 h du haut, nom 0,04 h dessous), Top au-dessus (nom a 0,06 h du haut, avatar 0,03 h dessous), Hidden : pas de nom, avatar centre. Hauteur du nom : tile-name-size % de h (x 0,75 avec le niveau d'un robot), largeur tile-name-width % de w moins 2 bordures, centree sur la tuile (au-dela de 100 : le nom deborde) ; puis deplace de tile-name-x % de w et tile-name-y % de h. Couleur de texte ou de bordure Transparente : non dessinee. Bouton de retrait (kind chosen et player) : rectangle rouge (210, 30, 30) de cote 0,2 w (hauteur x 116 / 145), a 0,2 x cote du coin tile-remove (TopRight, TopLeft, BottomRight, BottomLeft), puis deplace de tile-remove-x % de w et tile-remove-y % de h, un trait blanc au milieu ; son cote : tile-remove-size % de w. tile-radius 'round' : fond et bordure en cercle parfait de diametre min(w, h), centre deplace de tile-round-x % de w et tile-round-y % de h. Anneau autour de l'avatar : disque de couleur tile-ring (None : la couleur du joueur ; Transparente : rien) de rayon cote x (0,5 + tile-ring-size / 100) ; tile-ring-size 0 : pas d'anneau",
    "shapedButton": "bouton du bas : plein de menu-buttons, arrondi button-radius 'max' -> h / 2, sinon min(h / 2, 2 x button-radius / s) (une valeur illisible : 0) ; texte label (size 0.6) en menu-text-black",
    "exampleRow": "item de menu dessine comme le theme : box menu-buttons (arrondi radius). Raccourci = valeur de <prefix>-shortcuts : '' -> 'F1', None -> pas de raccourci, sinon ce texte. Avec raccourci : a gauche un rectangle de hauteur h et de largeur shortcutRatio x h (en pixels), box menu-shortcut (arrondi radius) et le raccourci en menu-text-white (size 0.6). Le texte : le reste de l'item, moins les marges <prefix>-text-position (gauche, droite, haut, bas, en % de cette boite, chacune ramenee entre 0 et 90 ; si deux marges opposees depassent 90 a elles deux, la seconde (droite, bas) est reduite d'autant ; une valeur illisible : pas de marge) ; label en menu-text-black, size 0.55, height = la hauteur de l'item (avant les marges), align = <prefix>-text-align, valign = <prefix>-text-valign (en minuscules ; center sinon)"
   },
   "constants": {
    "textSqueeze": 0.0044,
    "textMargin": 0.0066,
    "shortcutRatio": 1.1,
    "referenceHeight": 1080
   },
   "texts": "les textes des maquettes sont ceux du jeu, en francais (le jeu ne les traduit pas)"
  },
  "groups": [
   [
    "theme-group-menus",
    [
     "theme-plate-menus",
     "theme-plate-settings",
     "theme-plate-description",
     "theme-plate-messages",
     "theme-plate-shortcuts",
     "theme-plate-borders",
     "theme-plate-tiles",
     "theme-plate-journey"
    ]
   ],
   [
    "theme-group-games",
    [
     "theme-plate-game",
     "theme-plate-players",
     "theme-plate-games",
     "theme-plate-bob27",
     "theme-plate-fighters"
    ]
   ]
  ],
  "noneAllowed": [
   "info-version",
   "info-model",
   "info-ips",
   "menu-header",
   "game-bg",
   "game-option",
   "game-type",
   "game-darts",
   "fighters-dead-player",
   "suggestion-color-allplayer",
   "journey-accent",
   "journey-title",
   "journey-text",
   "journey-muted",
   "journey-veil",
   "journey-column",
   "journey-done",
   "journey-todo",
   "journey-tile",
   "journey-tile-selected",
   "journey-tile-text-selected",
   "journey-glass",
   "journey-button",
   "journey-button-text",
   "journey-favorite",
   "journey-ok",
   "journey-ko"
  ],
  "transparentAllowed": [
   "menu-buttons",
   "menu-item-black",
   "menu-item-white",
   "menu-selected",
   "menu-inactive",
   "menu-alternate",
   "message-bg",
   "description-bg",
   "bob27-bg",
   "bg-darts-nb",
   "bg-darts-nb-header",
   "bg-round-nb",
   "bg-round-nb-header",
   "game-table",
   "game-alt-headers",
   "game-inactive",
   "tile-bg",
   "tile-selected",
   "tile-text",
   "tile-text-selected",
   "tile-border"
  ],
  "transparentEverywhere": true,
  "shortcutTags": [
   "main-sub-menu-shortcuts",
   "parametrage-menu-shortcuts",
   "players-menu-shortcuts",
   "game-options-menu-shortcuts"
  ],
  "shortcutChoices": [
   [
    "",
    "theme-shortcut-keys"
   ],
   [
    null,
    "theme-shortcut-none"
   ],
   [
    ">",
    ">"
   ],
   [
    "-",
    "-"
   ],
   [
    "*",
    "*"
   ],
   [
    "+",
    "+"
   ]
  ],
  "alignTags": [
   "main-sub-menu-text-align",
   "parametrage-menu-text-align",
   "players-menu-text-align",
   "game-options-menu-text-align"
  ],
  "alignChoices": [
   [
    "Left",
    "theme-align-left"
   ],
   [
    "Center",
    "theme-align-center"
   ],
   [
    "Right",
    "theme-align-right"
   ]
  ],
  "valignTags": [
   "main-sub-menu-text-valign",
   "parametrage-menu-text-valign",
   "players-menu-text-valign"
  ],
  "valignChoices": [
   [
    "Top",
    "theme-valign-top"
   ],
   [
    "Center",
    "theme-align-center"
   ],
   [
    "Bottom",
    "theme-valign-bottom"
   ]
  ],
  "positionTags": [
   "main-sub-menu-text-position",
   "parametrage-menu-text-position",
   "players-menu-text-position"
  ],
  "shapeTags": [
   "border-size",
   "padding",
   "border-radius",
   "button-radius",
   "tile-radius",
   "tile-border-size",
   "tile-avatar",
   "tile-name-size",
   "tile-name-width",
   "tile-remove-size",
   "tile-ring-size",
   "journey-column-alpha",
   "journey-glass-alpha"
  ],
  "radiusTags": [
   "border-radius",
   "button-radius"
  ],
  "shapeLimits": {
   "border-size": 15,
   "padding": 15,
   "border-radius": 40,
   "button-radius": 40,
   "tile-radius": 50,
   "tile-border-size": 30,
   "tile-avatar": 95,
   "tile-name-size": 60,
   "tile-name-width": 300,
   "tile-name-x": 100,
   "tile-name-y": 100,
   "tile-remove-x": 100,
   "tile-remove-y": 100,
   "tile-remove-size": 60,
   "tile-round-x": 50,
   "tile-round-y": 50,
   "tile-ring-size": 30,
   "journey-column-alpha": 100,
   "journey-glass-alpha": 100
  },
  "palette": [
   [
    255,
    255,
    255
   ],
   [
    214,
    214,
    214
   ],
   [
    160,
    160,
    160
   ],
   [
    100,
    100,
    100
   ],
   [
    48,
    48,
    48
   ],
   [
    0,
    0,
    0
   ],
   [
    255,
    0,
    0
   ],
   [
    194,
    1,
    1
   ],
   [
    128,
    0,
    0
   ],
   [
    255,
    128,
    0
   ],
   [
    255,
    215,
    0
   ],
   [
    255,
    255,
    0
   ],
   [
    128,
    255,
    0
   ],
   [
    0,
    255,
    0
   ],
   [
    0,
    128,
    0
   ],
   [
    0,
    128,
    128
   ],
   [
    0,
    255,
    255
   ],
   [
    107,
    134,
    176
   ],
   [
    0,
    128,
    255
   ],
   [
    0,
    0,
    255
   ],
   [
    0,
    0,
    128
   ],
   [
    128,
    0,
    255
   ],
   [
    255,
    0,
    255
   ],
   [
    255,
    105,
    180
   ],
   [
    139,
    69,
    19
   ],
   [
    205,
    127,
    50
   ],
   [
    213,
    206,
    186
   ],
   [
    112,
    156,
    118
   ],
   [
    205,
    144,
    110
   ],
   [
    189,
    108,
    109
   ]
  ],
  "file": "Colorset_perso.cfg",
  "tileColourTags": [
   "tile-bg",
   "tile-selected",
   "tile-text",
   "tile-text-selected",
   "tile-border",
   "tile-ring",
   "info-version",
   "info-model",
   "info-ips"
  ],
  "tileAuto": {
   "tile-bg": "menu-buttons",
   "tile-selected": "menu-selected",
   "tile-text": "menu-text-black",
   "tile-text-selected": "menu-text-white",
   "info-version": "menu-text-black",
   "info-model": "menu-text-black",
   "info-ips": "menu-text-black"
  },
  "tileNameTag": "tile-name",
  "tileNameChoices": [
   [
    "Bottom",
    "theme-tile-name-bottom"
   ],
   [
    "Top",
    "theme-tile-name-top"
   ],
   [
    "Hidden",
    "theme-tile-name-hidden"
   ],
   [
    "Free",
    "theme-tile-remove-free"
   ]
  ],
  "shapeMinima": {
   "tile-avatar": 30,
   "tile-name-size": 5,
   "tile-name-width": 30,
   "tile-name-x": -100,
   "tile-name-y": -100,
   "tile-remove-x": -100,
   "tile-remove-y": -100,
   "tile-remove-size": 5,
   "tile-round-x": -50,
   "tile-round-y": -50,
   "tile-ring-size": 0,
   "journey-column-alpha": 0,
   "journey-glass-alpha": 0
  },
  "percentTags": [
   "tile-radius",
   "tile-avatar",
   "tile-name-size",
   "tile-name-width",
   "tile-name-x",
   "tile-name-y",
   "tile-remove-x",
   "tile-remove-y",
   "tile-remove-size",
   "tile-round-x",
   "tile-round-y",
   "tile-ring-size",
   "journey-column-alpha",
   "journey-glass-alpha"
  ],
  "tileRemoveTag": "tile-remove",
  "tileRemoveChoices": [
   [
    "TopRight",
    "theme-tile-remove-top-right"
   ],
   [
    "TopLeft",
    "theme-tile-remove-top-left"
   ],
   [
    "BottomRight",
    "theme-tile-remove-bottom-right"
   ],
   [
    "BottomLeft",
    "theme-tile-remove-bottom-left"
   ],
   [
    "Free",
    "theme-tile-remove-free"
   ]
  ],
  "tileRemoveOffsets": [
   "tile-remove-x",
   "tile-remove-y"
  ],
  "tileNameOffsets": [
   "tile-name-x",
   "tile-name-y"
  ],
  "tileRoundOffsets": [
   "tile-round-x",
   "tile-round-y"
  ],
  "tileRadiusTag": "tile-radius",
  "tileRadiusChoices": [
   [
    "value",
    "theme-value"
   ],
   [
    "round",
    "theme-tile-round"
   ]
  ],
  "tileRoundTag": "tile-round-position"
 },
 "animated": {
  "types": [
   "none",
   "effect",
   "scene",
   "scene-effect",
   "video"
  ],
  "rows": {
   "none": [
    "type"
   ],
   "effect": [
    "type",
    "effect",
    "effect-color",
    "effect-amount",
    "effect-speed"
   ],
   "scene": [
    "type",
    "scene",
    "scene-color"
   ],
   "scene-effect": [
    "type",
    "scene",
    "scene-color",
    "effect",
    "effect-color",
    "effect-amount",
    "effect-speed"
   ],
   "video": [
    "type",
    "video",
    "rate"
   ]
  },
  "scenes": [
   "night-sky",
   "starfield",
   "logo-spin",
   "logo-bounce",
   "shapes",
   "dartboard",
   "fireworks",
   "soft-lights"
  ],
  "effects": [
   "sparks",
   "snow",
   "bubbles",
   "fireflies",
   "confetti",
   "rain",
   "leaves",
   "twinkles",
   "darts"
  ],
  "colors": [
   "auto",
   "white",
   "red",
   "orange",
   "yellow",
   "green",
   "blue",
   "purple",
   "theme"
  ],
  "amounts": [
   "few",
   "normal",
   "many"
  ],
  "speeds": [
   "slow",
   "normal",
   "fast"
  ],
  "rates": [
   "auto",
   "30",
   "20",
   "10",
   "still"
  ],
  "defaults": {
   "scene-color": "auto",
   "effect-color": "auto",
   "effect-amount": "normal",
   "effect-speed": "normal",
   "rate": "auto"
  },
  "stills": {
   "effect-bubbles": "assets/animated/effect-bubbles.png",
   "effect-confetti": "assets/animated/effect-confetti.png",
   "effect-darts": "assets/animated/effect-darts.png",
   "effect-fireflies": "assets/animated/effect-fireflies.png",
   "effect-leaves": "assets/animated/effect-leaves.png",
   "effect-rain": "assets/animated/effect-rain.png",
   "effect-snow": "assets/animated/effect-snow.png",
   "effect-sparks": "assets/animated/effect-sparks.png",
   "effect-twinkles": "assets/animated/effect-twinkles.png",
   "scene-dartboard": "assets/animated/scene-dartboard.jpg",
   "scene-fireworks": "assets/animated/scene-fireworks.jpg",
   "scene-logo-bounce": "assets/animated/scene-logo-bounce.jpg",
   "scene-logo-spin": "assets/animated/scene-logo-spin.jpg",
   "scene-night-sky": "assets/animated/scene-night-sky.jpg",
   "scene-shapes": "assets/animated/scene-shapes.jpg",
   "scene-soft-lights": "assets/animated/scene-soft-lights.jpg",
   "scene-starfield": "assets/animated/scene-starfield.jpg"
  }
 },
 "journey": {
  "game": "Cricket",
  "players": {
   "Routine": [
    1,
    4,
    false
   ],
   "Duel": [
    1,
    2,
    false
   ],
   "Shoot-out": [
    1,
    12,
    false
   ],
   "321_Zlip": [
    2,
    12,
    false
   ],
   "Batard": [
    1,
    12,
    false
   ],
   "Bermuda_Triangle": [
    1,
    12,
    false
   ],
   "Big6": [
    2,
    12,
    false
   ],
   "Bob27": [
    1,
    12,
    false
   ],
   "By_Fives": [
    1,
    12,
    false
   ],
   "Color": [
    1,
    12,
    false
   ],
   "Cricket": [
    1,
    8,
    false
   ],
   "High_Score": [
    1,
    12,
    false
   ],
   "Ho_One": [
    1,
    8,
    false
   ],
   "Chti_501": [
    1,
    8,
    false
   ],
   "Kapital": [
    1,
    12,
    false
   ],
   "Killer": [
    2,
    12,
    false
   ],
   "Kinito": [
    1,
    12,
    false
   ],
   "Low_Score": [
    1,
    12,
    false
   ],
   "Mickey": [
    1,
    8,
    false
   ],
   "Practice": [
    1,
    12,
    false
   ],
   "Round_the_clock": [
    1,
    12,
    false
   ],
   "Scram_Cricket": [
    2,
    4,
    true
   ],
   "Shanghai": [
    1,
    12,
    false
   ],
   "Slider": [
    1,
    12,
    false
   ],
   "Up_Down_Count_Up": [
    1,
    12,
    false
   ],
   "Bingo": [
    1,
    4,
    false
   ],
   "Bulls": [
    1,
    12,
    false
   ],
   "Castle": [
    2,
    4,
    false
   ],
   "Challenge": [
    2,
    12,
    false
   ],
   "Chaos": [
    1,
    12,
    false
   ],
   "Conquer": [
    2,
    4,
    false
   ],
   "Dragon": [
    1,
    12,
    false
   ],
   "GameOfGoose": [
    1,
    4,
    false
   ],
   "Dungeon": [
    2,
    4,
    false
   ],
   "Hangman": [
    1,
    1,
    false
   ],
   "Incendie": [
    2,
    4,
    false
   ],
   "Morpion": [
    2,
    4,
    false
   ],
   "Othello": [
    2,
    4,
    true
   ],
   "Puissance4": [
    2,
    4,
    true
   ],
   "Pursuit": [
    2,
    4,
    false
   ],
   "Risk": [
    2,
    5,
    false
   ],
   "Robin_Drink": [
    2,
    10,
    false
   ],
   "Robin_Strip": [
    2,
    10,
    false
   ],
   "Sabotage": [
    2,
    12,
    false
   ],
   "Simon": [
    2,
    12,
    false
   ],
   "Switch": [
    1,
    12,
    false
   ],
   "Target": [
    1,
    12,
    false
   ],
   "Tower": [
    1,
    6,
    false
   ],
   "Treasure": [
    2,
    12,
    false
   ],
   "Voleur": [
    1,
    12,
    false
   ],
   "Yahtzydarts": [
    1,
    4,
    false
   ],
   "Fiesta": [
    1,
    8,
    false
   ],
   "Balltrap": [
    1,
    12,
    false
   ],
   "Baseball": [
    2,
    4,
    false
   ],
   "Bowling": [
    1,
    12,
    false
   ],
   "Fighters": [
    2,
    5,
    false
   ],
   "Football": [
    2,
    2,
    false
   ],
   "Golf": [
    1,
    12,
    false
   ],
   "Horse": [
    1,
    4,
    false
   ],
   "Pingpong": [
    2,
    12,
    false
   ],
   "Punch-Out": [
    2,
    7,
    false
   ],
   "Snooker": [
    1,
    6,
    false
   ],
   "Tennis": [
    2,
    4,
    true
   ]
  },
  "texts": {
   "fr": {
    "description": "Le Cricket classique.\n\nFermez les chiffres demandés avant votre adversaire et réalisez\nle meilleur score.\n-----\nVisez chaque chiffre ainsi que la bulle au moins 3 fois pour ouvrir puis fermer\nceux-ci. Puis marquez des points tant que tous les joueurs ne les ont pas\nfermés également.\n\nOptions :\n- Affichage : Classique ou Moderne (par défaut).\n- Sens (Moderne) : Vertical (une colonne par joueur) ou Horizontal (une ligne par joueur).\n- Crazy : Les chiffres changent quand ils sont ouverts.\n- Points aux adversaires : Augmente les points des adversaires.\n- Score \"Paye ton coup\" : Si le score du joueur >= 200 en Cut Throat, il paye sa tournée.\n- L'Enculette : Ordre imposé : Les cibles (20, 19, 18, 17, 16, 15 et le Bull) \n  doivent obligatoirement être fermées dans cet ordre, sinon les points du\n  mauvais segment seront décompté. \n- No Score : Jouer sans les points, le premier qui ferme tous les segments gagne.\n- Jeu en équipe (nombre pair de joueurs) : équipes de 2 (à 4 : 1 et 3 contre\n  2 et 4 ; à 6 : 1-4, 2-5, 3-6). Sans Mutualisation, un joueur ne marque des\n  points que sur un chiffre que son coéquipier a fermé aussi.\n- Mutualisation : Les joueurs d'une même équipe partagent la même grille de scores.\n- Handicap : Les équipes sont comparées sur le MPR moyen de leurs joueurs au\n  Cricket ; les moins fortes commencent avec 1 ou 2 marques déjà posées sur\n  des chiffres, selon leur écart avec la meilleure.\n- MPR : Affiche le MPR à côté du nom du joueur\n ",
    "options": [
     {
      "label": "Thème",
      "kind": "list",
      "on": false,
      "value": "default",
      "help": "Le thème (couleurs, fonds, sons) utilisé pendant cette partie. default : celui choisi pour la borne.",
      "values": "default, sombre ou clair",
      "advice": null
     },
     {
      "label": "Affichage",
      "kind": "list",
      "on": false,
      "value": "Moderne",
      "help": "Classique ou Moderne (par défaut).",
      "values": "Classique ou Moderne",
      "advice": null
     },
     {
      "label": "Sens",
      "kind": "list",
      "on": false,
      "value": "Vertical",
      "help": "Vertical (une colonne par joueur) ou Horizontal (une ligne par joueur).",
      "values": "Vertical ou Horizontal",
      "advice": null
     },
     {
      "label": "Nombre de tours",
      "kind": "number",
      "on": false,
      "value": "20",
      "help": null,
      "values": "de 1 à 99",
      "advice": null
     },
     {
      "label": "Crazy !",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": "Les chiffres changent quand ils sont ouverts.",
      "values": "Oui ou Non",
      "advice": null
     },
     {
      "label": "Points aux adversaires",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": "Augmente les points des adversaires.",
      "values": "Oui ou Non",
      "advice": null
     },
     {
      "label": "L'enculette",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": "Ordre imposé : Les cibles (20, 19, 18, 17, 16, 15 et le Bull) doivent obligatoirement être fermées dans cet ordre, sinon les points du mauvais segment seront décompté.",
      "values": "Oui ou Non",
      "advice": null
     },
     {
      "label": "No Score",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": "Jouer sans les points, le premier qui ferme tous les segments gagne.",
      "values": "Oui ou Non",
      "advice": null
     },
     {
      "label": "Score « Paye ton coup »",
      "kind": "number",
      "on": false,
      "value": "200",
      "help": "Si le score du joueur >= 200 en Cut Throat, il paye sa tournée.",
      "values": "de 0 à 500",
      "advice": null
     },
     {
      "label": "MPR",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": "Affiche le MPR à côté du nom du joueur",
      "values": "Oui ou Non",
      "advice": null
     },
     {
      "label": "Cible colorisée",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": null,
      "values": "Oui ou Non",
      "advice": null
     },
     {
      "label": "Afficher le segment touché",
      "kind": "switch",
      "on": false,
      "value": "Non",
      "help": null,
      "values": "Oui ou Non",
      "advice": null
     }
    ]
   },
   "en": {
    "description": "Classic Cricket.\n\nClose target numbers before your opponents and build\nthe highest score.\n-----\nHit numbers 15-20 and Bull 3 times to open/close them.\nScore points on opened numbers until closed by all players.\n\nOptions:\n- Display: Classic or Modern (default).\n- Direction (Modern): Vertical (one column per player) or Horizontal (one line per player).\n- Crazy: Target numbers change once opened.\n- Cut-Throat: Points added to opponents' scores.\n- Drink score: Score >= 200 in Cut-Throat buys a round.\n- Strict Order: Must close targets in order (20 down to Bull);\n  wrong targets deduct points.\n- No Score: Play without points, the first to close all targets wins.\n- Team play (even number of players): teams of 2 (with 4: 1 and 3 against\n  2 and 4; with 6: 1-4, 2-5, 3-6). Without Shared scores, a player only scores\n  points on a number his teammate has closed too.\n- Shared scores: Teammates share the same score grid.\n- Handicap: Teams are compared on the average Cricket MPR of their players;\n  the weaker ones start with 1 or 2 marks already on some numbers, according\n  to their gap with the best team.\n- MPR: Displays MPR next to player names.\n ",
    "options": [
     {
      "label": "Theme",
      "kind": "list",
      "on": false,
      "value": "default",
      "help": "The theme (colours, backgrounds, sounds) used during this game. default: the one chosen for the machine.",
      "values": "default, sombre or clair",
      "advice": null
     },
     {
      "label": "Display",
      "kind": "list",
      "on": false,
      "value": "Modern",
      "help": "Classic or Modern (default).",
      "values": "Classic or Modern",
      "advice": null
     },
     {
      "label": "Layout",
      "kind": "list",
      "on": false,
      "value": "Vertical",
      "help": null,
      "values": "Vertical or Horizontal",
      "advice": null
     },
     {
      "label": "Number of rounds",
      "kind": "number",
      "on": false,
      "value": "20",
      "help": null,
      "values": "from 1 to 99",
      "advice": null
     },
     {
      "label": "Crazy!",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Target numbers change once opened.",
      "values": "Yes or No",
      "advice": null
     },
     {
      "label": "Cut-Throat",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Points added to opponents' scores.",
      "values": "Yes or No",
      "advice": null
     },
     {
      "label": "Strict Order",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Must close targets in order (20 down to Bull); wrong targets deduct points.",
      "values": "Yes or No",
      "advice": null
     },
     {
      "label": "No Score",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Play without points, the first to close all targets wins.",
      "values": "Yes or No",
      "advice": null
     },
     {
      "label": "\"Buy a drink\" score",
      "kind": "number",
      "on": false,
      "value": "200",
      "help": "Score >= 200 in Cut-Throat buys a round.",
      "values": "from 0 to 500",
      "advice": null
     },
     {
      "label": "MPR",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Displays MPR next to player names.",
      "values": "Yes or No",
      "advice": null
     },
     {
      "label": "Colorized target",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Yes or No",
      "advice": null
     },
     {
      "label": "Show the segment hit",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Yes or No",
      "advice": null
     }
    ]
   },
   "de": {
    "description": "Klassisches Cricket.\n\nSchließen Sie Zielzahlen vor Gegnern und erzielen\nSie den höchsten Score.\n-----\nZahlen 15-20 und das Bull je 3x treffen zum Öffnen und Schließen.\nPunkte auf offenen Zahlen sammeln, bis alle Spieler sie schließen.\n\nOptionen:\n- Anzeige: Klassisch oder Modern (Standard).\n- Richtung (Modern): Vertikal (eine Spalte pro Spieler) oder Horizontal (eine Zeile pro Spieler).\n- Crazy: Ziele wechseln nach dem Öffnen.\n- Cut-Throat (Punkte an Gegner): Punkte werden Gegnern addiert.\n- Drink Score: Score >= 200 in Cut-Throat lädt zu Runde ein.\n- Strenge Reihenfolge: Ziele in Reihenfolge schließen (20 bis Bull);\n  falsche Segmente ziehen Punkte ab.\n- No Score: Ohne Punkte spielen, wer zuerst alle Ziele schließt, gewinnt.\n- Teamspiel (gerade Spielerzahl): Teams zu 2 (bei 4: 1 und 3 gegen 2 und 4;\n  bei 6: 1-4, 2-5, 3-6). Ohne Geteilte Scores punktet ein Spieler nur auf einer\n  Zahl, die auch sein Teampartner geschlossen hat.\n- Geteilte Scores: Teammitglieder teilen sich die Punktetabelle.\n- Handicap: Die Teams werden über den durchschnittlichen Cricket-MPR ihrer\n  Spieler verglichen; die schwächeren beginnen mit 1 oder 2 bereits gesetzten\n  Treffern auf einigen Zahlen, je nach Abstand zum besten Team.\n- MPR: Zeigt MPR neben Spielernamen an.\n ",
    "options": [
     {
      "label": "Thema",
      "kind": "list",
      "on": false,
      "value": "default",
      "help": "Das Thema (Farben, Hintergründe, Töne) für dieses Spiel. default: das für den Automaten gewählte.",
      "values": "default, sombre oder clair",
      "advice": null
     },
     {
      "label": "Anzeige",
      "kind": "list",
      "on": false,
      "value": "Modern",
      "help": "Klassisch oder Modern (Standard).",
      "values": "Klassisch oder Modern",
      "advice": null
     },
     {
      "label": "Ausrichtung",
      "kind": "list",
      "on": false,
      "value": "Vertikal",
      "help": "Vertikal (eine Spalte pro Spieler) oder Horizontal (eine Zeile pro Spieler).",
      "values": "Vertikal oder Horizontal",
      "advice": null
     },
     {
      "label": "Gesamtrunden",
      "kind": "number",
      "on": false,
      "value": "20",
      "help": null,
      "values": "von 1 bis 99",
      "advice": null
     },
     {
      "label": "Crazy!",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": "Ziele wechseln nach dem Öffnen.",
      "values": "Ja oder Nein",
      "advice": null
     },
     {
      "label": "Punkte an Gegner",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": null,
      "values": "Ja oder Nein",
      "advice": null
     },
     {
      "label": "Strenge Reihenfolge",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": "Ziele in Reihenfolge schließen (20 bis Bull); falsche Segmente ziehen Punkte ab.",
      "values": "Ja oder Nein",
      "advice": null
     },
     {
      "label": "No Score",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": "Ohne Punkte spielen, wer zuerst alle Ziele schließt, gewinnt.",
      "values": "Ja oder Nein",
      "advice": null
     },
     {
      "label": "\"Drink Score\"-Schwelle",
      "kind": "number",
      "on": false,
      "value": "200",
      "help": "Score >= 200 in Cut-Throat lädt zu Runde ein.",
      "values": "von 0 bis 500",
      "advice": null
     },
     {
      "label": "MPR",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": "Zeigt MPR neben Spielernamen an.",
      "values": "Ja oder Nein",
      "advice": null
     },
     {
      "label": "Farbiges Board",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": null,
      "values": "Ja oder Nein",
      "advice": null
     },
     {
      "label": "Getroffenes Segment anzeigen",
      "kind": "switch",
      "on": false,
      "value": "Nein",
      "help": "Klassisch oder Modern (Standard).",
      "values": "Ja oder Nein",
      "advice": null
     }
    ]
   },
   "es": {
    "description": "Cricket clásico.\n\nCierre los números objetivo antes que sus oponentes y logre\nla puntuación más alta.\n-----\nAcierta los números 15-20 y el Bull 3 veces para abrirlos/cerrarlos.\nPuntúa en números abiertos hasta que todos los jugadores los cierren.\n\nOpciones:\n- Visualización: Clásica o Moderna (por defecto).\n- Sentido (Moderna): Vertical (una columna por jugador) u Horizontal (una línea por jugador).\n- Loco: Los números objetivo cambian una vez abiertos.\n- Degollina (Cut-Throat): Puntos sumados a las puntuaciones de los oponentes.\n- Pagar ronda (Drink score): Puntuación >= 200 en Degollina invita a una ronda.\n- Orden estricto: Debe cerrar objetivos en orden (del 20 al Bull);\n  los objetivos incorrectos deducen puntos.\n- No Score: Jugar sin puntos, gana el primero que cierra todos los objetivos.\n- Juego en equipo (número par de jugadores): equipos de 2 (con 4: 1 y 3 contra\n  2 y 4; con 6: 1-4, 2-5, 3-6). Sin Puntuaciones compartidas, un jugador solo\n  suma puntos en un número que su compañero también ha cerrado.\n- Puntuaciones compartidas: Los compañeros comparten la tabla de puntuación.\n- Hándicap: Los equipos se comparan según el MPR medio de sus jugadores en el\n  Cricket; los más débiles empiezan con 1 o 2 marcas ya puestas en algunos\n  números, según su diferencia con el mejor equipo.\n- MPR: Muestra el MPR junto a los nombres de los jugadores.\n ",
    "options": [
     {
      "label": "Tema",
      "kind": "list",
      "on": false,
      "value": "default",
      "help": "El tema (colores, fondos, sonidos) usado durante esta partida. default: el elegido para la máquina.",
      "values": "default, sombre o clair",
      "advice": null
     },
     {
      "label": "Visualización",
      "kind": "list",
      "on": false,
      "value": "Moderna",
      "help": "Clásica o Moderna (por defecto).",
      "values": "Clásica o Moderna",
      "advice": null
     },
     {
      "label": "Orientación",
      "kind": "list",
      "on": false,
      "value": "Vertical",
      "help": null,
      "values": "Vertical o Horizontal",
      "advice": null
     },
     {
      "label": "Numero de rondas",
      "kind": "number",
      "on": false,
      "value": "20",
      "help": null,
      "values": "de 1 a 99",
      "advice": null
     },
     {
      "label": "¡Loco!",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Los números objetivo cambian una vez abiertos.",
      "values": "Sí o No",
      "advice": null
     },
     {
      "label": "Degollina (Cut-Throat)",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Puntos sumados a las puntuaciones de los oponentes.",
      "values": "Sí o No",
      "advice": null
     },
     {
      "label": "Orden estricto",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Debe cerrar objetivos en orden (del 20 al Bull); los objetivos incorrectos deducen puntos.",
      "values": "Sí o No",
      "advice": null
     },
     {
      "label": "No Score",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Jugar sin puntos, gana el primero que cierra todos los objetivos.",
      "values": "Sí o No",
      "advice": null
     },
     {
      "label": "Puntuación para \"pagar ronda\"",
      "kind": "number",
      "on": false,
      "value": "200",
      "help": "Puntuación >= 200 en Degollina invita a una ronda.",
      "values": "de 0 a 500",
      "advice": null
     },
     {
      "label": "MPR",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Muestra el MPR junto a los nombres de los jugadores.",
      "values": "Sí o No",
      "advice": null
     },
     {
      "label": "Diana colorizada",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Sí o No",
      "advice": null
     },
     {
      "label": "Mostrar el segmento acertado",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Sí o No",
      "advice": null
     }
    ]
   },
   "it": {
    "description": "Cricket classico.\n\nChiudi i numeri prima degli avversari e ottieni\nil punteggio più alto.\n-----\nColpisci i numeri 15-20 e il Bull 3 volte per aprirli e chiuderli.\nFai punti sui numeri aperti finché tutti i giocatori non li chiudono.\n\nOpzioni:\n- Visualizzazione: Classica o Moderna (predefinita).\n- Senso (Moderna): Verticale (una colonna per giocatore) o Orizzontale (una riga per giocatore).\n- Crazy: Gli obiettivi cambiano dopo l'apertura.\n- Cut-Throat (Punti agli avversari): I punti vengono aggiunti agli avversari.\n- Drink Score: Punteggio >= 200 in Cut-Throat offre un giro da bere.\n- Ordine rigido: Chiudi i bersagli in ordine (da 20 a Bull);\n  i segmenti sbagliati sottraggono punti.\n- No Score: Si gioca senza punti, vince il primo che chiude tutti i bersagli.\n- Gioco a squadre (numero pari di giocatori): squadre da 2 (con 4: 1 e 3 contro\n  2 e 4; con 6: 1-4, 2-5, 3-6). Senza Punteggi condivisi, un giocatore segna\n  punti solo su un numero chiuso anche dal suo compagno.\n- Punteggi condivisi: I membri della squadra condividono la tabella punti.\n- Handicap: Le squadre sono confrontate sull'MPR medio dei loro giocatori al\n  Cricket; le più deboli iniziano con 1 o 2 segni già messi su alcuni numeri,\n  secondo il distacco dalla squadra migliore.\n- MPR: Mostra il valore MPR accanto al nome del giocatore.\n ",
    "options": [
     {
      "label": "Tema",
      "kind": "list",
      "on": false,
      "value": "default",
      "help": "Il tema (colori, sfondi, suoni) usato durante questa partita. default: quello scelto per la macchina.",
      "values": "default, sombre o clair",
      "advice": null
     },
     {
      "label": "Visualizzazione",
      "kind": "list",
      "on": false,
      "value": "Moderna",
      "help": "Classica o Moderna (predefinita).",
      "values": "Classica o Moderna",
      "advice": null
     },
     {
      "label": "Orientamento",
      "kind": "list",
      "on": false,
      "value": "Verticale",
      "help": null,
      "values": "Verticale o Orizzontale",
      "advice": null
     },
     {
      "label": "Numero di turni",
      "kind": "number",
      "on": false,
      "value": "20",
      "help": null,
      "values": "da 1 a 99",
      "advice": null
     },
     {
      "label": "Crazy!",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Gli obiettivi cambiano dopo l'apertura.",
      "values": "Sì o No",
      "advice": null
     },
     {
      "label": "Punti agli avversari",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Sì o No",
      "advice": null
     },
     {
      "label": "Ordine rigido",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Chiudi i bersagli in ordine (da 20 a Bull); i segmenti sbagliati sottraggono punti.",
      "values": "Sì o No",
      "advice": null
     },
     {
      "label": "No Score",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Si gioca senza punti, vince il primo che chiude tutti i bersagli.",
      "values": "Sì o No",
      "advice": null
     },
     {
      "label": "Soglia \"Drink Score\"",
      "kind": "number",
      "on": false,
      "value": "200",
      "help": "Punteggio >= 200 in Cut-Throat offre un giro da bere.",
      "values": "da 0 a 500",
      "advice": null
     },
     {
      "label": "MPR",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": "Mostra il valore MPR accanto al nome del giocatore.",
      "values": "Sì o No",
      "advice": null
     },
     {
      "label": "Bersaglio colorato",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Sì o No",
      "advice": null
     },
     {
      "label": "Mostra il segmento colpito",
      "kind": "switch",
      "on": false,
      "value": "No",
      "help": null,
      "values": "Sì o No",
      "advice": null
     }
    ]
   },
   "nl": {
    "description": "Klassiek Cricket.\n\nSluit de vereiste getallen voor uw tegenstander en behaal de\nhoogste score.\n-----\nRicht minstens 3 keer op elk getal en de bull om ze te openen en te sluiten.\nScoor daarna punten zolang niet alle spelers ze ook gesloten hebben.\n\nOpties:\n- Weergave: Klassiek of Modern (standaard).\n- Richting (Modern): Verticaal (één kolom per speler) of Horizontaal (één regel per speler).\n- Crazy: De getallen veranderen zodra ze geopend zijn.\n- Cut Throat (Punten naar tegenstanders): Verhoogt de punten van tegenstanders.\n- Drink score (\"Trakteer\"): Als de score >= 200 is in Cut Throat, trakteert de speler.\n- Volgorde (Enculette): Verplichte volgorde: De doelen (20, 19, 18, 17, 16, 15 en Bull)\n  moeten strikt in deze volgorde worden gesloten, anders worden strafpunten afgetrokken.\n- No Score: Spelen zonder punten, wie als eerste alle doelen sluit, wint.\n- Teamspel (even aantal spelers): teams van 2 (met 4: 1 en 3 tegen 2 en 4;\n  met 6: 1-4, 2-5, 3-6). Zonder Scores delen scoort een speler alleen punten\n  op een getal dat zijn teamgenoot ook heeft gesloten.\n- Scores delen: Spelers van hetzelfde team delen hetzelfde scoreraster.\n- Handicap: De teams worden vergeleken op het gemiddelde Cricket-MPR van hun\n  spelers; de zwakkere beginnen met 1 of 2 marks al gezet op sommige getallen,\n  volgens hun verschil met het beste team.\n- MPR: Toont de MPR naast de naam van de speler.\n ",
    "options": [
     {
      "label": "Thema",
      "kind": "list",
      "on": false,
      "value": "default",
      "help": "Het thema (kleuren, achtergronden, geluiden) voor dit spel. default: het thema dat voor de kast is gekozen.",
      "values": "default, sombre of clair",
      "advice": null
     },
     {
      "label": "Weergave",
      "kind": "list",
      "on": false,
      "value": "Modern",
      "help": "Klassiek of Modern (standaard).",
      "values": "Klassiek of Modern",
      "advice": null
     },
     {
      "label": "Richting",
      "kind": "list",
      "on": false,
      "value": "Verticaal",
      "help": "Verticaal (één kolom per speler) of Horizontaal (één regel per speler).",
      "values": "Verticaal of Horizontaal",
      "advice": null
     },
     {
      "label": "Aantal rondes",
      "kind": "number",
      "on": false,
      "value": "20",
      "help": null,
      "values": "van 1 tot 99",
      "advice": null
     },
     {
      "label": "Crazy!",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": "De getallen veranderen zodra ze geopend zijn.",
      "values": "Ja of Nee",
      "advice": null
     },
     {
      "label": "Punten naar tegenstanders",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": null,
      "values": "Ja of Nee",
      "advice": null
     },
     {
      "label": "Vaste volgorde",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": "Verplichte volgorde: De doelen (20, 19, 18, 17, 16, 15 en Bull) moeten strikt in deze volgorde worden gesloten, anders worden strafpunten afgetrokken.",
      "values": "Ja of Nee",
      "advice": null
     },
     {
      "label": "No Score",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": "Spelen zonder punten, wie als eerste alle doelen sluit, wint.",
      "values": "Ja of Nee",
      "advice": null
     },
     {
      "label": "Score \"Trakteer op een drankje\"",
      "kind": "number",
      "on": false,
      "value": "200",
      "help": null,
      "values": "van 0 tot 500",
      "advice": null
     },
     {
      "label": "MPR",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": "Toont de MPR naast de naam van de speler.",
      "values": "Ja of Nee",
      "advice": null
     },
     {
      "label": "Gekleurd bord",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": null,
      "values": "Ja of Nee",
      "advice": null
     },
     {
      "label": "Geraakt segment tonen",
      "kind": "switch",
      "on": false,
      "value": "Nee",
      "help": null,
      "values": "Ja of Nee",
      "advice": null
     }
    ]
   }
  },
  "screens": {
   "players": {
    "title": "journey-editor-screen-players",
    "elements": {
     "title": "journey-editor-title",
     "tiles": "players-editor-tiles",
     "sets": "sets",
     "mode": "mode",
     "stats": "players-stats",
     "back": "back",
     "shake": "shake",
     "final": "continue",
     "column": "journey-setting-column"
    },
    "removable": [
     "title",
     "sets",
     "mode",
     "stats",
     "shake",
     "column"
    ],
    "buttons": [
     "back",
     "shake",
     "final"
    ],
    "first": "tiles"
   },
   "categories": {
    "title": "editor-screen-categories",
    "elements": {
     "title": "journey-editor-title",
     "panels": "journey-editor-panels",
     "back": "back",
     "column": "journey-setting-column"
    },
    "removable": [
     "title",
     "column"
    ],
    "buttons": [
     "back"
    ],
    "first": "panels"
   },
   "games": {
    "title": "editor-screen-games",
    "elements": {
     "head": "journey-editor-game",
     "rule": "journey-editor-rule",
     "row": "journey-editor-row",
     "back": "back",
     "choose": "choose-game",
     "column": "journey-setting-column"
    },
    "removable": [
     "rule",
     "column"
    ],
    "buttons": [
     "back",
     "choose"
    ],
    "first": "row"
   },
   "options": {
    "title": "editor-screen-options",
    "elements": {
     "title": "journey-editor-title",
     "panel": "choice-editor-options",
     "card": "choice-editor-option-card",
     "back": "back",
     "keep": "keep-settings",
     "favorite": "journey-favorite",
     "launch": "launch-game",
     "column": "journey-setting-column"
    },
    "removable": [
     "title",
     "card",
     "keep",
     "favorite",
     "column"
    ],
    "buttons": [
     "back",
     "keep",
     "favorite",
     "launch"
    ],
    "first": "panel"
   }
  },
  "veils": [
   0,
   25,
   50,
   75,
   100,
   125,
   150,
   200
  ],
  "decors": [
   "game",
   "theme",
   "image",
   "none"
  ],
  "columnSizes": {
   "landscape": [
    300,
    200,
    600
   ],
   "portrait": [
    190,
    170,
    400
   ]
  },
  "layouts": {
   "journey": {
    "categories": "journey",
    "games": "journey",
    "options": "journey"
   },
   "cards": {
    "categories": "cards",
    "games": "cards",
    "options": "cards"
   },
   "tiles": {
    "categories": "tiles",
    "games": "cards",
    "options": "cards"
   }
  }
 },
 "cards": {
  "screens": {
   "categories": {
    "title": "editor-screen-categories",
    "elements": {
     "cards": "choice-editor-cards",
     "back": "back"
    },
    "removable": [],
    "buttons": [
     "back"
    ],
    "list": "cards",
    "details": null
   },
   "games": {
    "title": "editor-screen-games",
    "elements": {
     "list": "choice-editor-games",
     "details": "choice-editor-game-card",
     "note": "choice-editor-note",
     "back": "back",
     "choose": "choose-game"
    },
    "removable": [
     "note"
    ],
    "buttons": [
     "back",
     "choose"
    ],
    "list": "list",
    "details": "details"
   },
   "options": {
    "title": "editor-screen-options",
    "elements": {
     "title": "choice-editor-game-title",
     "list": "choice-editor-options",
     "details": "choice-editor-option-card",
     "back": "back",
     "keep": "keep-settings",
     "favorite": "add-favorite",
     "launch": "launch-game"
    },
    "removable": [
     "title"
    ],
    "buttons": [
     "back",
     "keep",
     "favorite",
     "launch"
    ],
    "list": "list",
    "details": "details"
   }
  },
  "limits": {
   "games": [
    1,
    10
   ],
   "options": [
    1,
    4
   ]
  },
  "columns": {
   "games": {
    "landscape": 5,
    "portrait": 3
   },
   "options": {
    "landscape": 2,
    "portrait": 1
   }
  },
  "places": {
   "categories": {
    "usual": {
     "landscape": {
      "cards": [
       0.05,
       0.21,
       0.9,
       0.59
      ]
     },
     "portrait": {
      "cards": [
       0.04,
       0.115,
       0.92,
       0.77
      ]
     }
    }
   },
   "games": {
    "usual": {
     "landscape": {
      "list": [
       0.036,
       0.191,
       0.563,
       0.69
      ],
      "details": [
       0.615,
       0.191,
       0.349,
       0.69
      ],
      "note": [
       0.036,
       0.903,
       0.563,
       0.065
      ],
      "back": [
       0.615,
       0.903,
       0.104,
       0.065
      ],
      "choose": [
       0.734,
       0.903,
       0.229,
       0.065
      ]
     },
     "portrait": {
      "list": [
       0.037,
       0.107,
       0.926,
       0.481
      ],
      "details": [
       0.037,
       0.599,
       0.926,
       0.302
      ],
      "note": [
       0.037,
       0.911,
       0.926,
       0.036
      ],
      "back": [
       0.037,
       0.958,
       0.315,
       0.031
      ],
      "choose": [
       0.389,
       0.958,
       0.574,
       0.031
      ]
     }
    },
    "wide": {
     "landscape": {
      "list": [
       0.036,
       0.191,
       0.927,
       0.69
      ]
     },
     "portrait": {
      "list": [
       0.037,
       0.107,
       0.926,
       0.794
      ]
     }
    }
   },
   "options": {
    "usual": {
     "landscape": {
      "title": [
       0.036,
       0.191,
       0.61,
       0.087
      ],
      "list": [
       0.036,
       0.294,
       0.61,
       0.577
      ],
      "details": [
       0.661,
       0.191,
       0.303,
       0.69
      ],
      "back": [
       0.036,
       0.903,
       0.12,
       0.065
      ],
      "keep": [
       0.177,
       0.903,
       0.24,
       0.065
      ],
      "favorite": [
       0.438,
       0.903,
       0.24,
       0.065
      ],
      "launch": [
       0.724,
       0.903,
       0.24,
       0.065
      ]
     },
     "portrait": {
      "title": [
       0.037,
       0.107,
       0.926,
       0.05
      ],
      "list": [
       0.037,
       0.165,
       0.926,
       0.368
      ],
      "details": [
       0.037,
       0.542,
       0.926,
       0.338
      ],
      "keep": [
       0.037,
       0.896,
       0.454,
       0.036
      ],
      "favorite": [
       0.509,
       0.896,
       0.454,
       0.036
      ],
      "back": [
       0.037,
       0.948,
       0.315,
       0.036
      ],
      "launch": [
       0.389,
       0.948,
       0.574,
       0.036
      ]
     }
    },
    "wide": {
     "landscape": {
      "title": [
       0.036,
       0.191,
       0.927,
       0.087
      ],
      "list": [
       0.036,
       0.294,
       0.927,
       0.577
      ]
     },
     "portrait": {
      "title": [
       0.037,
       0.107,
       0.926,
       0.05
      ],
      "list": [
       0.037,
       0.165,
       0.926,
       0.715
      ]
     }
    }
   }
  }
 }
};
