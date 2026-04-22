"""
Emojoy - Quick emoji picker with global hotkey
"""

import json
import sys
import threading
import tkinter as tk
from pathlib import Path

import pyperclip
import pystray
from PIL import Image, ImageDraw
from pynput import keyboard
from pynput.keyboard import Key

# Config
CONFIG_DIR = Path.home() / ".emojoy"
CONFIG_FILE = CONFIG_DIR / "config.json"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

def load_config():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {'hotkey': {'type': 'special', 'key': 'scroll_lock', 'vk': 145}, 'theme': 'terminal'}

# Themes
THEMES = {
    'terminal': {
        'bg': '#1a1a2e',
        'secondary': '#16213e',
        'grid_bg': '#0d1117',
        'fg': 'white',
        'accent': '#00d9ff',
        'accent_fg': '#1a1a2e',
    },
    'classic': {
        'bg': '#f5f5f5',
        'secondary': '#e0e0e0',
        'grid_bg': '#ffffff',
        'fg': '#333333',
        'accent': '#4a90d9',
        'accent_fg': 'white',
    },
    'midnight': {
        'bg': '#1e1e2e',
        'secondary': '#313244',
        'grid_bg': '#181825',
        'fg': '#cdd6f4',
        'accent': '#cba6f7',
        'accent_fg': '#1e1e2e',
    }
}

def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

