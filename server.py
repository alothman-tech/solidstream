import pygame, sys, threading, sqlite3, subprocess, hashlib, time, requests, psutil
from flask import Flask, request, jsonify

# --- BACKEND: FLASK SERVER ---
app = Flask(__name__)


def init_db():
    conn = sqlite3.connect('nexus.db')
    conn.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)')
    pw_hash = hashlib.sha256("SECRET123".encode()).hexdigest()
    try:
        conn.execute("INSERT INTO users VALUES (?, ?)", ("ADMIN", pw_hash))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()


@app.route('/login', methods=['POST'])
def login():
    data = request.json
    h = hashlib.sha256(data['password'].strip().encode()).hexdigest()
    conn = sqlite3.connect('nexus.db')
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (data['username'].strip(), h))
    user = cur.fetchone()
    conn.close()
    return jsonify({"status": "success" if user else "fail"})


@app.route('/telemetry', methods=['GET'])
def telemetry():
    return jsonify({"cpu": psutil.cpu_percent(), "mem": psutil.virtual_memory().percent})


@app.route('/action', methods=['POST'])
def system_action():
    action = request.json.get("type")
    # Hier kun je echte subprocess.run() commando's plaatsen
    print(f"[EXEC] Systeem actie getriggerd: {action}")
    return jsonify({"status": "success", "action": action})


def run_server():
    init_db()
    app.run(port=5000, debug=False, use_reloader=False)


# --- FRONTEND: NEXUS DASHBOARD ---
COLORS = {
    "bg": (5, 10, 20), "panel": (25, 35, 50), "accent": (0, 255, 180),
    "text": (200, 220, 240), "danger": (255, 60, 60), "success": (80, 255, 100), "warning": (255, 180, 0)
}


class NexusDashboard:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption("NEXUS PRIME - CORE INTERFACE")
        self.font = pygame.font.SysFont("Consolas", 18)
        self.font_bold = pygame.font.SysFont("Consolas", 22, bold=True)
        self.state = "LOGIN"
        self.input_text = ""
        self.logs = ["[SYSTEM] Nexus Prime OS v1.0 geladen..."]
        self.cpu_history = [0] * 100
        self.clock = pygame.time.Clock()
        self.error_msg = ""
        self.error_timer = 0

    def log(self, msg):
        self.logs.append(f"[{time.strftime('%H:%M:%S')}] {msg}")
        if len(self.logs) > 15: self.logs.pop(0)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and self.state == "DASH":
                mx, my = event.pos
                # VMware Buttons
                if 55 <= mx <= 165 and 150 <= my <= 185: self.send_system_action("vm_start")
                if 175 <= mx <= 285 and 150 <= my <= 185: self.send_system_action("vm_stop")
                # VPN Buttons
                if 55 <= mx <= 165 and 330 <= my <= 365: self.send_system_action("vpn_up")
                if 175 <= mx <= 285 and 330 <= my <= 365: self.send_system_action("vpn_down")

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.process_login()
                elif event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                else:
                    self.input_text += event.unicode.upper()

    def send_system_action(self, atype):
        try:
            requests.post("http://127.0.0.1:5000/action", json={"type": atype}, timeout=0.5)
            self.log(f"CMD EXEC: {atype.replace('_', ' ')}")
        except:
            self.log("SERVER COMM ERROR")

    def process_login(self):
        if ":" in self.input_text:
            u, p = self.input_text.split(":", 1)
            try:
                r = requests.post("http://127.0.0.1:5000/login", json={"username": u, "password": p}, timeout=1)
                if r.json().get("status") == "success":
                    self.state = "DASH"
                    self.log(f"Sessie geopend voor {u}")
                else:
                    self.error_msg = "INVALID CREDENTIALS";
                    self.error_timer = time.time()
            except:
                self.error_msg = "SERVER OFFLINE"; self.error_timer = time.time()
        self.input_text = ""

    def draw_cpu_graph(self, x, y, w, h):
        pygame.draw.rect(self.screen, (10, 15, 30), (x, y, w, h), border_radius=10)
        # Grid
        for i in range(0, h, 20): pygame.draw.line(self.screen, (30, 40, 60), (x, y + i), (x + w, y + i))

        try:
            val = requests.get("http://127.0.0.1:5000/telemetry", timeout=0.1).json()['cpu']
            self.cpu_history.append(val)
            if len(self.cpu_history) > 100: self.cpu_history.pop(0)
        except:
            pass

        points = [(x + i * (w / 99), y + h - (v * (h / 100))) for i, v in enumerate(self.cpu_history)]
        if len(points) > 1: pygame.draw.lines(self.screen, COLORS["accent"], False, points, 2)
        self.screen.blit(self.font_bold.render(f"CPU LOAD: {self.cpu_history[-1]}%", True, COLORS["accent"]),
                         (x + 10, y + 10))

    def draw_button(self, txt, x, y, w, h, col):
        pygame.draw.rect(self.screen, col, (x, y, w, h), border_radius=5)
        t = self.font.render(txt, True, (0, 0, 0))
        self.screen.blit(t, (x + (w - t.get_width()) // 2, y + (h - t.get_height()) // 2))

    def draw(self):
        self.screen.fill(COLORS["bg"])
        if self.state == "LOGIN":
            pygame.draw.rect(self.screen, COLORS["panel"], (440, 300, 400, 120), border_radius=15)
            msg = "ACCESS DENIED" if time.time() - self.error_timer < 2 else "IDENTIFY OPERATOR (USER:PASS)"
            self.screen.blit(self.font.render(msg, True, COLORS["accent"]), (460, 320))
            self.screen.blit(self.font.render(f"> {self.input_text}_", True, COLORS["text"]), (460, 370))
        else:
            # Sidebar
            pygame.draw.rect(self.screen, COLORS["panel"], (20, 20, 320, 680), border_radius=15)
            self.screen.blit(self.font_bold.render("INFRASTRUCTURE", True, COLORS["accent"]), (40, 40))

            # VMware Box
            pygame.draw.rect(self.screen, (15, 20, 30), (40, 100, 280, 140), border_radius=10)
            self.screen.blit(self.font.render("VMWARE NODE-01", True, COLORS["warning"]), (55, 115))
            self.draw_button("START", 55, 150, 110, 35, COLORS["success"])
            self.draw_button("STOP", 175, 150, 110, 35, COLORS["danger"])

            # VPN Box
            pygame.draw.rect(self.screen, (15, 20, 30), (40, 280, 280, 140), border_radius=10)
            self.screen.blit(self.font.render("WIREGUARD VPN", True, COLORS["warning"]), (55, 295))
            self.draw_button("UP", 55, 330, 110, 35, COLORS["accent"])
            self.draw_button("DOWN", 175, 330, 110, 35, COLORS["danger"])

            # Rechterpaneel
            self.draw_cpu_graph(360, 20, 890, 250)
            pygame.draw.rect(self.screen, (10, 15, 25), (360, 290, 890, 410), border_radius=15)
            self.screen.blit(self.font_bold.render("TELEMETRY LOGS", True, COLORS["accent"]), (380, 310))
            for i, l in enumerate(self.logs):
                self.screen.blit(self.font.render(l, True, COLORS["text"]), (380, 350 + i * 22))

        pygame.display.flip()


if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    time.sleep(1)
    dash = NexusDashboard()
    while True:
        dash.handle_events()
        dash.draw()
        dash.clock.tick(60)