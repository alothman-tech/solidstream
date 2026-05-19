import pygame, sys, random, math, requests, threading

# --- STYLING & THEMA ---
WIDTH, HEIGHT = 1280, 720
FPS = 60
COLORS = {
    "bg": (10, 15, 25),
    "panel": (30, 40, 55),
    "panel_dark": (20, 25, 35),
    "accent": (0, 255, 200),
    "text": (220, 230, 240),
    "danger": (255, 80, 80),
    "success": (100, 255, 100),
    "warning": (255, 200, 50)
}
CANVAS = pygame.Rect(340, 80, 600, 420)


# --- NIEUWE MODULE: RANDOM GETAL GAME (GUESS AI) ---

class GuessGame:
    def __init__(self):
        self.reset()

    def reset(self):
        self.target = random.randint(1, 100)
        self.attempts = 0
        self.feedback = "ENTER A NUMBER BETWEEN 1-100"
        self.game_over = False
        # Binary search optimalisatie: log2(100) ≈ 7
        self.optimal_attempts = 7

    def check_guess(self, guess_str):
        try:
            guess = int(guess_str)
            self.attempts += 1
            if guess < self.target:
                self.feedback = f"[*] {guess} IS TOO LOW. AIM HIGHER."
            elif guess > self.target:
                self.feedback = f"[*] {guess} IS TOO HIGH. AIM LOWER."
            else:
                self.feedback = f"SUCCESS! TARGET {self.target} SECURED IN {self.attempts} TRIES."
                self.game_over = True
        except ValueError:
            self.feedback = "INVALID INPUT. ENTER NUMERIC DATA."

    def draw(self, screen, font, font_bold):
        pygame.draw.rect(screen, COLORS["panel_dark"], CANVAS, border_radius=10)
        title = font_bold.render("NUMERIC DECRYPTION TASK", True, COLORS["accent"])
        screen.blit(title, (CANVAS.x + 20, CANVAS.y + 20))

        # UI Feedback
        color = COLORS["success"] if self.game_over else COLORS["text"]
        msg = font.render(self.feedback, True, color)
        screen.blit(msg, (CANVAS.x + 20, CANVAS.y + 100))

        # Stats
        stats = font.render(f"ATTEMPTS: {self.attempts} | AI BENCHMARK: {self.optimal_attempts}", True,
                            COLORS["warning"])
        screen.blit(stats, (CANVAS.x + 20, CANVAS.y + 350))

        if self.game_over:
            restart_msg = font_bold.render("TARGET NEUTRALIZED. ESC TO EXIT.", True, COLORS["success"])
            screen.blit(restart_msg, (CANVAS.x + 100, CANVAS.y + 200))


# --- WEATHER API MODULE ---

class WeatherModule:
    def __init__(self):
        self.temp = "--"
        self.condition = "Scanning Satellite..."
        self.fetch_data()

    def fetch_data(self):
        thread = threading.Thread(target=self._api_call)
        thread.daemon = True
        thread.start()

    def _api_call(self):
        try:
            url = "https://api.open-meteo.com/v1/forecast?latitude=52.37&longitude=4.89&current_weather=true"
            response = requests.get(url, timeout=5)
            data = response.json()
            if "current_weather" in data:
                cw = data["current_weather"]
                self.temp = f"{cw['temperature']}°C"
                self.condition = self._get_condition_text(cw['weathercode'])
        except:
            self.condition = "Offline: Sync Error"

    def _get_condition_text(self, code):
        mapping = {0: "Clear Sky", 1: "Mainly Clear", 2: "Partly Cloudy", 3: "Overcast", 45: "Foggy", 61: "Rainy",
                   71: "Snowy", 95: "Thunderstorm"}
        return mapping.get(code, f"Code: {code}")


# --- AI LOGICA (Reaction, Regression, Sorting, BST, Snake) ---

