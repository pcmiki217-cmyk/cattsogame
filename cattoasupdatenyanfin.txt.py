import tkinter as tk
from tkinter import simpledialog, messagebox
import random
import pyautogui
import json
import os


class CatAssistant:
    def __init__(self, speed=5):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "black")

        self.size = 120
        self.canvas = tk.Canvas(self.root, width=self.size, height=self.size, bg="black", highlightthickness=0)
        self.canvas.pack()

        # colore base
        self.cat_color = "gray"

        # --- disegno gatto ---
        self.body = self.canvas.create_oval(35, 60, 85, 110, fill=self.cat_color, outline="black")
        self.head = self.canvas.create_oval(30, 20, 90, 80, fill=self.cat_color, outline="black")
        self.ear_left = self.canvas.create_polygon(35, 40, 25, 10, 50, 25, fill="darkgray", outline="black")
        self.ear_right = self.canvas.create_polygon(85, 40, 95, 10, 70, 25, fill="darkgray", outline="black")
        self.eye_left = self.canvas.create_oval(45, 40, 55, 50, fill="black")
        self.eye_right = self.canvas.create_oval(65, 40, 75, 50, fill="black")
        self.nose = self.canvas.create_polygon(58, 55, 62, 63, 66, 55, fill="pink", outline="black")
        self.paw_left = self.canvas.create_oval(40, 100, 55, 115, fill=self.cat_color, outline="black")
        self.paw_right = self.canvas.create_oval(65, 100, 80, 115, fill=self.cat_color, outline="black")
        self.tail = self.canvas.create_line(85, 90, 110, 70, 115, 40, width=8, fill=self.cat_color, smooth=True)

        # monete
        self.coin_label = self.canvas.create_text(60, 5, text="💰 0", fill="yellow", font=("Arial", 10, "bold"))

        # bottone salvataggio
        self.save_button = tk.Button(self.root, text="💾", command=self.save_menu, bg="lightgray")
        self.save_button.place(x=self.size - 25, y=5, width=20, height=20)

        # inventario
        self.owned_clothes = []
        self.equipped_clothes = []
        self.skins = ["Gatto grigio"]
        self.current_skin = "Gatto grigio"
        self.nyan_coins = 0

        # eventi
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.do_drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.canvas.bind("<Double-Button-1>", self.open_inventory_clothes)  # vestiti
        self.canvas.bind("<Button-3>", self.open_shop)  # negozio
        self.root.bind("c", self.redeem_code)           # codici
        self.root.bind("a", self.open_inventory_skins)  # inventario skin
        self.root.bind("y", self.open_nyan_shop)        # nyan shop
        self.root.bind("w", self.convert_coins)         # convertitore

        # schermo
        self.screen_w, self.screen_h = pyautogui.size()

        # posizione iniziale
        self.x, self.y = random.randint(0, self.screen_w - self.size), random.randint(0, self.screen_h - self.size)
        self.dx = speed
        self.dy = speed
        self.coins = 0
        self.dragging = False

        # shop
        self.shop_items = ["🧣 Sciarpa", "😎 Occhiali", "👕 Maglietta", "👔 Cravatta", "🎩 Cappello", "👑 Corona"]
        self.shop_skins = {
            "Gatto grigio": "gray",
            "Gatto arancione": "orange",
            "Gatto nero": "black",
            "Gatto bianco": "white",
            "Gatto tigrato": "saddlebrown",
            "Gatto blu": "blue"
        }

        # codici
        self.codes = {
            "nyancatlimitedcode": {"type": "skin", "name": "Nyan Cat Limited", "color": "pink", "pattern": "brown_dots"}
        }

        self.move()
        self.root.mainloop()

    def move(self):
        if not self.dragging:
            self.x += self.dx
            self.y += self.dy
            bounced = False

            if self.x <= 0 or self.x + self.size >= self.screen_w:
                self.dx = -self.dx
                bounced = True
            if self.y <= 0 or self.y + self.size >= self.screen_h:
                self.dy = -self.dy
                bounced = True

            if bounced:
                self.coins += 10
                self.canvas.itemconfig(self.coin_label, text=f"💰 {self.coins}")

            self.root.geometry(f"{self.size}x{self.size}+{self.x}+{self.y}")

        # se attiva la skin Nyan Cat → disegna scia arcobaleno
        if self.current_skin == "Nyan Cat":
            self.draw_rainbow_trail()

        self.root.after(20, self.move)

    def draw_rainbow_trail(self):
        self.canvas.delete("trail")
        rainbow_colors = ["red", "orange", "yellow", "green", "blue", "purple"]
        for i, color in enumerate(rainbow_colors):
            self.canvas.create_rectangle(0, 90 + i*3, 40, 93 + i*3, fill=color, width=0, tags="trail")

    # --- codici ---
    def redeem_code(self, event=None):
        code = simpledialog.askstring("Codice segreto 🎁", "Inserisci un codice speciale:")
        if not code:
            return
        code = code.lower()
        if code in self.codes:
            reward = self.codes[code]
            if reward["type"] == "skin":
                if reward["name"] not in self.skins:
                    self.skins.append(reward["name"])
                messagebox.showinfo("Codice riscattato 🎉", f"Hai sbloccato la skin: {reward['name']}!\nOra è nella tua collezione.")
        else:
            messagebox.showwarning("Errore", "Codice non valido!")

    # --- shop ---
    def open_shop(self, event=None):
        if self.coins < 100:
            messagebox.showinfo("Negozio 🛍️", f"Hai solo {self.coins} monete.\nTi servono almeno 100.")
            return
        choice = simpledialog.askstring("Negozio 🛍️", "Vuoi comprare:\n1) Vestiti 🎩 (100 monete)\n2) Skin 🐱 (200 monete)\n\nScrivi 1 o 2:")
        if choice == "1":
            self.buy_clothes()
        elif choice == "2":
            if self.coins >= 200:
                self.buy_skin()
            else:
                messagebox.showinfo("Negozio 🛍️", "Ti servono 200 monete per una skin!")

    def buy_clothes(self):
        self.coins -= 100
        self.canvas.itemconfig(self.coin_label, text=f"💰 {self.coins}")
        item = random.choice(self.shop_items)
        self.owned_clothes.append(item)
        messagebox.showinfo("Vestito nuovo 👗", f"Hai trovato: {item}!")

    def buy_skin(self):
        self.coins -= 200
        self.canvas.itemconfig(self.coin_label, text=f"💰 {self.coins}")
        name, color = random.choice(list(self.shop_skins.items()))
        if name not in self.skins:
            self.skins.append(name)
        self.set_skin(color)
        self.current_skin = name
        messagebox.showinfo("Nuova skin 🐱", f"Hai sbloccato: {name}!")

    # --- inventari ---
    def open_inventory_clothes(self, event=None):
        if not self.owned_clothes:
            messagebox.showinfo("Inventario 🎒", "Non hai ancora vestiti!")
            return
        text = "I tuoi vestiti:\n"
        for i, item in enumerate(self.owned_clothes, start=1):
            status = "✅ equip" if item in self.equipped_clothes else "❌"
            text += f"{i}) {item} {status}\n"
        choice = simpledialog.askinteger("Inventario vestiti 🎒", text + "\nScrivi il numero per equip/disequip:")
        if choice and 1 <= choice <= len(self.owned_clothes):
            item = self.owned_clothes[choice - 1]
            if item in self.equipped_clothes:
                self.equipped_clothes.remove(item)
            else:
                self.equipped_clothes.append(item)
            self.redraw_clothes()

    def open_inventory_skins(self, event=None):
        if not self.skins:
            messagebox.showinfo("Inventario skin 🐱", "Non hai ancora skin!")
            return
        text = "Le tue skin:\n"
        for i, name in enumerate(self.skins, start=1):
            status = "✅ attiva" if name == self.current_skin else "❌"
            text += f"{i}) {name} {status}\n"
        choice = simpledialog.askinteger("Inventario skin 🐱", text + "\nScrivi il numero per attivare la skin:")
        if choice and 1 <= choice <= len(self.skins):
            skin = self.skins[choice - 1]
            if skin in self.shop_skins:
                self.set_skin(self.shop_skins[skin])
                self.current_skin = skin
            elif skin == "Nyan Cat Limited":
                self.set_skin("pink", "brown_dots")
                self.current_skin = skin
            elif skin == "Nyan Cat":
                self.current_skin = "Nyan Cat"

    # --- grafica ---
    def set_skin(self, color, pattern=None):
        self.cat_color = color
        for part in [self.body, self.head, self.paw_left, self.paw_right]:
            self.canvas.itemconfig(part, fill=color)
        self.canvas.itemconfig(self.tail, fill=color)
        self.canvas.itemconfig(self.ear_left, fill=color)
        self.canvas.itemconfig(self.ear_right, fill=color)

        # rimuovi eventuali pattern vecchi
        self.canvas.delete("skin_pattern")
        if pattern == "brown_dots":
            for _ in range(10):
                x = random.randint(35, 85)
                y = random.randint(20, 100)
                self.canvas.create_oval(x, y, x+5, y+5, fill="brown", tags="skin_pattern")

    def redraw_clothes(self):
        self.canvas.delete("clothes")

        if "🧣 Sciarpa" in self.equipped_clothes:
            self.canvas.create_rectangle(40, 70, 80, 80, fill="red", tags="clothes")

        if "😎 Occhiali" in self.equipped_clothes:
            self.canvas.create_rectangle(42, 42, 55, 48, outline="black", tags="clothes")
            self.canvas.create_rectangle(65, 42, 78, 48, outline="black", tags="clothes")
            self.canvas.create_line(55, 45, 65, 45, tags="clothes")

        if "👕 Maglietta" in self.equipped_clothes:
            self.canvas.create_rectangle(35, 80, 85, 100, fill="blue", tags="clothes")

        if "👔 Cravatta" in self.equipped_clothes:
            self.canvas.create_rectangle(57, 63, 63, 90, fill="purple", tags="clothes")

        if "🎩 Cappello" in self.equipped_clothes:
            self.canvas.create_rectangle(40, 15, 80, 25, fill="black", tags="clothes")
            self.canvas.create_rectangle(50, 0, 70, 15, fill="black", tags="clothes")

        if "👑 Corona" in self.equipped_clothes:
            self.canvas.create_polygon(40, 20, 50, 0, 60, 20, 70, 0, 80, 20,
                                       fill="gold", outline="black", tags="clothes")

    # --- Nyan Shop ---
    def open_nyan_shop(self, event=None):
        choice = simpledialog.askstring("Nyan Shop 🌈", f"Hai {self.nyan_coins} nyan coin.\n\n"
                                                       "1) Orecchie rosa (100)\n"
                                                       "2) Scia arcobaleno (500)\n"
                                                       "3) Skin Nyan Cat (1000)\n\nScrivi 1, 2 o 3:")
        if choice == "1" and self.nyan_coins >= 100:
            self.ear_left = self.canvas.create_polygon(35, 40, 25, 10, 50, 25, fill="pink", outline="black")
            self.ear_right = self.canvas.create_polygon(85, 40, 95, 10, 70, 25, fill="pink", outline="black")
            self.nyan_coins -= 100
        elif choice == "2" and self.nyan_coins >= 500:
            self.current_skin = "Nyan Cat"
            self.nyan_coins -= 500
        elif choice == "3" and self.nyan_coins >= 1000:
            if "Nyan Cat" not in self.skins:
                self.skins.append("Nyan Cat")
            self.current_skin = "Nyan Cat"
            self.nyan_coins -= 1000
        else:
            messagebox.showinfo("Nyan Shop 🌈", "Non hai abbastanza nyan coin!")

    def convert_coins(self, event=None):
        if self.coins >= 250:
            self.coins -= 250
            self.nyan_coins += 1
            self.canvas.itemconfig(self.coin_label, text=f"💰 {self.coins}")
            messagebox.showinfo("Convertitore 🌈", f"Hai {self.nyan_coins} nyan coin!")
        else:
            messagebox.showinfo("Convertitore 🌈", "Ti servono almeno 250 monete!")

    # --- drag ---
    def start_drag(self, event):
        self.dragging = True
        self.offset_x = event.x
        self.offset_y = event.y

    def do_drag(self, event):
        self.x = self.root.winfo_x() + event.x - self.offset_x
        self.y = self.root.winfo_y() + event.y - self.offset_y
        self.root.geometry(f"{self.size}x{self.size}+{self.x}+{self.y}")

    def stop_drag(self, event):
        self.dragging = False

    # --- salvataggio ---
    def save_menu(self):
        choice = simpledialog.askstring("Salvataggio 💾",
                                        "Vuoi:\n1) Salvare\n2) Caricare\n\nScrivi 1 o 2:")
        if choice == "1":
            self.save_game()
        elif choice == "2":
            self.load_game()

    def save_game(self):
        data = {
            "coins": self.coins,
            "nyan_coins": self.nyan_coins,
            "clothes": self.owned_clothes,
            "equipped_clothes": self.equipped_clothes,
            "skins": self.skins,
            "current_skin": self.current_skin
        }
        with open("cat_save.json", "w") as f:
            json.dump(data, f)
        messagebox.showinfo("Salvataggio 💾", "Progressi salvati!")

    def load_game(self):
        if not os.path.exists("cat_save.json"):
            messagebox.showwarning("Errore", "Nessun salvataggio trovato!")
            return
        with open("cat_save.json", "r") as f:
            data = json.load(f)
        self.coins = data.get("coins", 0)
        self.nyan_coins = data.get("nyan_coins", 0)
        self.owned_clothes = data.get("clothes", [])
        self.equipped_clothes = data.get("equipped_clothes", [])
        self.skins = data.get("skins", ["Gatto grigio"])
        self.current_skin = data.get("current_skin", "Gatto grigio")
        self.canvas.itemconfig(self.coin_label, text=f"💰 {self.coins}")
        self.redraw_clothes()
        messagebox.showinfo("Caricamento 💾", "Progressi caricati!")


if __name__ == "__main__":
    CatAssistant(speed=6)
