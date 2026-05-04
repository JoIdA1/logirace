import pygame
import customtkinter as ctk
from PIL import Image
import random
import numpy as np
import os

# ===================== LOADERS =====================
def pil_img(path, size, color):
    if os.path.exists(path):
        img = Image.open(path).convert("RGBA")
    else:
        img = Image.new("RGBA", size, color)
    return img.resize(size)

def pg_img(path, size, color):
    img = pil_img(path, size, color)
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)

# ===================== SOUND =====================
def sound(freq):
    sr = 44100
    t = np.linspace(0,0.08,int(sr*0.08),False)
    w = np.sin(2*np.pi*freq*t)
    a = np.int16(w*32767)
    s = np.column_stack((a,a))
    return pygame.sndarray.make_sound(s)

def init_sound():
    pygame.mixer.init()
    global shoot_s, hit_s, boss_s
    shoot_s = sound(600)
    hit_s = sound(200)
    boss_s = sound(120)

shoot_s = hit_s = boss_s = None

# ===================== BASE =====================
class Base:
    def __init__(self):
        self.coins = 0
        self.weapon = 1
        self.armor = 1

    def up_w(self):
        if self.coins >= 50:
            self.weapon += 1
            self.coins -= 50

    def up_a(self):
        if self.coins >= 50:
            self.armor += 1
            self.coins -= 50

# ===================== GAME =====================
class Game:
    def __init__(self, base):
        pygame.init()
        init_sound()

        self.base = base
        self.screen = pygame.display.set_mode((800,600))
        self.clock = pygame.time.Clock()

        self.ship = pg_img("player.png",(80,80),(100,200,255,255))
        self.enemy_img = pg_img("enemy.png",(50,50),(200,50,50,255))
        self.boss_img = pg_img("boss.png",(140,140),(120,0,0,255))
        self.bg = pg_img("mission.png",(800,600),(30,0,0,255))

        self.x = 400
        self.hp = 100

        self.level = 1

        self.bullets = []
        self.enemies = []
        self.boss = None

        # ===================== INFINITE STREAM =====================
        self.spawn_timer = 0
        self.spawn_delay = 40

        # particles
        self.particles = [[random.randint(0,800),random.randint(0,600),random.randint(1,3)] for _ in range(50)]

    # ===================== BOSS =====================
    def spawn_boss(self):
        self.boss = {
            "x": 300,
            "y": -120,
            "hp": 150 + self.level * 70,
            "speed": 1 + self.level * 0.25
        }

    # ===================== MAIN LOOP =====================
    def run(self):
        running = True

        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return "menu"

            keys = pygame.key.get_pressed()

            if keys[pygame.K_LEFT]:
                self.x -= 5
            if keys[pygame.K_RIGHT]:
                self.x += 5

            # shoot
            if pygame.time.get_ticks() % max(8,18-self.base.weapon*2) == 0:
                self.bullets.append([self.x+25,500])
                shoot_s.play()

            for b in self.bullets:
                b[1] -= 10

            # ===================== INFINITE ENEMY STREAM =====================
            self.spawn_timer += 1

            if self.spawn_timer >= self.spawn_delay:
                self.spawn_timer = 0

                self.enemies.append([
                    random.randint(0,750),
                    -50,
                    20 + self.level * 3
                ])

            # difficulty grows
            if self.spawn_delay > 12:
                self.spawn_delay -= 0.0005

            # particles
            for p in self.particles:
                p[1] -= p[2]
                if p[1] < 0:
                    p[0] = random.randint(0,800)
                    p[1] = 600

            # ===================== ENEMIES =====================
            for e in self.enemies[:]:
                e[1] += 2 + self.level * 0.2

                if e[1] > 600:
                    self.hp -= 5 * self.base.armor
                    self.enemies.remove(e)
                    continue

                for b in self.bullets[:]:
                    if abs(b[0]-e[0]) < 30 and abs(b[1]-e[1]) < 30:
                        e[2] -= 10 * self.base.weapon
                        self.bullets.remove(b)
                        hit_s.play()

                        if e[2] <= 0:
                            self.base.coins += 10 + self.level
                            self.enemies.remove(e)
                        break

            # ===================== BOSS SYSTEM =====================
            if self.level % 3 == 0 and self.boss is None:
                self.spawn_boss()

            if self.boss:
                self.boss["y"] += self.boss["speed"]

                for b in self.bullets[:]:
                    if abs(b[0]-self.boss["x"]) < 70 and abs(b[1]-self.boss["y"]) < 70:
                        self.boss["hp"] -= 10 * self.base.weapon
                        self.bullets.remove(b)
                        boss_s.play()

                if self.boss["hp"] <= 0:
                    self.base.coins += 150 + self.level * 20
                    self.level += 1
                    self.boss = None

            # death
            if self.hp <= 0:
                return "base"

            # ===================== DRAW =====================
            self.screen.blit(self.bg,(0,0))

            for p in self.particles:
                pygame.draw.circle(self.screen,(120,40,40),(p[0],p[1]),2)

            self.screen.blit(self.ship,(self.x,500))

            for e in self.enemies:
                self.screen.blit(self.enemy_img,(e[0],e[1]))

            if self.boss:
                self.screen.blit(self.boss_img,(self.boss["x"],self.boss["y"]))
                pygame.draw.rect(self.screen,(255,0,0),(200,20,self.boss["hp"],10))

            for b in self.bullets:
                pygame.draw.rect(self.screen,(255,255,255),(*b,5,10))

            pygame.draw.rect(self.screen,(255,0,0),(20,20,self.hp*2,10))

            pygame.display.flip()
            self.clock.tick(60)

