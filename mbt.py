import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import random, os, json
import pygame
from PIL import Image, ImageTk
import time
from datetime import datetime, timedelta

# ====================== SOUND SETUP ==========================
pygame.mixer.init()
SOUND_DIR = "sounds"

def sound_path(name):
    return os.path.join(SOUND_DIR, name)

def play_sound(name, volume=1.0):
    try:
        full = sound_path(name)
        if os.path.exists(full):
            sound = pygame.mixer.Sound(full)
            sound.set_volume(volume)
            sound.play()
    except Exception as e:
        print(f"Sound error: {e}")

def play_music(name, loops=-1):
    try:
        full = sound_path(name)
        if os.path.exists(full):
            pygame.mixer.music.load(full)
            pygame.mixer.music.set_volume(0.7)
            pygame.mixer.music.play(loops)
    except Exception as e:
        print(f"Music error: {e}")

# ====================== QUEST SYSTEM ==========================
class QuestSystem:
    def __init__(self, game_app):
        self.game = game_app
        self.quests = {
            # MAIN QUESTS - Cerita utama
            "main_defeat_goblin": {
                "name": "⚔ Kalahkan Goblin", 
                "type": "main",
                "description": "Kalahkan Goblin di Hutan Gelap",
                "completed": False, 
                "reward": 50,
                "progress": 0,
                "required": 1
            },
            "main_find_sword": {
                "name": "🏆 Temukan Pedang Legendaris", 
                "type": "main",
                "description": "Buka Kotak Misterius di Gudang",
                "completed": False, 
                "reward": 100
            },
            "main_defeat_boss": {
                "name": "👑 Kalahkan ", 
                "type": "main",
                "description": "Kalahkan Boss akhir untuk selamatkan dunia",
                "completed": False, 
                "reward": 200
            },
            
            # SUB QUESTS - Sampingan optional
            "sub_defeat_crocodiles": {
                "name": "🐊 Kalahkan 3 Buaya", 
                "type": "sub",
                "description": "Kalahkan 3 buaya di sungai",
                "completed": False, 
                "reward": 75,
                "progress": 0,
                "required": 3
            },
            "sub_collect_mushrooms": {
                "name": "🍄 Kumpulkan 5 Jamur", 
                "type": "sub",
                "description": "Cari jamur ajaib di hutan",
                "completed": False, 
                "reward": 60,
                "progress": 0,
                "required": 5
            },
            "sub_fishing_master": {
                "name": "🎣 Master Memancing", 
                "type": "sub",
                "description": "Berhasil memancing 3 kali",
                "completed": False, 
                "reward": 45,
                "progress": 0,
                "required": 3
            },
            "sub_potion_collector": {
                "name": "🧪 Kolektor Potion", 
                "type": "sub",
                "description": "Kumpulkan 8 potion berbagai jenis",
                "completed": False, 
                "reward": 80,
                "progress": 0,
                "required": 8
            },
            
            # DAILY QUESTS - Reset setiap hari
            "daily_defeat_enemies": {
                "name": "⚔ Kalahkan 5 Musuh", 
                "type": "daily",
                "description": "Kalahkan 5 musuh hari ini",
                "completed": False, 
                "reward": 25,
                "progress": 0,
                "required": 5,
                "last_reset": None
            },
            "daily_collect_gold": {
                "name": "💰 Kumpulkan 100 Gold", 
                "type": "daily",
                "description": "Kumpulkan 100 gold hari ini",
                "completed": False, 
                "reward": 30,
                "progress": 0,
                "required": 100,
                "last_reset": None
            },
            "daily_complete_battles": {
                "name": "🛡️ Selesaikan 3 Pertempuran", 
                "type": "daily",
                "description": "Menang dalam 3 pertempuran",
                "completed": False, 
                "reward": 35,
                "progress": 0,
                "required": 3,
                "last_reset": None
            }
        }
        
        self.load_quest_progress()
        
    def update_quest_progress(self, quest_id, amount=1):
        if quest_id in self.quests and not self.quests[quest_id]["completed"]:
            quest = self.quests[quest_id]
            
            if "progress" in quest:
                quest["progress"] += amount
                
                if quest["progress"] >= quest["required"]:
                    quest["completed"] = True
                    self.game.add_gold(quest["reward"])
                    self.game.add_exp(quest["reward"] // 2)
                    play_sound("quest_complete.wav")
                    messagebox.showinfo("Quest Complete!", 
                                      f"Quest '{quest['name']}' selesai!\n+{quest['reward']} Gold\n+{quest['reward']//2} EXP")
            
            self.save_quest_progress()
    
    def complete_quest(self, quest_id):
        if quest_id in self.quests and not self.quests[quest_id]["completed"]:
            self.quests[quest_id]["completed"] = True
            reward = self.quests[quest_id]["reward"]
            self.game.add_gold(reward)
            self.game.add_exp(reward // 2)
            play_sound("quest_complete.wav")
            messagebox.showinfo("Quest Complete!", 
                              f"Quest '{self.quests[quest_id]['name']}' selesai!\n+{reward} Gold\n+{reward//2} EXP")
            self.save_quest_progress()
    
    def check_daily_reset(self):
        today = datetime.now().date()
        for quest_id, quest in self.quests.items():
            if quest["type"] == "daily":
                if quest["last_reset"] is None or quest["last_reset"] != today:
                    quest["completed"] = False
                    quest["progress"] = 0
                    quest["last_reset"] = today
        
        self.save_quest_progress()
    
    def save_quest_progress(self):
        try:
            quest_data = {}
            for quest_id, quest in self.quests.items():
                quest_data[quest_id] = {
                    "completed": quest["completed"],
                    "progress": quest.get("progress", 0),
                    "last_reset": quest.get("last_reset")
                }
            
            with open("quests_save.json", "w") as f:
                json.dump(quest_data, f)
        except Exception as e:
            print(f"Error saving quests: {e}")
    
    def load_quest_progress(self):
        try:
            if os.path.exists("quests_save.json"):
                with open("quests_save.json", "r") as f:
                    quest_data = json.load(f)
                
                for quest_id, data in quest_data.items():
                    if quest_id in self.quests:
                        self.quests[quest_id]["completed"] = data["completed"]
                        self.quests[quest_id]["progress"] = data.get("progress", 0)
                        self.quests[quest_id]["last_reset"] = data.get("last_reset")
        except Exception as e:
            print(f"Error loading quests: {e}")
    
    def get_quests_by_type(self, quest_type):
        return {qid: quest for qid, quest in self.quests.items() if quest["type"] == quest_type}
    
    def get_active_quests(self):
        active = {}
        for qid, quest in self.quests.items():
            if not quest["completed"]:
                active[qid] = quest
        return active

# ====================== SIMPLE CHARACTER SYSTEM ==========================
class SimpleCharacter:
    def __init__(self, canvas, x, y, char_type="hero"):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.char_type = char_type
        
        # Create simple colored shapes
        if char_type == "hero":
            self.color = "#4169E1"  # Blue
            self.sprite = self.canvas.create_oval(x-20, y-20, x+20, y+20, fill=self.color, outline="white", width=2)
            # Add a simple weapon indicator
            self.weapon = self.canvas.create_line(x+20, y, x+35, y, fill="gray", width=3)
        else:
            self.color = "#DC143C"  # Red
            self.sprite = self.canvas.create_rectangle(x-25, y-15, x+25, y+15, fill=self.color, outline="white", width=2)
    
    def walk_to(self, x_target, speed=5):
        def move():
            if abs(self.x - x_target) < speed:
                self.x = x_target
                self.update_position()
                return
            
            if x_target > self.x:
                self.x += speed
            else:
                self.x -= speed
                
            self.update_position()
            self.canvas.after(50, move)
        
        move()
    
    def update_position(self):
        if self.char_type == "hero":
            self.canvas.coords(self.sprite, self.x-20, self.y-20, self.x+20, self.y+20)
            self.canvas.coords(self.weapon, self.x+20, self.y, self.x+35, self.y)
        else:
            self.canvas.coords(self.sprite, self.x-25, self.y-15, self.x+25, self.y+15)

# ====================== PARTICLE EFFECTS =====================
class ParticleSystem:
    def __init__(self, canvas):
        self.canvas = canvas
        self.particles = []

    def create_explosion(self, x, y, color='yellow', count=15):
        for _ in range(count):
            size = random.randint(3, 8)
            dx = random.uniform(-5, 5)
            dy = random.uniform(-5, 5)
            life = random.randint(20, 40)
            particle = self.canvas.create_oval(x, y, x+size, y+size, fill=color, outline="")
            self.particles.append({
                'id': particle,
                'dx': dx,
                'dy': dy,
                'life': life,
                'max_life': life
            })
        self.animate_particles()

    def animate_particles(self):
        for p in self.particles[:]:
            p['life'] -= 1
            if p['life'] <= 0:
                self.canvas.delete(p['id'])
                self.particles.remove(p)
                continue
            
            # Move particle
            self.canvas.move(p['id'], p['dx'], p['dy'])
        
        if self.particles:
            self.canvas.after(50, self.animate_particles())

# ====================== WORKING BATTLE SYSTEM =====================
class WorkingBattle:
    def __init__(self, game_app, enemy_name, enemy_hp, enemy_damage, on_victory):
        self.game = game_app
        self.enemy_name = enemy_name
        self.enemy_hp = enemy_hp
        self.enemy_max_hp = enemy_hp
        self.enemy_damage = enemy_damage
        self.on_victory = on_victory
        self.battle_over = False
        self.player_defending = False
        
        print(f"Battle started with {enemy_name}")
        
        self.create_battle_ui()
        
    def create_battle_ui(self):
        # Create battle window
        self.battle_window = tk.Toplevel(self.game.root)
        self.battle_window.title(f"Battle vs {self.enemy_name}")
        self.battle_window.geometry("500x500")
        self.battle_window.configure(bg="#2d3047")
        self.battle_window.resizable(False, False)
        
        # Make sure window appears on top
        self.battle_window.transient(self.game.root)
        self.battle_window.grab_set()
        
        # Title
        title_label = tk.Label(self.battle_window, 
                              text=f"⚔ BATTLE - {self.enemy_name.upper()} ⚔",
                              font=("Arial", 16, "bold"),
                              bg="#2d3047", 
                              fg="white")
        title_label.pack(pady=10)
        
        # Battle area
        battle_frame = tk.Frame(self.battle_window, bg="#2d3047")
        battle_frame.pack(pady=10, fill="x")
        
        # Player info
        player_frame = tk.Frame(battle_frame, bg="#2d3047")
        player_frame.grid(row=0, column=0, padx=20, sticky="w")
        
        tk.Label(player_frame, text="PLAYER", font=("Arial", 12, "bold"),
                bg="#2d3047", fg="white").pack()
        
        # Player HP bar
        tk.Label(player_frame, text="HP:", bg="#2d3047", fg="white").pack(anchor="w")
        self.player_hp_label = tk.Label(player_frame, 
                                       text=f"{self.game.hp}/{self.game.max_hp}",
                                       font=("Arial", 10, "bold"),
                                       bg="#2d3047", fg="#2ecc71")
        self.player_hp_label.pack(anchor="w")
        
        # Enemy info
        enemy_frame = tk.Frame(battle_frame, bg="#2d3047")
        enemy_frame.grid(row=0, column=2, padx=20, sticky="e")
        
        tk.Label(enemy_frame, text=f"{self.enemy_name.upper()}", 
                font=("Arial", 12, "bold"), bg="#2d3047", fg="white").pack()
        
        # Enemy HP bar
        tk.Label(enemy_frame, text="HP:", bg="#2d3047", fg="white").pack(anchor="w")
        self.enemy_hp_label = tk.Label(enemy_frame,
                                      text=f"{self.enemy_hp}/{self.enemy_max_hp}",
                                      font=("Arial", 10, "bold"),
                                      bg="#2d3047", fg="#e74c3c")
        self.enemy_hp_label.pack(anchor="w")
        
        # VS label in middle
        vs_label = tk.Label(battle_frame, text="VS", font=("Arial", 20, "bold"),
                           bg="#2d3047", fg="yellow")
        vs_label.grid(row=0, column=1, padx=20)
        
        # Battle log
        log_frame = tk.Frame(self.battle_window, bg="#2d3047")
        log_frame.pack(pady=10, fill="x", padx=20)
        
        tk.Label(log_frame, text="Battle Log:", font=("Arial", 10, "bold"),
                bg="#2d3047", fg="white").pack(anchor="w")
        
        self.log_text = tk.Text(log_frame, height=8, width=50, 
                               bg="#162447", fg="white", font=("Arial", 9))
        self.log_text.pack(fill="x", pady=5)
        
        # Action buttons - INI YANG HARUS MUNCUL
        self.create_action_buttons()
        
        # Start battle
        self.add_log(f"Battle started! {self.enemy_name} approaches!")
        self.add_log("Your turn! Choose an action.")
        
        print("Battle UI created successfully")
    
    def create_action_buttons(self):
        print("Creating action buttons...")
        
        # Main button frame
        button_frame = tk.Frame(self.battle_window, bg="#2d3047")
        button_frame.pack(pady=15)
        
        # Row 1 buttons
        row1 = tk.Frame(button_frame, bg="#2d3047")
        row1.pack(pady=5)
        
        # Attack button
        self.attack_btn = tk.Button(row1, 
                                   text="⚔ ATTACK", 
                                   width=12, 
                                   height=2,
                                   font=("Arial", 10, "bold"),
                                   bg="#e74c3c",
                                   fg="white",
                                   command=self.player_attack)
        self.attack_btn.pack(side="left", padx=5)
        print("Attack button created")
        
        # Strong Attack button
        self.strong_btn = tk.Button(row1,
                                   text="💥 STRONG ATTACK", 
                                   width=12,
                                   height=2,
                                   font=("Arial", 10, "bold"),
                                   bg="#e67e22",
                                   fg="white",
                                   command=self.player_strong_attack)
        self.strong_btn.pack(side="left", padx=5)
        print("Strong attack button created")
        
        # Row 2 buttons
        row2 = tk.Frame(button_frame, bg="#2d3047")
        row2.pack(pady=5)
        
        # Defend button
        self.defend_btn = tk.Button(row2,
                                   text="🛡️ DEFEND", 
                                   width=12,
                                   height=2,
                                   font=("Arial", 10, "bold"),
                                   bg="#3498db",
                                   fg="white",
                                   command=self.player_defend)
        self.defend_btn.pack(side="left", padx=5)
        print("Defend button created")
        
        # Heal button
        self.heal_btn = tk.Button(row2,
                                 text="❤️ HEAL", 
                                 width=12,
                                 height=2,
                                 font=("Arial", 10, "bold"),
                                 bg="#2ecc71",
                                 fg="white",
                                 command=self.player_heal)
        self.heal_btn.pack(side="left", padx=5)
        print("Heal button created")
        
        # Row 3 buttons
        row3 = tk.Frame(button_frame, bg="#2d3047")
        row3.pack(pady=5)
        
        # Run button
        self.run_btn = tk.Button(row3,
                                text="🏃 RUN", 
                                width=25,
                                height=2,
                                font=("Arial", 10, "bold"),
                                bg="#95a5a6",
                                fg="white",
                                command=self.player_run)
        self.run_btn.pack()
        print("Run button created")
        
        print("All buttons created successfully!")
    
    def add_log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"> {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def disable_buttons(self):
        self.attack_btn.config(state=tk.DISABLED)
        self.strong_btn.config(state=tk.DISABLED)
        self.defend_btn.config(state=tk.DISABLED)
        self.heal_btn.config(state=tk.DISABLED)
        self.run_btn.config(state=tk.DISABLED)
    
    def enable_buttons(self):
        self.attack_btn.config(state=tk.NORMAL)
        self.strong_btn.config(state=tk.NORMAL)
        self.defend_btn.config(state=tk.NORMAL)
        self.heal_btn.config(state=tk.NORMAL)
        self.run_btn.config(state=tk.NORMAL)
    
    def update_hp_display(self):
        self.player_hp_label.config(text=f"{self.game.hp}/{self.game.max_hp}")
        self.enemy_hp_label.config(text=f"{self.enemy_hp}/{self.enemy_max_hp}")
    
    def player_attack(self):
        if self.battle_over:
            return
            
        print("Player attacks!")
        self.disable_buttons()
        
        # Calculate damage
        damage = random.randint(8, 15)
        if self.game.equipped_weapon == "Pedang Legendaris":
            damage += 10
        elif self.game.equipped_weapon == "Pedang Besi":
            damage += 5
        
        self.enemy_hp -= damage
        self.add_log(f"⚔ You attack {self.enemy_name} for {damage} damage!")
        
        self.update_hp_display()
        
        # Check if enemy defeated
        if self.enemy_hp <= 0:
            self.player_victory()
        else:
            # Enemy turn after delay
            self.battle_window.after(1500, self.enemy_turn)
    
    def player_strong_attack(self):
        if self.battle_over:
            return
            
        print("Player uses strong attack!")
        self.disable_buttons()
        
        damage = random.randint(15, 25)
        self.enemy_hp -= damage
        self.add_log(f"💥 You use STRONG ATTACK for {damage} damage!")
        
        self.update_hp_display()
        
        if self.enemy_hp <= 0:
            self.player_victory()
        else:
            self.battle_window.after(1500, self.enemy_turn)
    
    def player_defend(self):
        if self.battle_over:
            return
            
        print("Player defends!")
        self.disable_buttons()
        
        self.player_defending = True
        self.add_log("🛡️ You take defensive stance! Next damage reduced.")
        
        self.battle_window.after(1500, self.enemy_turn)
    
    def player_heal(self):
        if self.battle_over:
            return
            
        print("Player heals!")
        self.disable_buttons()
        
        heal_amount = random.randint(15, 25)
        old_hp = self.game.hp
        self.game.hp = min(self.game.max_hp, self.game.hp + heal_amount)
        actual_heal = self.game.hp - old_hp
        
        self.add_log(f"❤️ You heal for {actual_heal} HP!")
        self.update_hp_display()
        
        self.battle_window.after(1500, self.enemy_turn)
    
    def player_run(self):
        if self.battle_over:
            return
            
        print("Player tries to run!")
        self.disable_buttons()
        
        if random.random() < 0.7:  # 70% success
            self.add_log("🏃 You successfully escape!")
            self.battle_window.after(2000, self.battle_window.destroy)
        else:
            self.add_log("❌ Escape failed!")
            self.battle_window.after(1500, self.enemy_turn)
    
    def enemy_turn(self):
        if self.battle_over:
            return
            
        print("Enemy turn!")
        
        # Enemy action
        action = random.choice(["attack", "attack", "strong_attack", "heal"])
        
        if action == "attack":
            damage = self.enemy_damage
            if self.player_defending:
                damage = max(1, damage // 2)
                self.add_log("🛡️ Your defense reduces the damage!")
            
            self.game.hp -= damage
            self.add_log(f"👹 {self.enemy_name} attacks for {damage} damage!")
            
        elif action == "strong_attack":
            damage = int(self.enemy_damage * 1.5)
            if self.player_defending:
                damage = max(1, damage // 2)
                self.add_log("🛡️ Your defense reduces the damage!")
            
            self.game.hp -= damage
            self.add_log(f"💥 {self.enemy_name} uses STRONG ATTACK for {damage} damage!")
            
        else:  # heal
            heal = random.randint(10, 20)
            self.enemy_hp = min(self.enemy_max_hp, self.enemy_hp + heal)
            self.add_log(f"❤️ {self.enemy_name} heals for {heal} HP!")
        
        # Reset defense
        self.player_defending = False
        
        self.update_hp_display()
        
        # Check if player defeated
        if self.game.hp <= 0:
            self.player_defeated()
        elif self.enemy_hp <= 0:
            self.player_victory()
        else:
            self.add_log("Your turn! Choose an action.")
            self.enable_buttons()
    
    def player_victory(self):
        self.battle_over = True
        self.add_log("🎉 VICTORY! You win!")
        
        reward_gold = self.enemy_damage * 5
        reward_exp = self.enemy_damage * 3
        
        self.game.add_gold(reward_gold)
        self.game.add_exp(reward_exp)
        
        self.add_log(f"💰 +{reward_gold} Gold")
        self.add_log(f"⭐ +{reward_exp} EXP")
        
        # Update quest progress
        self.game.quest_system.update_quest_progress("daily_defeat_enemies", 1)
        self.game.quest_system.update_quest_progress("daily_complete_battles", 1)
        
        if self.enemy_name == "Buaya":
            self.game.quest_system.update_quest_progress("sub_defeat_crocodiles", 1)
        elif self.enemy_name == "Goblin":
            self.game.quest_system.complete_quest("main_defeat_goblin")
        elif self.enemy_name == "KING GOBLIN":
            self.game.quest_system.complete_quest("main_defeat_boss")
        
        self.battle_window.after(3000, lambda: [self.battle_window.destroy(), self.on_victory()])
    
    def player_defeated(self):
        self.battle_over = True
        self.add_log("💀 DEFEAT! You have been defeated...")
        self.battle_window.after(3000, lambda: [self.battle_window.destroy(), self.game.game_over()])

# ====================== GAME APP ===========================
class GameApp:
    def __init__(self, root):
        self.root = root
        root.title("Petualangan Waktu - Enhanced")
        root.geometry("1024x640")
        root.resizable(False, False)

        # Game state
        self.hp = 100
        self.max_hp = 100
        self.level = 1
        self.exp = 0
        self.gold = 0
        self.inventory = []
        self.equipped_weapon = None
        self.perahu_durability = 3
        self.enemy_hp = 0
        self.current_enemy = None
        
        # Initialize quest system
        self.quest_system = QuestSystem(self)

        self.build_ui()
        
        # Initialize systems
        self.particles = ParticleSystem(self.canvas)
        
        # Use simple character system
        self.hero = SimpleCharacter(self.canvas, 200, 350, "hero")
        self.enemies = []
        
        # Start background music
        play_music("background.mp3")
        
        self.start_game()

    # ===== BUILD UI =====
    def build_ui(self):
        # Main canvas with background
        self.canvas = tk.Canvas(self.root, bg="#1a1a2e")
        self.canvas.pack(fill="both", expand=True)
        
        # Create background gradient
        self.create_gradient_bg()

        # HUD Frame
        self.hud_frame = tk.Frame(self.root, bg="#2d3047")
        self.hud_frame.place(relx=0.02, rely=0.02, relwidth=0.96, height=60)

        # HP Bar
        tk.Label(self.hud_frame, text="HP:", bg="#2d3047", fg="white").pack(side="left", padx=5)
        
        self.hp_canvas = tk.Canvas(self.hud_frame, width=200, height=20, bg="#333", highlightthickness=0)
        self.hp_canvas.pack(side="left", padx=5)
        self.hp_bar = self.hp_canvas.create_rectangle(0, 0, 200, 20, fill="#4CAF50", outline="")
        
        # Level and EXP
        self.level_label = tk.Label(self.hud_frame, text="Lvl: 1", bg="#2d3047", fg="white")
        self.level_label.pack(side="left", padx=10)
        
        self.exp_canvas = tk.Canvas(self.hud_frame, width=100, height=10, bg="#333", highlightthickness=0)
        self.exp_canvas.pack(side="left", padx=5)
        self.exp_bar = self.exp_canvas.create_rectangle(0, 0, 0, 10, fill="#2196F3", outline="")
        
        # Gold
        self.gold_label = tk.Label(self.hud_frame, text="💰: 0", bg="#2d3047", fg="white")
        self.gold_label.pack(side="left", padx=10)
        
        # Quests Button
        self.quest_btn = tk.Button(self.hud_frame, text="📜 Quests", command=self.show_quests, bg="#3498db", fg="white")
        self.quest_btn.pack(side="right", padx=5)
        
        # Inventory Button
        self.inv_btn = tk.Button(self.hud_frame, text="🎒 Inventory", command=self.show_inventory, bg="#2ecc71", fg="white")
        self.inv_btn.pack(side="right", padx=5)

        # Dialog System
        self.dialog_frame = tk.Frame(self.root, bg="#162447")
        self.dialog_frame.place(relx=0.02, rely=0.72, relwidth=0.96, relheight=0.25)

        self.speaker_label = tk.Label(self.dialog_frame, text="", font=("Arial", 12, "bold"), bg="#162447", fg="white")
        self.speaker_label.pack(anchor='w', padx=10, pady=(5,0))

        self.dialog_text = tk.Label(self.dialog_frame, text="", font=("Arial", 11), 
                                   wraplength=920, justify='left', bg="#162447", fg="white")
        self.dialog_text.pack(fill='both', expand=True, padx=10, pady=5)

        self.choices_frame = tk.Frame(self.dialog_frame, bg="#162447")
        self.choices_frame.pack(fill='x', padx=10, pady=5)

    def create_gradient_bg(self):
        # Simple gradient effect
        colors = ["#1a1a2e", "#16213e", "#0f3460"]
        height = 640
        for i in range(len(colors)):
            y1 = i * height // len(colors)
            y2 = (i + 1) * height // len(colors)
            self.canvas.create_rectangle(0, y1, 1024, y2, fill=colors[i], outline="")

    # ===== HUD UPDATE =====
    def update_hud(self):
        # Update HP bar
        hp_width = (self.hp / self.max_hp) * 200
        self.hp_canvas.coords(self.hp_bar, 0, 0, hp_width, 20)
        
        # Update EXP bar
        exp_needed = self.level * 100
        exp_width = (self.exp / exp_needed) * 100 if exp_needed > 0 else 0
        self.exp_canvas.coords(self.exp_bar, 0, 0, exp_width, 10)
        
        # Update labels
        self.level_label.config(text=f"Lvl: {self.level}")
        self.gold_label.config(text=f"💰: {self.gold}")

    def add_exp(self, amount):
        self.exp += amount
        exp_needed = self.level * 100
        
        if self.exp >= exp_needed:
            self.level_up()
        
        self.update_hud()

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.exp = 0
        
        play_sound("level_up.wav")
        messagebox.showinfo("Level Up!", f"Selamat! Kamu naik ke level {self.level}\nHP maksimal meningkat menjadi {self.max_hp}")
        
        self.update_hud()

    def add_gold(self, amount):
        self.gold += amount
        self.quest_system.update_quest_progress("daily_collect_gold", amount)
        self.update_hud()

    # ===== ENHANCED QUEST SYSTEM =====
    def show_quests(self):
        quest_win = tk.Toplevel(self.root)
        quest_win.title("Quest Log - Enhanced")
        quest_win.geometry("500x600")
        
        # Notebook for different quest types
        notebook = ttk.Notebook(quest_win)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Main Quests Tab
        main_frame = ttk.Frame(notebook)
        notebook.add(main_frame, text="🎯 Main Quests")
        
        ttk.Label(main_frame, text="QUESTS UTAMA", font=("Arial", 14, "bold")).pack(pady=10)
        
        main_quests = self.quest_system.get_quests_by_type("main")
        for qid, quest in main_quests.items():
            frame = ttk.Frame(main_frame)
            frame.pack(fill='x', padx=10, pady=5)
            
            status = "✅" if quest["completed"] else "⏳"
            text = f"{status} {quest['name']}"
            ttk.Label(frame, text=text, font=("Arial", 11, "bold")).pack(anchor='w')
            
            ttk.Label(frame, text=quest["description"], font=("Arial", 9)).pack(anchor='w')
            
            if "progress" in quest:
                progress_text = f"Progress: {quest['progress']}/{quest['required']}"
                ttk.Label(frame, text=progress_text, font=("Arial", 9), foreground="blue").pack(anchor='w')
            
            reward_text = f"Reward: {quest['reward']} Gold + {quest['reward']//2} EXP"
            ttk.Label(frame, text=reward_text, font=("Arial", 9), foreground="green").pack(anchor='w')
        
        # Sub Quests Tab
        sub_frame = ttk.Frame(notebook)
        notebook.add(sub_frame, text="🎪 Sub Quests")
        
        ttk.Label(sub_frame, text="QUESTS SAMPINGAN", font=("Arial", 14, "bold")).pack(pady=10)
        
        sub_quests = self.quest_system.get_quests_by_type("sub")
        for qid, quest in sub_quests.items():
            frame = ttk.Frame(sub_frame)
            frame.pack(fill='x', padx=10, pady=5)
            
            status = "✅" if quest["completed"] else "⏳"
            text = f"{status} {quest['name']}"
            ttk.Label(frame, text=text, font=("Arial", 11, "bold")).pack(anchor='w')
            
            ttk.Label(frame, text=quest["description"], font=("Arial", 9)).pack(anchor='w')
            
            progress_text = f"Progress: {quest['progress']}/{quest['required']}"
            ttk.Label(frame, text=progress_text, font=("Arial", 9), foreground="blue").pack(anchor='w')
            
            reward_text = f"Reward: {quest['reward']} Gold + {quest['reward']//2} EXP"
            ttk.Label(frame, text=reward_text, font=("Arial", 9), foreground="green").pack(anchor='w')
        
        # Daily Quests Tab
        daily_frame = ttk.Frame(notebook)
        notebook.add(daily_frame, text="📅 Daily Quests")
        
        ttk.Label(daily_frame, text="QUESTS HARIAN", font=("Arial", 14, "bold")).pack(pady=10)
        
        daily_quests = self.quest_system.get_quests_by_type("daily")
        for qid, quest in daily_quests.items():
            frame = ttk.Frame(daily_frame)
            frame.pack(fill='x', padx=10, pady=5)
            
            status = "✅" if quest["completed"] else "⏳"
            text = f"{status} {quest['name']}"
            ttk.Label(frame, text=text, font=("Arial", 11, "bold")).pack(anchor='w')
            
            ttk.Label(frame, text=quest["description"], font=("Arial", 9)).pack(anchor='w')
            
            progress_text = f"Progress: {quest['progress']}/{quest['required']}"
            ttk.Label(frame, text=progress_text, font=("Arial", 9), foreground="blue").pack(anchor='w')
            
            reward_text = f"Reward: {quest['reward']} Gold + {quest['reward']//2} EXP"
            ttk.Label(frame, text=reward_text, font=("Arial", 9), foreground="green").pack(anchor='w')
        
        # Active Quests Tab
        active_frame = ttk.Frame(notebook)
        notebook.add(active_frame, text="🔥 Active Quests")
        
        ttk.Label(active_frame, text="QUESTS AKTIF", font=("Arial", 14, "bold")).pack(pady=10)
        
        active_quests = self.quest_system.get_active_quests()
        if not active_quests:
            ttk.Label(active_frame, text="Tidak ada quest aktif!", font=("Arial", 11)).pack(pady=20)
        else:
            for qid, quest in active_quests.items():
                frame = ttk.Frame(active_frame)
                frame.pack(fill='x', padx=10, pady=5)
                
                text = f"🔥 {quest['name']}"
                ttk.Label(frame, text=text, font=("Arial", 11, "bold")).pack(anchor='w')
                
                ttk.Label(frame, text=quest["description"], font=("Arial", 9)).pack(anchor='w')
                
                if "progress" in quest:
                    progress_text = f"Progress: {quest['progress']}/{quest['required']}"
                    ttk.Label(frame, text=progress_text, font=("Arial", 9), foreground="blue").pack(anchor='w')
                
                reward_text = f"Reward: {quest['reward']} Gold + {quest['reward']//2} EXP"
                ttk.Label(frame, text=reward_text, font=("Arial", 9), foreground="green").pack(anchor='w')

    # ===== INVENTORY SYSTEM =====
    def show_inventory(self):
        inv_win = tk.Toplevel(self.root)
        inv_win.title("Inventory")
        inv_win.geometry("300x400")
        
        tk.Label(inv_win, text="🎒 INVENTORY", font=("Arial", 14, "bold")).pack(pady=10)
        
        if not self.inventory:
            tk.Label(inv_win, text="Inventory kosong").pack()
        else:
            potion_count = sum(1 for item in self.inventory if "Potion" in item)
            self.quest_system.update_quest_progress("sub_potion_collector", potion_count - self.quest_system.quests["sub_potion_collector"]["progress"])
            
            for item in self.inventory:
                frame = tk.Frame(inv_win)
                frame.pack(fill='x', padx=10, pady=2)
                tk.Label(frame, text=item).pack(side='left')
                
                # Add use button for certain items
                if "Potion" in item:
                    tk.Button(frame, text="Use", 
                              command=lambda i=item: self.use_item(i, inv_win)).pack(side='right')
        
        # Equipped weapon
        tk.Label(inv_win, text=f"Senjata: {self.equipped_weapon or 'Tidak ada'}", 
                 font=("Arial", 10, "bold")).pack(pady=10)

    def use_item(self, item, window):
        if "Potion" in item:
            heal_amount = 30
            if "Besar" in item:
                heal_amount = 60
            elif "Super" in item:
                heal_amount = 100
                
            self.hp = min(self.max_hp, self.hp + heal_amount)
            self.inventory.remove(item)
            play_sound("potion.wav")
            messagebox.showinfo("Potion Used", f"HP dipulihkan {heal_amount} points!")
            window.destroy()
            self.show_inventory()
            self.update_hud()

    def add_item(self, item):
        self.inventory.append(item)
        self.update_hud()
        
        # Special items
        if "Pedang" in item:
            self.equipped_weapon = item
            if "Legendaris" in item:
                play_sound("legendary_item.wav")
                self.quest_system.complete_quest("main_find_sword")
            else:
                play_sound("item_get.wav")
        else:
            play_sound("item_get.wav")
            
        messagebox.showinfo("Item Didapatkan", f"Kamu mendapat {item}!")

    # ===== ENHANCED SCRIPT SYSTEM =====
    def play_script(self, script, on_end=None):
        self.script = script
        self.script_index = 0
        self.on_script_end = on_end
        self._advance_script()

    def _advance_script(self):
        if self.script_index >= len(self.script):
            if self.on_script_end:
                self.on_script_end()
            return

        node = self.script[self.script_index]
        speaker, text, choices = node[0], node[1], node[2] if len(node) > 2 else None

        # Typewriter effect
        self.speaker_label.config(text=speaker)
        self.typewriter_effect(text, 0)
        
        for w in self.choices_frame.winfo_children():
            w.destroy()

        if choices:
            for label, cb in choices:
                tk.Button(self.choices_frame, text=label, 
                          command=lambda cb=cb: self._choice(cb),
                          bg="#3498db", fg="white", width=15).pack(side="left", padx=4, pady=2)
        else:
            tk.Button(self.choices_frame, text="Lanjut →", 
                      command=self._next,
                      bg="#2ecc71", fg="white").pack()

    def typewriter_effect(self, text, index):
        if index <= len(text):
            display_text = text[:index]
            self.dialog_text.config(text=display_text)
            if index < len(text):
                self.root.after(30, lambda: self.typewriter_effect(text, index + 1))

    def _next(self):
        self.script_index += 1
        self._advance_script()

    def _choice(self, cb):
        cb()
        self.script_index += 1
        self._advance_script()

    # ====================== GAME FLOW ============================
    def start_game(self):
        self.hp = 100
        self.max_hp = 100
        self.level = 1
        self.exp = 0
        self.gold = 0
        self.inventory = []
        self.equipped_weapon = None
        self.perahu_durability = 3
        
        # Check daily quest reset
        self.quest_system.check_daily_reset()
            
        self.update_hud()
        self.scene_intro()

    def scene_intro(self):
        self.hero.walk_to(500)
        self.play_script([
            ("Narator", "Dunia dalam kekacauan. Waktu berjalan tidak normal dan monster berkeliaran di mana-mana.", None),
            ("Petua", "Kamu adalah pahlawan terpilih yang bisa memperbaiki aliran waktu. Petualangan dimulai dari gudang misterius ini...", None)
        ], self.scene_gudang)

    # ======== GUDANG =========
    def scene_gudang(self):
        self.hero.walk_to(300)
        
        # Create some interactive items in the scene
        self.create_scene_objects()

        self.play_script([
            ("Narator", "Gudang tua ini penuh dengan misteri dan harta karun tersembunyi. Ada kotak kayu antik, pedang berkarat, dan pintu menuju sungai.", [
                ("🔍 Periksa Kotak Kayu", self.puzzle_box),
                ("⚔ Ambil Pedang Biasa", lambda: self.add_item("Pedang Besi")),
                ("🧪 Ambil Potion Kecil", lambda: self.add_item("Potion Kecil")),
                ("🌊 Lanjut ke Sungai", self.scene_sungai)
            ])
        ])

    def create_scene_objects(self):
        # Create some visual elements for the scene
        self.canvas.create_text(300, 150, text="🏚️ GUDANG MISTERIUS", fill="white", font=("Arial", 16, "bold"))
        self.canvas.create_text(800, 200, text="📦", fill="white", font=("Arial", 24))
        self.canvas.create_text(400, 200, text="⚔", fill="white", font=("Arial", 24))
        self.canvas.create_text(600, 200, text="🧪", fill="white", font=("Arial", 24))

    # ======== ENHANCED PUZZLE BOX =========
    def puzzle_box(self):
        play_sound("open_box.wav")

        symbols = ["🔺", "🔷", "⭘", "⭐", "💀"]
        target = random.sample(symbols, 3)
        attempts = 3
        hints_used = 0

        popup = tk.Toplevel(self.root)
        popup.title("🎁 Kotak Misterius")
        popup.geometry("300x400")
        popup.configure(bg="#2d3047")

        tk.Label(popup, text="TEBAK URUTAN 3 SIMBOL!", bg="#2d3047", fg="white", font=("Arial", 12, "bold")).pack(pady=10)
        
        hint_label = tk.Label(popup, text=f"Hint: {target[0]} ???", bg="#2d3047", fg="yellow")
        hint_label.pack()

        status_label = tk.Label(popup, text=f"Sisa percobaan: {attempts}", bg="#2d3047", fg="white")
        status_label.pack(pady=5)

        picked = []
        sequence_display = tk.Label(popup, text="Pilihan: ", bg="#2d3047", fg="white", font=("Arial", 14))
        sequence_display.pack(pady=10)

        def press(s):
            nonlocal attempts
            if len(picked) < 3:
                picked.append(s)
                sequence_display.config(text=f"Pilihan: {''.join(picked)}")
                
            if len(picked) == 3:
                correct_pos = sum(1 for i in range(3) if picked[i] == target[i])
                
                if picked == target:
                    play_sound("success.wav")
                    self.particles.create_explosion(150, 200, 'gold', 20)
                    self.add_item("Pedang Legendaris")
                    self.add_gold(50)
                    tk.Label(popup, text="🎉 BERHASIL! Pedang Legendaris didapat!", 
                            bg="#2d3047", fg="gold", font=("Arial", 10, "bold")).pack()
                    popup.after(2000, popup.destroy)
                else:
                    attempts -= 1
                    play_sound("fail.wav")
                    
                    if attempts <= 0:
                        messagebox.showwarning("Gagal", "Kesempatan habis! Kotak terkunci.")
                        popup.destroy()
                    else:
                        status_label.config(text=f"Sisa: {attempts} | Posisi benar: {correct_pos}")
                        picked.clear()
                        sequence_display.config(text="Pilihan: ")

        def use_hint():
            nonlocal hints_used
            if hints_used == 0:
                hint_label.config(text=f"Hint: {target[0]} {target[1]} ???")
            elif hints_used == 1:
                hint_label.config(text=f"Hint: {target[0]} {target[1]} {target[2]}")
            hints_used += 1

        # Symbol buttons
        button_frame = tk.Frame(popup, bg="#2d3047")
        button_frame.pack(pady=10)
        
        for i, s in enumerate(symbols):
            tk.Button(button_frame, text=s, width=4, height=2, font=("Arial", 14),
                     command=lambda x=s: press(x)).grid(row=i//3, column=i%3, padx=2, pady=2)

        tk.Button(popup, text="💡 Hint", command=use_hint, bg="orange").pack(pady=5)

    # ======== SUNGAI =========
    def scene_sungai(self):
        play_sound("river.wav", 0.5)
        self.hero.walk_to(500)

        # Create enemy
        enemy = SimpleCharacter(self.canvas, 700, 350, "enemy")
        self.enemies.append(enemy)

        def fight1():
            self.battle_enemy("Buaya", 50, 12, self.scene_hutan)

        self.play_script([
            ("Narator", "Sungai besar dengan arus deras. Beberapa buaya ganas berenang mendekat!", [
                ("⚔ Lawan Buaya", fight1),
                ("🎣 Coba memancing", self.fishing_minigame),
                ("🔙 Kembali ke Gudang", self.scene_gudang)
            ])
        ])

    def fishing_minigame(self):
        play_sound("fishing.wav")
        
        popup = tk.Toplevel(self.root)
        popup.title("🎣 Memancing")
        popup.geometry("250x200")
        
        tk.Label(popup, text="Tekan tombol ketika indicator di zona hijau!").pack(pady=10)
        
        canvas = tk.Canvas(popup, width=200, height=40, bg="white")
        canvas.pack()
        
        # Create moving indicator
        pos = 0
        direction = 1
        indicator = canvas.create_rectangle(0, 0, 20, 40, fill="red")
        target_zone = canvas.create_rectangle(80, 0, 120, 40, fill="green", stipple="gray50")
        
        def move_indicator():
            nonlocal pos, direction
            pos += direction * 5
            if pos <= 0 or pos >= 180:
                direction *= -1
            canvas.coords(indicator, pos, 0, pos+20, 40)
            popup.after(50, move_indicator)
        
        def catch():
            # Success zone
            if 80 <= pos <= 120:
                play_sound("success.wav")
                reward = random.choice(["Potion Kecil", "Potion Besar", "50 Gold", "Potion Kecil"])
                if "Gold" in reward:
                    self.add_gold(50)
                else:
                    self.add_item(reward)
                
                # Update fishing quest
                self.quest_system.update_quest_progress("sub_fishing_master", 1)
                popup.destroy()
            else:
                play_sound("fail.wav")
                messagebox.showinfo("Gagal", "Ikan lolos! Coba lagi.")
        
        tk.Button(popup, text="🎣 Tangkap!", command=catch).pack(pady=5)
        move_indicator()

    # ======== HUTAN =========
    def scene_hutan(self):
        self.hero.walk_to(400)
        self.play_script([
            ("Narator", "Hutan gelap dan angker. Suara gerakan aneh membuat bulu kuduk merinding...", [
                ("👹 Lawan Goblin", lambda: self.battle_enemy("Goblin", 60, 15, self.scene_boss)),
                ("🍄 Cari jamur ajaib", self.search_mushrooms),
                ("⚡ Langsung ke Boss", self.scene_boss)
            ])
        ])

    def search_mushrooms(self):
        found = random.choice([True, True, False])  # 66% chance
        if found:
            item = random.choice(["Potion Besar", "Potion Super", "50 Gold"])
            if "Gold" in item:
                self.add_gold(50)
                messagebox.showinfo("Ditemukan!", "Kamu menemukan koin emas! +50 Gold")
            else:
                self.add_item(item)
            
            # Update mushroom quest
            self.quest_system.update_quest_progress("sub_collect_mushrooms", 1)
        else:
            messagebox.showinfo("Pencarian", "Tidak menemukan apa-apa...")

    # ======== BOSS =========
    def scene_boss(self):
        self.hero.walk_to(400)
        
        # Create boss enemy
        boss = SimpleCharacter(self.canvas, 700, 350, "enemy")
        self.enemies.append(boss)
        
        self.play_script([
            ("Narator", "KING GOBLIN, sang perusak waktu, muncul dengan energi gelapnya!", None),
            ("KING GOBLIN", "HAHAHA! Kamu tidak bisa menghentikanku, pahlawan kecil!", None)
        ], lambda: self.battle_enemy("KING GOBLIN", 120, 20, self.scene_ending))

    def scene_ending(self):
        # Show victory effects
        self.particles.create_explosion(512, 200, 'gold', 30)
        play_sound("victory.wav")
        
        self.play_script([
            ("Narator", "Dengan kekalahan KING GOBlin, aliran waktu kembali normal. Dunia diselamatkan!", None),
            ("Petua", "Terima kasih pahlawan! Kedamaian kembali ke kerajaan kita.", None),
            ("Sistem", "🎉 PETUALANGAN SELESAI! 🎉", [
                ("📊 Lihat Statistik", self.show_stats),
                ("📜 Lihat Quest Progress", self.show_quests),
                ("🔄 Main Lagi", self.start_game),
                ("🚪 Keluar", self.root.quit)
            ])
        ])

    def show_stats(self):
        completed_quests = sum(1 for quest in self.quest_system.quests.values() if quest["completed"])
        total_quests = len(self.quest_system.quests)
        
        stats = f"""
        ⭐ STATISTIK PERMAINAN ⭐
        
        Level: {self.level}
        Gold: {self.gold}
        Quest Completed: {completed_quests}/{total_quests}
        Items Collected: {len(self.inventory)}
        
        🎯 MAIN QUESTS: {sum(1 for q in self.quest_system.get_quests_by_type('main').values() if q['completed'])}/3
        🎪 SUB QUESTS: {sum(1 for q in self.quest_system.get_quests_by_type('sub').values() if q['completed'])}/4
        📅 DAILY QUESTS: {sum(1 for q in self.quest_system.get_quests_by_type('daily').values() if q['completed'])}/3
        """
        messagebox.showinfo("Statistik Akhir", stats)

    # ====================== BATTLE SYSTEM ========================
    def battle_enemy(self, name, hp, damage, on_victory):
        WorkingBattle(self, name, hp, damage, on_victory)

    def game_over(self):
        play_music("game_over.mp3")
        self.play_script([
            ("Narator", "Kamu telah dikalahkan... Tapi petualangan harus terus berjalan!", [
                ("🔄 Coba Lagi", self.start_game),
                ("🚪 Keluar", self.root.quit)
            ])
        ])

# ====================== ENHANCED MAIN MENU ============================
class MainMenu:
    def __init__(self, root):
        self.root = root
        root.title("Petualangan Waktu - Enhanced Edition")
        root.geometry("800x600")
        root.configure(bg="#1a1a2e")
        root.resizable(False, False)

        self.create_menu_ui()

    def create_menu_ui(self):
        # Main frame dengan padding yang cukup
        main_frame = tk.Frame(self.root, bg="#1a1a2e")
        main_frame.pack(fill="both", expand=True, padx=50, pady=80)
        
        # Title - tanpa emoji bermasalah
        title_label = tk.Label(main_frame, 
                             text="PETUALANGAN WAKTU",
                             font=("Arial", 28, "bold"),
                             fg="white",
                             bg="#1a1a2e")
        title_label.pack(pady=(40, 10))
        
        subtitle_label = tk.Label(main_frame,
                                text="Enhanced Edition", 
                                font=("Arial", 16),
                                fg="#e74c3c",
                                bg="#1a1a2e")
        subtitle_label.pack(pady=(0, 30))
        
        # Description - text lengkap dan jelas
        desc_label = tk.Label(main_frame,
                            text="Selamatkan dunia dari kekacauan waktu!",
                            font=("Arial", 12),
                            fg="#cccccc", 
                            bg="#1a1a2e")
        desc_label.pack(pady=(0, 50))
        
        # Menu buttons frame untuk grouping yang rapi
        button_frame = tk.Frame(main_frame, bg="#1a1a2e")
        button_frame.pack(pady=20)
        
        # Button style konsisten
        button_style = {
            "width": 20,
            "height": 2,
            "font": ("Arial", 12, "bold"),
            "border": 0,
            "cursor": "hand2"
        }
        
        start_btn = tk.Button(button_frame, 
                            text="START GAME",
                            bg="#27ae60",
                            fg="white",
                            command=self.start_game,
                            **button_style)
        start_btn.pack(pady=12)
        
        load_btn = tk.Button(button_frame,
                           text="LOAD GAME", 
                           bg="#3498db",
                           fg="white",
                           command=self.load_game,
                           **button_style)
        load_btn.pack(pady=12)
        
        quit_btn = tk.Button(button_frame,
                           text="KELUAR",
                           bg="#e74c3c", 
                           fg="white",
                           command=self.root.quit,
                           **button_style)
        quit_btn.pack(pady=12)
        
        # Credits - dipindah ke bawah
        credits_frame = tk.Frame(main_frame, bg="#1a1a2e")
        credits_frame.pack(side="bottom", pady=20)
        
        credits_label = tk.Label(credits_frame,
                               text="Dibuat dengan Python & Tkinter",
                               font=("Arial", 10),
                               fg="#777777",
                               bg="#1a1a2e")
        credits_label.pack()

    def start_game(self):
        self.root.destroy()
        game = tk.Tk()
        GameApp(game)
        game.mainloop()

    def load_game(self):
        messagebox.showinfo("Load Game", "Fitur load game akan datang di update selanjutnya!")

# ====================== RUN ============================
if __name__ == "__main__":
    pygame.mixer.init()
    root = tk.Tk()
    MainMenu(root)
    root.mainloop()