import customtkinter as ctk
import sqlite3
import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import requests
import threading


class NovaCommand(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("🛰️  steam games ")
        self.geometry("1280x850")
        ctk.set_appearance_mode("dark")

        # Kleurenpalet
        self.primary = "#3498db"
        self.secondary = "#2ecc71"
        self.danger = "#e74c3c"
        self.bg_black = "#050508"
        self.card_bg = "#0f111a"

        self.db_path = "steam_data.db"
        self.pico_ip = "192.168.1.100"
        self.running = False
        self.running_chat = False
        self.current_user = "Commander"

        self.configure(fg_color=self.bg_black)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.init_db()
        self._init_ui_structure()
        self.show_dashboard()

    def init_db(self):
        """Maakt alle tabellen aan met de juiste kolommen."""
        with sqlite3.connect(self.db_path) as conn:
            # Stats tabel
            conn.execute("""
                CREATE TABLE IF NOT EXISTS steam_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    game_name TEXT, 
                    score INTEGER, 
                    datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")
            # Berichten tabel (inclusief receiver)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    sender TEXT, 
                    receiver TEXT, 
                    message TEXT, 
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")
            # Vrienden tabel (moet 'name' kolom hebben)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS friends (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    name TEXT UNIQUE
                )""")
            conn.commit()

    def _init_ui_structure(self):
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color="#08080c")
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.sidebar, text="SOLID", font=("Orbitron", 36, "bold"), text_color=self.primary).pack(
            pady=(40, 5))

        self._menu_btn("📊 Dashboard", self.show_dashboard)
        self._menu_btn("🧠 AI Analytics", self.show_ai_report)
        self._menu_btn("⚙️ Database CRUD", self.show_crud_manager)
        self._menu_btn("👥 Friends", self.show_friends_manager)
        self._menu_btn("📡 IoT Gateway", self.show_hardware)
        self._menu_btn("💬 Chat Link", self.show_social_hub)

        ctk.CTkLabel(self.sidebar, text="SIMULATION ENGINES", font=("Arial", 10, "bold"), text_color="gray").pack(
            pady=(40, 5))
        self._menu_btn("🐍 Snake Neon", self.start_snake, self.secondary)
        self._menu_btn("🏓 Retro Pong", self.start_pong, self.primary)

        # Main Content
        self.main_frame = ctk.CTkFrame(self, corner_radius=25, fg_color=self.card_bg, border_width=1,
                                       border_color="#1c1e2e")
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=40, pady=30)

    def _menu_btn(self, text, cmd, color=None):
        btn = ctk.CTkButton(self.sidebar, text=text, command=cmd, font=("Arial", 13, "bold"), height=45,
                            corner_radius=10, fg_color=color if color else "transparent", hover_color="#1a1c2c",
                            anchor="w")
        btn.pack(padx=20, pady=8, fill="x")

    def clear_ui(self):
        self.running = False
        self.running_chat = False
        for w in self.container.winfo_children():
            w.destroy()

    # --- FRIENDS MANAGER ---
    def show_friends_manager(self):
        self.clear_ui()
        ctk.CTkLabel(self.container, text="COMMUNICATION REGISTRY", font=("Orbitron", 22, "bold"),
                     text_color=self.primary).pack(anchor="w")

        input_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        input_frame.pack(fill="x", pady=20)

        self.friend_entry = ctk.CTkEntry(input_frame, placeholder_text="Enter friend username...", width=300)
        self.friend_entry.pack(side="left", padx=(0, 10))
        ctk.CTkButton(input_frame, text="ADD FRIEND", fg_color=self.secondary, text_color="black",
                      command=self._add_friend).pack(side="left")

        self.friends_list = ctk.CTkScrollableFrame(self.container, fg_color="#08080c", corner_radius=15)
        self.friends_list.pack(fill="both", expand=True)
        self._refresh_friends_list()

    def _add_friend(self):
        name = self.friend_entry.get().strip()
        if name:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    conn.execute("INSERT INTO friends (name) VALUES (?)", (name,))
                self.friend_entry.delete(0, 'end')
                self._refresh_friends_list()
            except sqlite3.IntegrityError:
                pass

    def _refresh_friends_list(self):
        for w in self.friends_list.winfo_children(): w.destroy()
        with sqlite3.connect(self.db_path) as conn:
            friends = conn.execute("SELECT id, name FROM friends").fetchall()

        for fid, name in friends:
            row = ctk.CTkFrame(self.friends_list, fg_color="#1a1c2e")  # Verwijder pady hier
            row.pack(fill="x", pady=5, padx=5)  # Zet pady hier (in de pack methode)
            ctk.CTkLabel(row, text=f"👤 {name}", font=("Arial", 14)).pack(side="left", padx=20)
            ctk.CTkButton(row, text="REMOVE", width=60, fg_color=self.danger,
                          command=lambda f=fid: self._delete_friend(f)).pack(side="right", padx=10)

    def _delete_friend(self, fid):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM friends WHERE id = ?", (fid,))
        self._refresh_friends_list()

    # --- CHAT HUB ---
    def show_social_hub(self):
        self.clear_ui()
        self.running_chat = True

        ctk.CTkLabel(self.container, text="NEURAL CHAT LINK", font=("Orbitron", 22, "bold"),
                     text_color=self.primary).pack(anchor="w")

        self.chat_display = ctk.CTkScrollableFrame(self.container, fg_color="#08080c", corner_radius=15, border_width=1,
                                                   border_color="#1c1e2e")
        self.chat_display.pack(fill="both", expand=True, pady=10)

        input_row = ctk.CTkFrame(self.container, fg_color="transparent")
        input_row.pack(fill="x", pady=10)

        # Haal actuele vriendenlijst op voor de selector
        with sqlite3.connect(self.db_path) as conn:
            friends_data = conn.execute("SELECT name FROM friends").fetchall()
            friends_list = ["Global"] + [f[0] for f in friends_data]

        self.target_selector = ctk.CTkOptionMenu(input_row, values=friends_list, width=120)
        self.target_selector.pack(side="left", padx=(0, 10))

        self.msg_entry = ctk.CTkEntry(input_row, placeholder_text="Enter transmission...", height=40)
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.msg_entry.bind("<Return>", lambda e: self._send_message())

        ctk.CTkButton(input_row, text="SEND", width=80, fg_color=self.primary, command=self._send_message).pack(
            side="right")

        self._refresh_chat_loop()

    def _refresh_chat_loop(self):
        if self.running_chat:
            self._refresh_chat_ui()
            self.after(2000, self._refresh_chat_loop)

    def _refresh_chat_ui(self):
        for w in self.chat_display.winfo_children(): w.destroy()
        with sqlite3.connect(self.db_path) as conn:
            msgs = conn.execute(
                "SELECT id, sender, receiver, message FROM messages ORDER BY id DESC LIMIT 20").fetchall()

        for mid, sender, receiver, msg in reversed(msgs):
            is_me = (sender == self.current_user)
            tag = f" -> {receiver}" if receiver != "Global" else ""
            row = ctk.CTkFrame(self.chat_display, fg_color="#1a1c2e" if is_me else "#111321", corner_radius=10)
            row.pack(fill="x", pady=5, padx=5)
            ctk.CTkLabel(row, text=f"{sender}{tag}: {msg}", wraplength=450).pack(side="left", padx=10, pady=5)
            if is_me:
                ctk.CTkButton(row, text="🗑️", width=30, fg_color="transparent", hover_color=self.danger,
                              command=lambda m=mid: self._delete_msg(m)).pack(side="right", padx=5)

    def _send_message(self):
        text = self.msg_entry.get()
        target = self.target_selector.get()
        if text.strip():
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("INSERT INTO messages (sender, receiver, message) VALUES (?, ?, ?)",
                             (self.current_user, target, text))
            self.msg_entry.delete(0, 'end')
            self._refresh_chat_ui()

    def _delete_msg(self, mid):
        with sqlite3.connect(self.db_path) as conn: conn.execute("DELETE FROM messages WHERE id = ?", (mid,))
        self._refresh_chat_ui()

    # --- ORIGINELE FUNCTIES (DASHBOARD & GAMES) ---
    def save_score(self, game, score):
        with sqlite3.connect(self.db_path) as conn: conn.execute(
            "INSERT INTO steam_stats (game_name, score) VALUES (?, ?)", (game, score))
        threading.Thread(target=self._send_iot_trigger, daemon=True).start()
        self.show_dashboard()

    def _send_iot_trigger(self):
        try:
            requests.get(f"http://{self.pico_ip}/score", timeout=0.5)
        except:
            pass

    def show_dashboard(self):
        self.clear_ui()
        ctk.CTkLabel(self.container, text="OPERATIONAL DASHBOARD", font=("Orbitron", 24, "bold")).pack(pady=20,
                                                                                                       anchor="w")
        with sqlite3.connect(self.db_path) as conn:
            data = conn.execute("SELECT game_name, score, datum FROM steam_stats ORDER BY id DESC LIMIT 6").fetchall()
        if not data:
            ctk.CTkLabel(self.container, text="No operational data found.", text_color="gray").pack(pady=50)
            return
        for g, s, d in data:
            row = ctk.CTkFrame(self.container, fg_color="#161826", height=50, corner_radius=10)
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=f"🎮 {g}", font=("Arial", 13, "bold")).pack(side="left", padx=20)
            ctk.CTkLabel(row, text=f"SCORE: {s}", text_color=self.secondary).pack(side="left", padx=30)
            ctk.CTkLabel(row, text=d, font=("Arial", 10), text_color="gray").pack(side="right", padx=20)

    def show_ai_report(self):
        self.clear_ui()
        ctk.CTkLabel(self.container, text="PREDICTIVE PERFORMANCE ANALYSIS", font=("Orbitron", 22, "bold")).pack(
            pady=10)
        with sqlite3.connect(self.db_path) as conn:
            data = conn.execute("SELECT score FROM steam_stats ORDER BY id ASC").fetchall()
            scores = [r[0] for r in data]
        if len(scores) >= 3:
            y = np.array(scores);
            X = np.array(range(len(scores))).reshape(-1, 1)
            model = LinearRegression().fit(X, y)
            next_pred = model.predict([[len(scores)]])[0]
            fig, ax = plt.subplots(figsize=(6, 3.5), dpi=100);
            fig.patch.set_facecolor(self.card_bg);
            ax.set_facecolor(self.card_bg)
            ax.plot(X, model.predict(X), color=self.primary, linewidth=2, label="Trend");
            ax.scatter(X, y, color=self.secondary, s=50);
            ax.tick_params(colors='white')
            canvas = FigureCanvasTkAgg(fig, master=self.container);
            canvas.draw();
            canvas.get_tk_widget().pack(pady=10)
            ctk.CTkLabel(self.container, text=f"PROJECTION: Next estimated score: {int(next_pred)}",
                         text_color=self.secondary, font=("Arial", 14, "bold")).pack()
        else:
            ctk.CTkLabel(self.container, text="Insufficient data (min. 3 points required)", font=("Arial", 14)).pack(
                pady=100)

    def show_crud_manager(self):
        self.clear_ui()
        scroll = ctk.CTkScrollableFrame(self.container, fg_color="transparent", label_text="DATABASE REGISTRY")
        scroll.pack(fill="both", expand=True)
        with sqlite3.connect(self.db_path) as conn:
            records = conn.execute("SELECT id, game_name, score FROM steam_stats ORDER BY id DESC").fetchall()
        for rid, name, score in records:
            row = ctk.CTkFrame(scroll, fg_color="#1a1c2e", corner_radius=8);
            row.pack(fill="x", pady=4, padx=10)
            name_entry = ctk.CTkEntry(row, width=150);
            name_entry.insert(0, name);
            name_entry.pack(side="left", padx=15, pady=8)
            ctk.CTkLabel(row, text=f"Score: {score}", width=100).pack(side="left")
            ctk.CTkButton(row, text="Update", width=60, fg_color="#34495e",
                          command=lambda r=rid, e=name_entry: self._update_record(r, e.get())).pack(side="right",
                                                                                                    padx=5)
            ctk.CTkButton(row, text="Delete", width=60, fg_color=self.danger,
                          command=lambda r=rid: self._delete_record(r)).pack(side="right", padx=5)

    def _update_record(self, rid, new_name):
        with sqlite3.connect(self.db_path) as conn: conn.execute("UPDATE steam_stats SET game_name = ? WHERE id = ?",
                                                                 (new_name, rid))
        self.show_crud_manager()

    def _delete_record(self, rid):
        with sqlite3.connect(self.db_path) as conn: conn.execute("DELETE FROM steam_stats WHERE id = ?", (rid,))
        self.show_crud_manager()

    def show_hardware(self):
        self.clear_ui()
        ctk.CTkLabel(self.container, text="IOT GATEWAY STATUS", font=("Orbitron", 22, "bold")).pack(pady=20)
        status_box = ctk.CTkFrame(self.container, fg_color="#161826", corner_radius=15);
        status_box.pack(padx=20, pady=20, fill="x")
        ctk.CTkLabel(status_box, text=f"ENDPOINT: {self.pico_ip}").pack(pady=10)
        ctk.CTkButton(self.container, text="TEST HARDWARE PING",
                      command=lambda: self.save_score("System Test", 0)).pack(pady=10)

    # --- GAMES (ONGEWIJZIGD) ---
    def _trigger_game_over(self, game_name, final_score):
        self.running = False
        self.canvas.create_rectangle(0, 0, 500, 500, fill="black", stipple="gray50")
        self.canvas.create_text(200, 180, text="GAME OVER", font=("Orbitron", 30, "bold"), fill=self.danger)
        btn = ctk.CTkButton(self.container, text="SAVE TO DATABASE", fg_color=self.secondary, text_color="black",
                            command=lambda: self.save_score(game_name, final_score))
        btn.pack(pady=20)

    def start_snake(self):
        self.clear_ui()
        self.canvas = ctk.CTkCanvas(self.container, width=400, height=400, bg="#050505", highlightthickness=0);
        self.canvas.pack(pady=10)
        self.snake, self.dir, self.food, self.score, self.running = [(20, 20)], "Right", (100, 100), 0, True
        self.bind_all("<Key>", self._snake_ctrl);
        self._run_snake()

    def _snake_ctrl(self, e):
        d = {"w": "Up", "s": "Down", "a": "Left", "d": "Right", "Up": "Up", "Down": "Down", "Left": "Left",
             "Right": "Right"}
        if e.keysym in d: self.dir = d[e.keysym]

    def _run_snake(self):
        if not self.running: return
        h_x, h_y = self.snake[0];
        m = {"Up": (0, -20), "Down": (0, 20), "Left": (-20, 0), "Right": (20, 0)}
        n = (h_x + m[self.dir][0], h_y + m[self.dir][1])
        if n[0] < 0 or n[0] >= 400 or n[1] < 0 or n[1] >= 400 or n in self.snake: self._trigger_game_over("Snake Neon",
                                                                                                          self.score); return
        self.snake.insert(0, n)
        if abs(h_x - self.food[0]) < 20 and abs(h_y - self.food[1]) < 20:
            self.score += 1;
            self.food = (random.randint(0, 19) * 20, random.randint(0, 19) * 20)
        else:
            self.snake.pop()
        self.canvas.delete("game")
        self.canvas.create_oval(self.food[0] + 4, self.food[1] + 4, self.food[0] + 16, self.food[1] + 16,
                                fill=self.danger, tags="game")
        for x, y in self.snake: self.canvas.create_rectangle(x + 2, y + 2, x + 18, y + 18, fill=self.secondary,
                                                             outline=self.secondary, tags="game")
        self.after(100, self._run_snake)

    def start_pong(self):
        self.clear_ui()
        self.canvas = ctk.CTkCanvas(self.container, width=500, height=300, bg="#050505", highlightthickness=0);
        self.canvas.pack(pady=10)
        self.p1, self.ball, self.vel, self.score, self.running = 120, [250, 150], [8, 8], 0, True
        self.bind_all("<Key>", self._pong_ctrl);
        self._run_pong()

    def _pong_ctrl(self, e):
        if e.keysym in ["w", "Up"] and self.p1 > 0: self.p1 -= 30
        if e.keysym in ["s", "Down"] and self.p1 < 240: self.p1 += 30

    def _run_pong(self):
        if not self.running: return
        self.ball[0] += self.vel[0];
        self.ball[1] += self.vel[1]
        if self.ball[1] <= 0 or self.ball[1] >= 290: self.vel[1] *= -1
        if self.ball[0] >= 490: self.vel[0] *= -1
        if self.ball[0] <= 20:
            if self.p1 <= self.ball[1] <= self.p1 + 60:
                self.vel[0] *= -1; self.score += 1
            else:
                self._trigger_game_over("Retro Pong", self.score); return
        self.canvas.delete("game")
        self.canvas.create_rectangle(10, self.p1, 25, self.p1 + 60, fill=self.primary, tags="game")
        self.canvas.create_oval(self.ball[0], self.ball[1], self.ball[0] + 15, self.ball[1] + 15, fill="white",
                                tags="game")
        self.after(30, self._run_pong)


if __name__ == "__main__":
    app = NovaCommand()
    app.mainloop()