class ReactionGame:
    def __init__(self, difficulty):
        self.difficulty = difficulty
        self.reset()

    def reset(self):
        self.target_pos = [random.randint(400, 880), random.randint(140, 440)]
        self.score = 0
        self.time_limit = {1: 3000, 2: 1500, 3: 800}[self.difficulty]
        self.is_dead = False
        self.last_hit = pygame.time.get_ticks()

    def update(self, mouse_pos, clicked):
        if self.is_dead: return
        now = pygame.time.get_ticks()
        if now - self.last_hit > self.time_limit: self.is_dead = True
        if clicked:
            dist = math.hypot(mouse_pos[0] - self.target_pos[0], mouse_pos[1] - self.target_pos[1])
            if dist < 25:
                self.score += 1
                self.target_pos = [random.randint(400, 880), random.randint(140, 440)]
                self.last_hit = now
                self.time_limit = max(400, self.time_limit - 20)

    def draw(self, screen, font):
        pygame.draw.rect(screen, COLORS["panel_dark"], CANVAS, border_radius=10)
        if not self.is_dead:
            time_left = max(0, self.time_limit - (pygame.time.get_ticks() - self.last_hit))
            bar_width = (time_left / self.time_limit) * 600
            pygame.draw.rect(screen, COLORS["accent"], (340, 500, bar_width, 5))
            pygame.draw.circle(screen, COLORS["accent"], self.target_pos, 25, 2)
            pygame.draw.circle(screen, COLORS["accent"], self.target_pos, 5)
        else:
            screen.blit(font.render("FAILURE - ESC TO EXIT", True, COLORS["danger"]), (520, 280))


class MultipleRegression:
    def __init__(self):
        self.intercept, self.coeff_score, self.coeff_time = 10.5, 1.2, 0.1

    def get_prediction(self, current_score, frames_played):
        return int(self.intercept + (self.coeff_score * current_score) + (self.coeff_time * (frames_played / 60)))


class SortingAI:
    @staticmethod
    def merge_sort(data, key="name"):
        if len(data) <= 1: return data
        mid = len(data) // 2
        left = SortingAI.merge_sort(data[:mid], key)
        right = SortingAI.merge_sort(data[mid:], key)
        return SortingAI._merge(left, right, key)

    @staticmethod
    def _merge(left, right, key):
        res, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            v_l = left[i]["name"] if key == "name" else len(left[i]["chat"])
            v_r = right[j]["name"] if key == "name" else len(right[j]["chat"])
            if v_l <= v_r:
                res.append(left[i]); i += 1
            else:
                res.append(right[j]); j += 1
        res.extend(left[i:]);
        res.extend(right[j:])
        return res


class GameBST:
    class Node:
        def __init__(self, name): self.name, self.left, self.right = name, None, None

    def __init__(self):
        self.root = None

    def insert(self, name):
        if not self.root:
            self.root = self.Node(name)
        else:
            self._insert(self.root, name)

    def _insert(self, node, name):
        if name < node.name:
            if node.left:
                self._insert(node.left, name)
            else:
                node.left = self.Node(name)
        elif name > node.name:
            if node.right:
                self._insert(node.right, name)
            else:
                node.right = self.Node(name)

    def search(self, name):
        curr = self.root
        while curr:
            if curr.name == name: return True
            curr = curr.left if name < curr.name else curr.right
        return False


class SnakeGame:
    def __init__(self):
        self.reset()

    def reset(self):
        self.snake, self.dir, self.next_dir = [[10, 10], [9, 10], [8, 10]], [1, 0], [1, 0]
        self.food = [random.randint(0, 29), random.randint(0, 20)]
        self.score, self.frames, self.is_dead = 0, 0, False

    def step(self):
        if self.is_dead: return
        self.frames += 1
        if self.frames % 8 == 0:
            self.dir = self.next_dir
            new_head = [self.snake[0][0] + self.dir[0], self.snake[0][1] + self.dir[1]]
            if not (0 <= new_head[0] < 30 and 0 <= new_head[1] < 21) or new_head in self.snake:
                self.is_dead = True;
                return
            self.snake.insert(0, new_head)
            if new_head == self.food:
                self.score += 10;
                self.food = [random.randint(0, 29), random.randint(0, 20)]
            else:
                self.snake.pop()


# --- MAIN DASHBOARD APP ---