# ===================== MENU =====================
class Menu:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        self.app = ctk.CTk()
        self.app.geometry("800x600")

        bg = pil_img("menu.png",(800,600),(20,0,0))
        self.bg = ctk.CTkImage(light_image=bg,dark_image=bg,size=(800,600))

        ctk.CTkLabel(self.app,image=self.bg,text="").place(x=0,y=0)

        ctk.CTkLabel(self.app,text="MARS DEFENDER",font=("Arial",30)).pack(pady=50)

        ctk.CTkButton(self.app,text="ENTER BASE",command=self.go).pack(pady=10)
        ctk.CTkButton(self.app,text="EXIT",command=self.app.destroy).pack()

        self.res = "menu"

    def go(self):
        self.app.destroy()
        self.res = "base"

    def run(self):
        self.app.mainloop()
        return self.res

# ===================== BASE =====================
class BaseUI:
    def __init__(self, base):
        self.base = base
        ctk.set_appearance_mode("dark")
        self.app = ctk.CTk()
        self.app.geometry("800x600")

        bg = pil_img("marsbase.png",(800,600),(40,0,0))
        self.bg = ctk.CTkImage(light_image=bg,dark_image=bg,size=(800,600))

        ctk.CTkLabel(self.app,image=self.bg,text="").place(x=0,y=0)

        frame = ctk.CTkFrame(self.app,fg_color="#330000")
        frame.place(relx=0.5,rely=0.5,anchor="center")

        ctk.CTkLabel(frame,text="MARS BASE",font=("Arial",30)).pack(pady=10)

        self.info = ctk.CTkLabel(frame,text="")
        self.info.pack()

        ctk.CTkButton(frame,text="UP WEAPON",command=self.upw).pack()
        ctk.CTkButton(frame,text="UP ARMOR",command=self.upa).pack()
        ctk.CTkButton(frame,text="START",command=self.start).pack()
        ctk.CTkButton(frame,text="MENU",command=self.menu).pack()

        self.res = None
        self.refresh()

    def refresh(self):
        self.info.configure(text=f"Coins:{self.base.coins}\nWeapon:{self.base.weapon}\nArmor:{self.base.armor}")

    def upw(self):
        self.base.up_w()
        self.refresh()

    def upa(self):
        self.base.up_a()
        self.refresh()

    def start(self):
        self.app.destroy()
        self.res = "game"

    def menu(self):
        self.app.destroy()
        self.res = "menu"

    def run(self):
        self.app.mainloop()
        return self.res

# ===================== CONTROLLER =====================
class Controller:
    def __init__(self):
        self.base = Base()

    def run(self):
        while True:
            m = Menu().run()
            if m == "menu":
                break

            while True:
                b = BaseUI(self.base).run()

                if b == "game":
                    r = Game(self.base).run()
                    if r == "base":
                        continue

                if b == "menu":
                    break

# ===================== START =====================
if __name__ == "__main__":
    Controller().run()