# Emoji data with searchable names
EMOJI_DATA = {
    "smileys": {
        "emojis": "😀😃😄😁😅😂🤣😊😇🙂🙃😉😌😍🥰😘😗😙😚😋😛😜🤪😝🤑🤗🤭🤫🤔🤐🤨😐😑😶😏😒🙄😬🤥😔😪🤤😴😷🤒🤕🤢🤮🤧🥵🥶🥴😵🤯🤠🥳🥸😎🤓🧐😕😟🙁☹️😮😯😲😳🥺😦😧😨😰😥😢😭😱😖😣😞😓😩😫🥱😤😡😠🤬",
        "keywords": ["smile", "happy", "laugh", "joy", "face", "grin", "lol", "haha", "sad", "cry", "angry", "love", "heart eyes", "kiss", "wink", "cool", "nerd", "sick", "hot", "cold", "mind blown", "party", "think", "meh", "eye roll", "sleep", "tired", "worried", "scared", "shock", "surprised"]
    },
    "gestures": {
        "emojis": "👋🤚🖐️✋🖖👌🤌🤏✌️🤞🤟🤘🤙👈👉👆🖕👇☝️👍👎✊👊🤛🤜👏🙌👐🤲🤝🙏✍️💅🤳💪🦾🦿🦵🦶👂🦻👃🧠🫀🫁🦷🦴👀👁️👅👄",
        "keywords": ["wave", "hand", "point", "thumbs up", "thumbs down", "clap", "pray", "fist", "punch", "ok", "peace", "rock", "call", "muscle", "strong", "flex", "brain", "eye", "ear", "nose", "tongue", "lips", "finger", "middle finger"]
    },
    "people": {
        "emojis": "👶🧒👦👧🧑👱👨🧔👩🧓👴👵🙍🙎🙅🙆💁🙋🧏🙇🤦🤷👮🕵️💂🥷👷🤴👸👳👲🧕🤵👰🤰🤱👼🎅🤶🦸🦹🧙🧚🧛🧜🧝🧞🧟💆💇🚶🧍🧎🏃💃🕺👯🧖🧗🤸🏌️🏇⛷️🏂",
        "keywords": ["person", "man", "woman", "boy", "girl", "baby", "old", "shrug", "facepalm", "bow", "police", "ninja", "prince", "princess", "santa", "superhero", "wizard", "fairy", "vampire", "mermaid", "elf", "zombie", "dance", "run", "walk"]
    },
    "animals": {
        "emojis": "🐶🐱🐭🐹🐰🦊🐻🐼🐨🐯🦁🐮🐷🐸🐵🙈🙉🙊🐒🐔🐧🐦🐤🐣🐥🦆🦅🦉🦇🐺🐗🐴🦄🐝🐛🦋🐌🐞🐜🦟🦗🕷️🦂🐢🐍🦎🦖🦕🐙🦑🦐🦞🦀🐡🐠🐟🐬🐳🐋🦈🐊🐅🐆🦓🦍🦧🐘🦛🦏🐪🐫🦒🦘🐃🐂🐄🐎🐖🐏🐑🦙🐐🦌🐕🐩🦮🐈🐓🦃🦚🦜🦢🦩🕊️🐇🦝🦨🦡🦦🦥🐁🐀🐿️🦔🐾🐉🐲",
        "keywords": ["dog", "cat", "mouse", "rabbit", "fox", "bear", "panda", "koala", "tiger", "lion", "cow", "pig", "frog", "monkey", "chicken", "penguin", "bird", "owl", "bat", "wolf", "horse", "unicorn", "bee", "butterfly", "turtle", "snake", "fish", "whale", "shark", "elephant", "dinosaur", "dragon"]
    },
    "nature": {
        "emojis": "🌵🎄🌲🌳🌴🌱🌿☘️🍀🎍🎋🍃🍂🍁🍄🐚🌾💐🌷🌹🥀🌺🌸🌼🌻🌞🌝🌛🌜🌚🌕🌖🌗🌘🌑🌒🌓🌔🌙🌎🌍🌏🪐💫⭐🌟✨⚡☄️💥🔥🌪️🌈☀️🌤️⛅🌥️☁️🌦️🌧️⛈️🌩️🌨️❄️☃️⛄🌬️💨💧💦☔☂️🌊🌫️",
        "keywords": ["tree", "plant", "flower", "rose", "sun", "moon", "star", "earth", "planet", "fire", "water", "rain", "snow", "cloud", "rainbow", "lightning", "tornado", "leaf", "clover", "mushroom", "cactus", "christmas"]
    },
    "food": {
        "emojis": "🍏🍎🍐🍊🍋🍌🍉🍇🍓🫐🍈🍒🍑🥭🍍🥥🥝🍅🍆🥑🥦🥬🥒🌶️🫑🌽🥕🫒🧄🧅🥔🍠🥐🥯🍞🥖🥨🧀🥚🍳🧈🥞🧇🥓🥩🍗🍖🦴🌭🍔🍟🍕🫓🥪🥙🧆🌮🌯🫔🥗🥘🫕🥫🍝🍜🍲🍛🍣🍱🥟🦪🍤🍙🍚🍘🍥🥠🥮🍢🍡🍧🍨🍦🥧🧁🍰🎂🍮🍭🍬🍫🍿🍩🍪🌰🥜🍯🥛🍼🫖☕🍵🧃🥤🧋🍶🍺🍻🥂🍷🥃🍸🍹🧉🍾🧊🥄🍴🍽️🥣🥡🥢🧂",
        "keywords": ["apple", "fruit", "banana", "orange", "pizza", "burger", "fries", "taco", "sushi", "rice", "noodles", "bread", "cheese", "egg", "meat", "chicken", "steak", "salad", "soup", "cake", "ice cream", "cookie", "chocolate", "candy", "coffee", "tea", "beer", "wine", "drink", "food"]
    },
    "activities": {
        "emojis": "⚽🏀🏈⚾🥎🎾🏐🏉🥏🎱🪀🏓🏸🏒🏑🥍🏏🪃🥅⛳🪁🏹🎣🤿🥊🥋🎽🛹🛼🛷⛸️🥌🎿⛷️🏂🪂🏋️🤼🤸🤺⛹️🤾🏌️🏇🧘🧗🚵🚴🏆🥇🥈🥉🏅🎖️🏵️🎗️🎫🎟️🎪🤹🎭🩰🎨🎬🎤🎧🎼🎹🥁🪘🎷🎺🎸🪕🎻🎲♟️🎯🎳🎮🎰🧩",
        "keywords": ["sport", "soccer", "football", "basketball", "baseball", "tennis", "golf", "ski", "snowboard", "swim", "box", "trophy", "medal", "winner", "game", "video game", "music", "guitar", "piano", "drum", "art", "paint", "movie", "theater", "yoga", "climb"]
    },
    "travel": {
        "emojis": "🚗🚕🚙🚌🚎🏎️🚓🚑🚒🚐🛻🚚🚛🚜🦯🦽🦼🛴🚲🛵🏍️🛺🚨🚔🚍🚘🚖🚡🚠🚟🚃🚋🚞🚝🚄🚅🚈🚂🚆🚇🚊🚉✈️🛫🛬🛩️💺🛰️🚀🛸🚁🛶⛵🚤🛥️🛳️⛴️🚢⚓🪝⛽🚧🚦🚥🚏🗺️🗿🗽🗼🏰🏯🏟️🎡🎢🎠⛲⛱️🏖️🏝️🏜️🌋⛰️🏔️🗻🏕️⛺🛖🏠🏡🏘️🏚️🏗️🏭🏢🏬🏣🏤🏥🏦🏨🏪🏫🏩💒🏛️⛪🕌🕍🛕🕋⛩️🛤️🛣️🗾🎑🏞️🌅🌄🌠🎇🎆🌇🌆🏙️🌃🌌🌉🌁",
        "keywords": ["car", "taxi", "bus", "truck", "bike", "motorcycle", "train", "plane", "airplane", "rocket", "ship", "boat", "helicopter", "travel", "vacation", "beach", "mountain", "camping", "tent", "house", "building", "city", "castle", "church", "sunset", "sunrise"]
    },
    "objects": {
        "emojis": "⌚📱📲💻⌨️🖥️🖨️🖱️🖲️🕹️🗜️💽💾💿📀📼📷📸📹🎥📽️🎞️📞☎️📟📠📺📻🎙️🎚️🎛️🧭⏱️⏲️⏰🕰️⌛⏳📡🔋🔌💡🔦🕯️🪔🧯🛢️💸💵💴💶💷🪙💰💳💎⚖️🪜🧰🪛🔧🔨⚒️🛠️⛏️🪚🔩⚙️🪤🧱⛓️🧲🔫💣🧨🪓🔪🗡️⚔️🛡️🚬⚰️🪦⚱️🏺🔮📿🧿💈⚗️🔭🔬🕳️🩹🩺💊💉🩸🧬🦠🧫🧪🌡️🧹🪠🧺🧻🚽🚰🚿🛁🛀🧼🪥🪒🧽🪣🧴🛎️🔑🗝️🚪🪑🛋️🛏️🛌🧸🪆🖼️🪞🪟🛍️🛒🎁🎈🎏🎀🪄🪅🎊🎉🎎🏮🎐🧧✉️📩📨📧💌📥📤📦🏷️🪧📪📫📬📭📮📯📜📃📄📑🧾📊📈📉🗒️🗓️📆📅🗑️📇🗃️🗳️🗄️📋📁📂🗂️🗞️📰📓📔📒📕📗📘📙📚📖🔖🧷🔗📎🖇️📐📏🧮📌📍✂️🖊️🖋️✒️🖌️🖍️📝✏️🔍🔎🔏🔐🔒🔓",
        "keywords": ["phone", "computer", "laptop", "keyboard", "camera", "tv", "radio", "clock", "watch", "money", "cash", "credit card", "diamond", "tool", "hammer", "wrench", "gun", "bomb", "knife", "sword", "pill", "medicine", "key", "lock", "door", "chair", "bed", "gift", "present", "balloon", "book", "mail", "email", "scissors", "pen", "pencil"]
    },
    "symbols": {
        "emojis": "❤️🧡💛💚💙💜🖤🤍🤎💔❤️‍🔥❤️‍🩹❣️💕💞💓💗💖💘💝💟☮️✝️☪️🕉️☸️✡️🔯🕎☯️☦️🛐⛎♈♉♊♋♌♍♎♏♐♑♒♓🆔⚛️🉑☢️☣️📴📳🈶🈚🈸🈺🈷️✴️🆚💮🉐㊙️㊗️🈴🈵🈹🈲🅰️🅱️🆎🆑🅾️🆘❌⭕🛑⛔📛🚫💯💢♨️🚷🚯🚳🚱🔞📵🚭❗❕❓❔‼️⁉️🔅🔆〽️⚠️🚸🔱⚜️🔰♻️✅🈯💹❇️✳️❎🌐💠Ⓜ️🌀💤🏧🚾♿🅿️🛗🈳🈂️🛂🛃🛄🛅🚹🚺🚼⚧🚻🚮🎦📶🈁🔣ℹ️🔤🔡🔠🆖🆗🆙🆒🆕🆓0️⃣1️⃣2️⃣3️⃣4️⃣5️⃣6️⃣7️⃣8️⃣9️⃣🔟🔢#️⃣*️⃣⏏️▶️⏸️⏯️⏹️⏺️⏭️⏮️⏩⏪⏫⏬◀️🔼🔽➡️⬅️⬆️⬇️↗️↘️↙️↖️↕️↔️↪️↩️⤴️⤵️🔀🔁🔂🔄🔃🎵🎶➕➖➗✖️♾️💲💱™️©️®️👁️‍🗨️🔚🔙🔛🔝🔜〰️➰➿✔️☑️🔘🔴🟠🟡🟢🔵🟣⚫⚪🟤🔺🔻🔸🔹🔶🔷🔳🔲▪️▫️◾◽◼️◻️🟥🟧🟨🟩🟦🟪⬛⬜🟫🔈🔇🔉🔊🔔🔕📣📢💬💭🗯️♠️♣️♥️♦️🃏🎴🀄🕐🕑🕒🕓🕔🕕🕖🕗🕘🕙🕚🕛🕜🕝🕞🕟🕠🕡🕢🕣🕤🕥🕦🕧",
        "keywords": ["heart", "love", "red", "orange", "yellow", "green", "blue", "purple", "black", "white", "broken heart", "peace", "religion", "zodiac", "aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces", "yes", "no", "check", "x", "warning", "stop", "arrow", "play", "pause", "music", "plus", "minus", "circle", "square", "triangle"]
    },
    "flags": {
        "emojis": "🏳️🏴🏴‍☠️🏁🚩🎌🏳️‍🌈🏳️‍⚧️🇺🇸🇬🇧🇨🇦🇦🇺🇯🇵🇰🇷🇨🇳🇮🇳🇧🇷🇲🇽🇫🇷🇩🇪🇮🇹🇪🇸🇷🇺🇺🇦🇵🇱🇳🇱🇧🇪🇨🇭🇦🇹🇸🇪🇳🇴🇩🇰🇫🇮🇮🇪🇵🇹🇬🇷🇹🇷🇮🇱🇸🇦🇦🇪🇪🇬🇿🇦🇳🇬🇰🇪🇹🇭🇻🇳🇮🇩🇵🇭🇲🇾🇸🇬🇳🇿🇦🇷🇨🇴🇨🇱🇵🇪🇻🇪",
        "keywords": ["flag", "country", "usa", "america", "uk", "britain", "canada", "australia", "japan", "korea", "china", "india", "brazil", "mexico", "france", "germany", "italy", "spain", "russia", "ukraine", "rainbow", "pride", "pirate"]
    }
}


