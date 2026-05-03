import pygame
import random
from PIL import Image


# ===== Завантаження картинки через Pillow =====
def load_image(path, size):
    img = Image.open(path)          # відкриваємо файл
    img = img.resize(size)          # змінюємо розмір
    return pygame.image.fromstring(img.tobytes(), img.size, img.mode)
    # конвертуємо в формат pygame


# ===== КУЛЯ =====
class Bullet:
    def __init__(self, x, y):
        # прямокутник = позиція + розмір
        self.rect = pygame.Rect(x, y, 5, 10)
        self.speed = 10

    def update(self):
        # рух вгору
        self.rect.y -= self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 255), self.rect)


# ===== ВОРОГ =====
class Enemy:
    def __init__(self, x, y, level, image):
        self.rect = pygame.Rect(x, y, 50, 50)

        # складність росте з рівнем
        self.speed = 1 + level
        self.hp = 20 + level * 10

        self.image = image

    def update(self):
        # рух вниз
        self.rect.y += self.speed

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)


# ===== ГРАВЕЦЬ =====
class Player:
    def __init__(self, x, y, image):
        self.rect = pygame.Rect(x, y, 60, 60)

        self.speed = 5
        self.hp = 100

        # прокачка
        self.weapon_level = 1
        self.armor_level = 1

        self.image = image

        # таймер для автострільби
        self.shoot_timer = 0

    def move(self, keys):
        # рух вліво / вправо
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed

    def shoot(self, bullets):
        # автострільба кожні N кадрів
        self.shoot_timer += 1

        if self.shoot_timer > 15:
            bullets.append(Bullet(self.rect.x + 25, self.rect.y))
            self.shoot_timer = 0

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)


# ===== ОСНОВНИЙ КЛАС ГРИ =====
class Game:
    def __init__(self):
        pygame.init()

        # розмір вікна
        self.WIDTH, self.HEIGHT = 800, 600
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Mars Defender")

        self.clock = pygame.time.Clock()

        # завантаження спрайтів
        self.player_img = load_image("player.png", (60, 60))
        self.enemy_img = load_image("enemy.png", (50, 50))

        # створення гравця
        self.player = Player(self.WIDTH // 2, self.HEIGHT - 100, self.player_img)

        self.bullets = []
        self.enemies = []

        self.level = 1

        self.spawn_enemies()

    def spawn_enemies(self):
        # створюємо ворогів залежно від рівня
        for _ in range(self.level * 3):
            x = random.randint(0, self.WIDTH - 50)
            y = random.randint(-600, -40)

            self.enemies.append(
                Enemy(x, y, self.level, self.enemy_img)
            )

    def update(self):
        keys = pygame.key.get_pressed()

        # рух і стрільба гравця
        self.player.move(keys)
        self.player.shoot(self.bullets)

        # ===== КУЛІ =====
        for bullet in self.bullets[:]:  # копія списку (щоб можна було видаляти)
            bullet.update()

            if bullet.rect.y < 0:
                self.bullets.remove(bullet)

        # ===== ВОРОГИ =====
        for enemy in self.enemies[:]:
            enemy.update()

            # перевірка попадання кулі
            for bullet in self.bullets[:]:
                if enemy.rect.colliderect(bullet.rect):
                    enemy.hp -= 10 * self.player.weapon_level
                    self.bullets.remove(bullet)

                    # якщо ворог помер
                    if enemy.hp <= 0:
                        self.enemies.remove(enemy)
                    break

            # зіткнення з гравцем
            if enemy.rect.colliderect(self.player.rect):
                self.player.hp -= 10 // self.player.armor_level
                self.enemies.remove(enemy)

        # якщо ворогів нема → новий рівень
        if not self.enemies:
            self.level += 1
            self.spawn_enemies()

    def draw(self):
        # фон (марс)
        self.screen.fill((40, 0, 0))

        self.player.draw(self.screen)

        for bullet in self.bullets:
            bullet.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        pygame.display.flip()

    def run(self):
        running = True

        while running:
            # обробка подій (закриття вікна)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # програш
            if self.player.hp <= 0:
                running = False

            self.update()
            self.draw()

            # 60 FPS
            self.clock.tick(60)

        pygame.quit()