class NexusDashboard:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("NEXUS AI CORE")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 18)
        self.font_bold = pygame.font.SysFont("Consolas", 22, bold=True)

        self.weather = WeatherModule()
        self.regression = MultipleRegression()
        self.game_bst = GameBST()
        for g in ["SNAKE", "TARGET", "GUESS"]: self.game_bst.insert(g)

        self.operatives = [
            {"name": "ZULU", "chat": ["Initialising..."]},
            {"name": "ALPHA", "chat": ["Ready", "Stable"]},
            {"name": "GHOST", "chat": ["Stealth active"]},
            {"name": "BRAVO", "chat": ["Scanning..."]}
        ]

        self.snake = SnakeGame()
        self.reaction_game = None
        self.guess_game = None
        self.state = "DASH"
        self.sel_op = 0
        self.input_text = ""
        self.mode = "CHAT"

    def handle_events(self):
        clicked = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN: clicked = True; self.handle_clicks(event.pos)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: self.state = "DASH"
                if event.key == pygame.K_RETURN:
                    self.submit_input()
                elif event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                elif event.unicode.isprintable():
                    self.input_text += event.unicode.upper()

                if self.state == "SNAKE":
                    dirs = {pygame.K_UP: [0, -1], pygame.K_DOWN: [0, 1], pygame.K_LEFT: [-1, 0], pygame.K_RIGHT: [1, 0]}
                    if event.key in dirs: self.snake.next_dir = dirs[event.key]

        if self.state == "TARGET": self.reaction_game.update(pygame.mouse.get_pos(), clicked)

    def submit_input(self):
        if not self.input_text: return
        if self.state == "GUESS":
            self.guess_game.check_guess(self.input_text)
        elif self.mode == "CHAT":
            self.operatives[self.sel_op]["chat"].append(self.input_text)
        elif self.mode == "SEARCH":
            if self.game_bst.search(self.input_text):
                if self.input_text == "SNAKE":
                    self.state = "SNAKE"; self.snake.reset()
                elif self.input_text == "TARGET":
                    self.state = "TARGET"; self.reaction_game = ReactionGame(random.randint(1, 3))
                elif self.input_text == "GUESS":
                    self.state = "GUESS"; self.guess_game = GuessGame()
        self.input_text = ""

    def handle_clicks(self, pos):
        if pygame.Rect(1000, 40, 110, 30).collidepoint(pos): self.operatives = SortingAI.merge_sort(self.operatives,
                                                                                                    "name")
        if pygame.Rect(1120, 40, 120, 30).collidepoint(pos): self.operatives = SortingAI.merge_sort(self.operatives,
                                                                                                    "activity")
        for i in range(len(self.operatives)):
            if pygame.Rect(1000, 80 + i * 50, 240, 40).collidepoint(pos): self.sel_op = i
        if pygame.Rect(340, 540, 100, 30).collidepoint(pos): self.mode = "CHAT"
        if pygame.Rect(450, 540, 100, 30).collidepoint(pos): self.mode = "SEARCH"

    def draw(self):
        self.screen.fill(COLORS["bg"])
        if self.state == "DASH":
            self.draw_sidebar();
            self.draw_main_panel();
            self.draw_operatives()
        elif self.state == "SNAKE":
            self.draw_snake_game()
        elif self.state == "TARGET":
            self.draw_target_game()
        elif self.state == "GUESS":
            self.draw_guess_game()
        pygame.display.flip()

    def draw_sidebar(self):
        pygame.draw.rect(self.screen, COLORS["panel"], (20, 20, 280, 680), border_radius=10)
        self.screen.blit(self.font_bold.render("SYSTEM MODULES", True, COLORS["accent"]), (40, 40))
        for i, g in enumerate(["SNAKE", "TARGET", "GUESS"]):
            self.screen.blit(self.font.render(f"> SEARCH '{g}'", True, COLORS["text"]), (40, 80 + i * 30))
        pygame.draw.rect(self.screen, COLORS["panel_dark"], (40, 520, 240, 120), border_radius=10)
        self.screen.blit(self.font_bold.render("TELEMETRY", True, COLORS["warning"]), (55, 535))
        self.screen.blit(self.font.render(f"TEMP: {self.weather.temp}", True, COLORS["text"]), (55, 570))
        self.screen.blit(self.font.render(f"STAT: {self.weather.condition}", True, COLORS["accent"]), (55, 595))

    def draw_main_panel(self):
        pygame.draw.rect(self.screen, COLORS["panel"], (320, 20, 640, 500), border_radius=10)
        op = self.operatives[self.sel_op]
        self.screen.blit(self.font_bold.render(f"LOGS: {op['name']}", True, COLORS["accent"]), (340, 40))
        for i, m in enumerate(op["chat"][-12:]):
            self.screen.blit(self.font.render(f"[*] {m}", True, COLORS["text"]), (340, 80 + i * 30))
        pygame.draw.rect(self.screen, COLORS["panel_dark"], (320, 540, 640, 160), border_radius=10)
        self.screen.blit(self.font.render(f"[{self.mode}] > {self.input_text}_", True, COLORS["warning"]), (340, 600))
        pygame.draw.rect(self.screen, COLORS["accent"] if self.mode == "CHAT" else COLORS["panel"], (340, 540, 100, 30),
                         border_radius=5)
        self.screen.blit(self.font.render("CHAT", True, COLORS["bg"]), (365, 545))
        pygame.draw.rect(self.screen, COLORS["accent"] if self.mode == "SEARCH" else COLORS["panel"],
                         (450, 540, 100, 30), border_radius=5)
        self.screen.blit(self.font.render("SEARCH", True, COLORS["bg"]), (465, 545))

    def draw_operatives(self):
        pygame.draw.rect(self.screen, COLORS["panel"], (980, 20, 280, 680), border_radius=10)
        for i, op in enumerate(self.operatives):
            col = COLORS["accent"] if self.sel_op == i else COLORS["panel_dark"]
            pygame.draw.rect(self.screen, col, (1000, 80 + i * 50, 240, 40), border_radius=5)
            self.screen.blit(self.font.render(op['name'], True, (0, 0, 0) if self.sel_op == i else COLORS["text"]),
                             (1010, 90 + i * 50))

    def draw_snake_game(self):
        self.snake.step()
        pygame.draw.rect(self.screen, COLORS["panel_dark"], CANVAS, border_radius=10)
        for i, b in enumerate(self.snake.snake):
            color = COLORS["accent"] if i == 0 else COLORS["text"]
            pygame.draw.rect(self.screen, color, (CANVAS.x + b[0] * 20, CANVAS.y + b[1] * 20, 18, 18), border_radius=4)
        pygame.draw.circle(self.screen, COLORS["danger"],
                           (CANVAS.x + self.snake.food[0] * 20 + 10, CANVAS.y + self.snake.food[1] * 20 + 10), 8)
        if self.snake.is_dead: self.screen.blit(self.font_bold.render("TERMINATED - PRESS ESC", True, COLORS["danger"]),
                                                (500, 280))

    def draw_target_game(self):
        self.reaction_game.draw(self.screen, self.font_bold)

    def draw_guess_game(self):
        self.guess_game.draw(self.screen, self.font, self.font_bold)
        # Input bar voor raden
        pygame.draw.rect(self.screen, COLORS["panel_dark"], (340, 540, 600, 50), border_radius=10)
        self.screen.blit(self.font.render(f"INPUT GUESS > {self.input_text}_", True, COLORS["warning"]), (360, 555))

    def draw_guess_game(self):
        self.guess_game.draw(self.screen, self.font, self.font_bold)
        # Input bar voor raden
        pygame.draw.rect(self.screen, COLORS["panel_dark"], (340, 540, 600, 50), border_radius=10)
        self.screen.blit(self.font.render(f"INPUT GUESS > {self.input_text}_", True, COLORS["warning"]), (360, 555))

    # DEZE METHODE MOET BINNEN DE KLASSE NexusDashboard STAAN:
    def run(self):
        while True:
            self.handle_events()
            self.draw()
            self.clock.tick(FPS)


# --- START HET PROGRAMMA ---
if __name__ == "__main__":
    NexusDashboard().run()