class Emojoy:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.window = None
        self.settings_window = None
        self.current_category = "smileys"
        self.capturing_hotkey = False

        # Load config
        self.config = load_config()
        self.hotkey = self.config.get('hotkey', {'type': 'special', 'key': 'scroll_lock', 'vk': 145})
        self.theme_name = self.config.get('theme', 'terminal')
        self.theme = THEMES.get(self.theme_name, THEMES['terminal'])

        self._start_listener()
        self._create_tray()

        print("Emojoy running. Press", self._get_hotkey_display(), "to toggle.")

    def _start_listener(self):
        self.listener = keyboard.Listener(on_release=self._on_key)
        self.listener.start()

    def _on_key(self, key):
        if self.capturing_hotkey:
            self.root.after(0, lambda: self._capture_hotkey(key))
            return

        if self._key_matches_hotkey(key):
            self.root.after(0, self.toggle_window)

    def _key_matches_hotkey(self, key):
        hk = self.hotkey
        if hk['type'] == 'special':
            if hasattr(key, 'name') and key.name == hk['key']:
                return True
            if hasattr(key, 'vk') and key.vk == hk.get('vk'):
                return True
            try:
                if key == getattr(Key, hk['key'], None):
                    return True
            except:
                pass
        elif hk['type'] == 'char':
            if hasattr(key, 'char') and key.char == hk['key']:
                return True
        return False

    def _get_hotkey_display(self):
        hk = self.hotkey
        key_name = hk.get('key', 'scroll_lock')
        pretty = {
            'alt_gr': 'Right Alt',
            'alt_l': 'Left Alt',
            'ctrl_l': 'Left Ctrl',
            'ctrl_r': 'Right Ctrl',
            'scroll_lock': 'Scroll Lock',
            'pause': 'Pause',
            'insert': 'Insert',
            'num_lock': 'Num Lock',
        }
        if hk['type'] == 'special':
            return pretty.get(key_name, key_name.replace('_', ' ').title())
        else:
            return key_name.upper() if len(key_name) == 1 else key_name

    def toggle_window(self):
        if self.window and self.window.winfo_viewable():
            self.window.withdraw()
        else:
            self.show_window()

    def show_window(self):
        if self.window is None:
            self.create_window()
        else:
            self.refresh_emojis()
        self.window.deiconify()
        self.window.attributes('-topmost', False)
        self.window.attributes('-topmost', True)
        self.window.lift()
        self.window.focus_force()
        self.window.after(50, lambda: self.search_field.focus_set())

    def create_window(self):
        t = self.theme  # Shorthand

        self.window = tk.Toplevel(self.root)
        self.window.title("Emojoy")
        self.window.geometry("420x450")
        self.window.minsize(350, 350)
        self.window.configure(bg=t['bg'])
        self.window.attributes('-topmost', True)

        # Search bar
        search_frame = tk.Frame(self.window, bg=t['bg'])
        search_frame.pack(fill='x', padx=15, pady=(15, 10))

        self.search_field = tk.Entry(
            search_frame,
            font=('Consolas', 12),
            bg=t['secondary'],
            fg=t['fg'],
            insertbackground=t['fg'],
            relief='flat'
        )
        self.search_field.pack(fill='x', ipady=8)
        self.search_field.bind('<KeyRelease>', lambda e: self.do_search())

        # Category tabs
        self.cat_frame = tk.Frame(self.window, bg=t['bg'])
        self.cat_frame.pack(fill='x', padx=15, pady=(0, 10))

        categories = [
            ("😀", "smileys"),
            ("👋", "gestures"),
            ("👤", "people"),
            ("🐶", "animals"),
            ("🌸", "nature"),
            ("🍕", "food"),
            ("⚽", "activities"),
            ("🚗", "travel"),
            ("💡", "objects"),
            ("❤️", "symbols"),
            ("🏳️", "flags"),
        ]

        self.cat_buttons = {}
        for emoji, cat in categories:
            btn = tk.Button(
                self.cat_frame,
                text=emoji,
                font=('Segoe UI Emoji', 12),
                bg=t['secondary'] if cat != self.current_category else t['accent'],
                fg=t['fg'] if cat != self.current_category else t['accent_fg'],
                activebackground=t['accent'],
                relief='flat',
                cursor='hand2',
                width=2,
                command=lambda c=cat: self.switch_category(c)
            )
            btn.pack(side='left', padx=1)
            self.cat_buttons[cat] = btn

        # Emoji grid container
        self.emoji_container = tk.Frame(self.window, bg=t['bg'])
        self.emoji_container.pack(fill='both', expand=True, padx=15, pady=(0, 15))

        # Canvas for scrollable emoji grid
        self.canvas = tk.Canvas(self.emoji_container, bg=t['grid_bg'], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.emoji_container, orient='vertical', command=self.canvas.yview)
        self.emoji_frame = tk.Frame(self.canvas, bg=t['grid_bg'])

        self.emoji_frame.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.create_window((0, 0), window=self.emoji_frame, anchor='nw')
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        def on_mousewheel(e):
            self.canvas.yview_scroll(int(-1*(e.delta/120)), 'units')
        self.canvas.bind_all('<MouseWheel>', on_mousewheel)

        self.canvas.pack(side='left', fill='both', expand=True)
        self.scrollbar.pack(side='right', fill='y')

        self.refresh_emojis()

        self.window.bind('<Escape>', lambda e: self.window.withdraw())
        self.window.protocol("WM_DELETE_WINDOW", self.window.withdraw)

    def refresh_emojis(self, emojis=None):
        t = self.theme

        for widget in self.emoji_frame.winfo_children():
            widget.destroy()

        if emojis is None:
            emojis = EMOJI_DATA.get(self.current_category, {}).get("emojis", "")

        cols = 10
        for i, emoji in enumerate(emojis):
            btn = tk.Button(
                self.emoji_frame,
                text=emoji,
                font=('Segoe UI Emoji', 16),
                bg=t['grid_bg'],
                fg=t['fg'],
                activebackground=t['secondary'],
                relief='flat',
                cursor='hand2',
                width=2,
                height=1,
                command=lambda e=emoji: self.copy_emoji(e)
            )
            btn.grid(row=i//cols, column=i%cols, padx=1, pady=1)

    def switch_category(self, category):
        t = self.theme
        self.current_category = category
        for cat, btn in self.cat_buttons.items():
            if cat == category:
                btn.configure(bg=t['accent'], fg=t['accent_fg'])
            else:
                btn.configure(bg=t['secondary'], fg=t['fg'])
        self.search_field.delete(0, 'end')
        self.refresh_emojis()

    def do_search(self):
        query = self.search_field.get().strip().lower()
        if not query:
            self.refresh_emojis()
            return

        results = []
        for cat_name, cat_data in EMOJI_DATA.items():
            # Check if query matches category name or keywords
            matches_cat = query in cat_name.lower()
            matches_keywords = any(query in kw for kw in cat_data.get("keywords", []))

            if matches_cat or matches_keywords:
                # Add all emojis from matching category
                results.extend(list(cat_data["emojis"]))
            else:
                # Check individual keywords more specifically
                for kw in cat_data.get("keywords", []):
                    if query in kw:
                        results.extend(list(cat_data["emojis"]))
                        break

        # Remove duplicates while preserving order
        seen = set()
        unique_results = []
        for e in results:
            if e not in seen:
                seen.add(e)
                unique_results.append(e)

        self.refresh_emojis("".join(unique_results[:100]))

    def copy_emoji(self, emoji):
        pyperclip.copy(emoji)
        print(f"Copied: {emoji}")
        self.window.withdraw()

    # Settings window
    def _open_settings(self):
        if self.settings_window and self.settings_window.winfo_exists():
            self.settings_window.lift()
            return

        t = self.theme

        self.settings_window = tk.Toplevel(self.root)
        self.settings_window.title("Emojoy Settings")
        self.settings_window.geometry("280x200")
        self.settings_window.configure(bg=t['bg'])
        self.settings_window.attributes('-topmost', True)
        self.settings_window.resizable(False, False)

        # Center
        self.settings_window.update_idletasks()
        x = (self.settings_window.winfo_screenwidth() - 280) // 2
        y = (self.settings_window.winfo_screenheight() - 200) // 3
        self.settings_window.geometry(f"280x200+{x}+{y}")

        # Hotkey section
        tk.Label(
            self.settings_window,
            text="Hotkey",
            font=('Segoe UI', 12, 'bold'),
            bg=t['bg'],
            fg=t['fg']
        ).pack(pady=(20, 5))

        btn_frame = tk.Frame(self.settings_window, bg=t['bg'])
        btn_frame.pack()

        self.hotkey_label = tk.Label(
            btn_frame,
            text=self._get_hotkey_display(),
            font=('Segoe UI', 11),
            bg=t['bg'],
            fg=t['fg'],
            width=12
        )
        self.hotkey_label.pack(side='left', padx=10)

        self.capture_btn = tk.Button(
            btn_frame,
            text="Press to set",
            font=('Segoe UI', 10),
            bg=t['secondary'],
            fg=t['fg'],
            activebackground=t['accent'],
            relief='flat',
            cursor='hand2',
            command=self._start_capture
        )
        self.capture_btn.pack(side='left', padx=10)

        # Theme section
        tk.Label(
            self.settings_window,
            text="Theme",
            font=('Segoe UI', 12, 'bold'),
            bg=t['bg'],
            fg=t['fg']
        ).pack(pady=(20, 5))

        theme_frame = tk.Frame(self.settings_window, bg=t['bg'])
        theme_frame.pack()

        self.theme_var = tk.StringVar(value=self.theme_name)
        theme_names = list(THEMES.keys())

        for theme_name in theme_names:
            rb = tk.Radiobutton(
                theme_frame,
                text=theme_name.title(),
                variable=self.theme_var,
                value=theme_name,
                font=('Segoe UI', 9),
                bg=t['bg'],
                fg=t['fg'],
                selectcolor=t['secondary'],
                activebackground=t['bg'],
                activeforeground=t['fg'],
                command=self._apply_theme
            )
            rb.pack(side='left', padx=8)

        self.settings_window.protocol("WM_DELETE_WINDOW", self._close_settings)

    def _apply_theme(self):
        """Apply selected theme."""
        new_theme = self.theme_var.get()
        if new_theme != self.theme_name:
            self.theme_name = new_theme
            self.theme = THEMES[new_theme]
            self.config['theme'] = new_theme
            save_config(self.config)

            # Recreate windows with new theme
            if self.window:
                self.window.destroy()
                self.window = None
            if self.settings_window:
                self.settings_window.destroy()
                self.settings_window = None
                # Reopen settings with new theme
                self.root.after(100, self._open_settings)

    def _start_capture(self):
        self.capturing_hotkey = True
        self.capture_btn.configure(text="Press a key...", state='disabled')
        self.hotkey_label.configure(text="...")

    def _capture_hotkey(self, key):
        if not self.capturing_hotkey:
            return

        self.capturing_hotkey = False

        if hasattr(key, 'char') and key.char:
            new_hotkey = {'type': 'char', 'key': key.char}
        else:
            key_name = getattr(key, 'name', None) or str(key).split('.')[-1]
            vk = getattr(key, 'vk', None)
            new_hotkey = {'type': 'special', 'key': key_name}
            if vk:
                new_hotkey['vk'] = vk

        self.hotkey = new_hotkey
        self.config['hotkey'] = new_hotkey
        save_config(self.config)

        if self.settings_window and self.settings_window.winfo_exists():
            self.hotkey_label.configure(text=self._get_hotkey_display())
            self.capture_btn.configure(text="Press to set", state='normal')

        self._recreate_tray()

    def _close_settings(self):
        self.capturing_hotkey = False
        if self.settings_window:
            self.settings_window.destroy()
            self.settings_window = None

    # Tray icon
    def _build_tray_menu(self):
        return pystray.Menu(
            pystray.MenuItem("Emojoy", None, enabled=False),
            pystray.MenuItem(f"{self._get_hotkey_display()} to open", None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Open Picker", lambda: self.root.after(0, self.show_window)),
            pystray.MenuItem("Settings...", lambda: self.root.after(0, self._open_settings)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self._quit)
        )

    def _recreate_tray(self):
        if self.tray:
            self.tray.menu = self._build_tray_menu()

    def _create_tray(self):
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        # Smiley face icon
        draw.ellipse([8, 8, 56, 56], fill='#ffd93d', outline='#ffffff', width=2)
        draw.ellipse([20, 22, 28, 30], fill='#1a1a2e')  # Left eye
        draw.ellipse([36, 22, 44, 30], fill='#1a1a2e')  # Right eye
        draw.arc([20, 28, 44, 48], start=0, end=180, fill='#1a1a2e', width=3)  # Smile

        self.tray = pystray.Icon("Emojoy", img, "Emojoy", self._build_tray_menu())

    def _quit(self):
        if self.listener:
            self.listener.stop()
        if self.tray:
            self.tray.stop()
        self.root.destroy()
        sys.exit(0)

    def run(self):
        tray_thread = threading.Thread(target=lambda: self.tray.run(), daemon=True)
        tray_thread.start()
        self.root.mainloop()


if __name__ == "__main__":
    app = Emojoy()
    app.run()
