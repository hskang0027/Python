import pygame
import random
import sys

# 초기화
pygame.init()

# 화면 설정
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Breakout Game')
clock = pygame.time.Clock()
FPS = 60

# 색상
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

class Paddle:
    def __init__(self):
        self.width = 300
        self.height = 15
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 30
        self.speed = 7
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
        self.rect.x = self.x
    
    def draw(self, surface):
        pygame.draw.rect(surface, BLUE, self.rect)
    
    def get_rect(self):
        return self.rect

class Ball:
    def __init__(self, paddle):
        self.radius = 6
        self.x = SCREEN_WIDTH // 2
        self.y = paddle.y - 20
        self.speed_x = 5
        self.speed_y = -5
        self.paddle = paddle
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius, 
                               self.radius * 2, self.radius * 2)
    
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.center = (self.x, self.y)
        
        # 벽 충돌
        if self.x - self.radius < 0 or self.x + self.radius > SCREEN_WIDTH:
            self.speed_x *= -1
        
        if self.y - self.radius < 0:
            self.speed_y *= -1
        
        # 패들 충돌
        if self.rect.colliderect(self.paddle.get_rect()):
            if self.speed_y > 0:
                self.speed_y *= -1
                self.y = self.paddle.y - self.radius - 1
    
    def draw(self, surface):
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius)
    
    def is_dead(self):
        return self.y > SCREEN_HEIGHT

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 5
        self.height = 15
        self.speed = 8
        self.rect = pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
    
    def update(self):
        self.y -= self.speed
        self.rect.y = self.y
    
    def draw(self, surface):
        pygame.draw.rect(surface, YELLOW, self.rect)
    
    def is_dead(self):
        return self.y < 0

class Item:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.speed = 3
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self):
        self.y += self.speed
        self.rect.y = self.y
    
    def draw(self, surface):
        pygame.draw.rect(surface, GREEN, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)
    
    def is_dead(self):
        return self.y > SCREEN_HEIGHT

class Block:
    def __init__(self, x, y, color):
        self.width = 75
        self.height = 15
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.color = color
        self.alive = True
    
    def draw(self, surface):
        if self.alive:
            pygame.draw.rect(surface, self.color, self.rect)
            pygame.draw.rect(surface, WHITE, self.rect, 1)
    
    def check_collision(self, ball):
        if self.alive and self.rect.colliderect(ball.rect):
            self.alive = False
            ball.speed_y *= -1
            return True
        return False

class Game:
    def __init__(self):
        self.paddle = Paddle()
        self.ball = Ball(self.paddle)
        self.blocks = self.create_blocks()
        self.bullets = []
        self.items = []
        self.has_weapon = False
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.won = False
    
    def create_blocks(self):
        blocks = []
        colors = [
            (255, 0, 127),      # 핫핑크
            (255, 20, 147),     # 딥핑크
            (0, 255, 255),      # 시안
            (0, 255, 127),      # 스프링그린
            (255, 215, 0),      # 골드
            (138, 43, 226),     # 블루바이올렛
            (255, 69, 0),       # 오렌지레드
            (50, 205, 50),      # 라임그린
            (30, 144, 255),     # 닷지블루
            (255, 105, 180)     # 핫핑크
        ]
        rows = 5
        cols = 10
        for row in range(rows):
            for col in range(cols):
                x = col * 80
                y = row * 20 + 40
                color = colors[col % len(colors)]
                blocks.append(Block(x, y, color))
        return blocks
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and (self.game_over or self.won):
                    self.__init__()
                elif event.key == pygame.K_SPACE and self.has_weapon:
                    # 총알 발사
                    self.bullets.append(Bullet(self.paddle.x + self.paddle.width // 2, self.paddle.y))
        return True
    
    def update(self):
        if self.game_over or self.won:
            return
        
        self.paddle.handle_input()
        self.ball.update()
        
        # 블록 충돌 감지
        for block in self.blocks:
            if block.check_collision(self.ball):
                self.score += 10
                # 아이템 드롭 (30% 확률)
                if random.random() < 0.3:
                    self.items.append(Item(block.rect.centerx, block.rect.centery))
        
        # 아이템 업데이트
        for item in self.items[:]:
            item.update()
            # 패들과 충돌
            if item.rect.colliderect(self.paddle.get_rect()):
                self.has_weapon = True
                self.items.remove(item)
            elif item.is_dead():
                self.items.remove(item)
        
        # 총알 업데이트
        for bullet in self.bullets[:]:
            bullet.update()
            
            # 블록과 충돌
            for block in self.blocks:
                if block.alive and bullet.rect.colliderect(block.rect):
                    block.alive = False
                    self.score += 10
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    # 아이템 드롭
                    if random.random() < 0.3:
                        self.items.append(Item(block.rect.centerx, block.rect.centery))
                    break
            
            if bullet in self.bullets and bullet.is_dead():
                self.bullets.remove(bullet)
        
        # 볼이 떨어짐
        if self.ball.is_dead():
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                self.ball = Ball(self.paddle)
        
        # 모든 블록 제거됨
        if all(not block.alive for block in self.blocks):
            self.won = True
    
    def draw(self, surface):
        surface.fill(BLACK)
        
        # 게임 요소 그리기
        self.paddle.draw(surface)
        self.ball.draw(surface)
        for block in self.blocks:
            block.draw(surface)
        for item in self.items:
            item.draw(surface)
        for bullet in self.bullets:
            bullet.draw(surface)
        
        # UI 그리기
        font = pygame.font.SysFont('comicsans', 30)
        score_text = font.render(f'Score: {self.score}', True, WHITE)
        lives_text = font.render(f'Lives: {self.lives}', True, WHITE)
        surface.blit(score_text, (10, 10))
        surface.blit(lives_text, (SCREEN_WIDTH - 200, 10))
        
        # 무기 상태 표시
        if self.has_weapon:
            weapon_text = font.render('Weapon: ON', True, YELLOW)
            surface.blit(weapon_text, (SCREEN_WIDTH // 2 - 100, 10))
        
        # 게임 오버 또는 승리
        if self.game_over:
            font_large = pygame.font.SysFont('comicsans', 60)
            game_over_text = font_large.render('GAME OVER', True, RED)
            surface.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                                          SCREEN_HEIGHT // 2 - 100))
            font_small = pygame.font.SysFont('comicsans', 24)
            restart_text = font_small.render('Press SPACE to restart', True, WHITE)
            surface.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                                        SCREEN_HEIGHT // 2 + 50))
        
        if self.won:
            font_large = pygame.font.SysFont('comicsans', 60)
            win_text = font_large.render('YOU WON!', True, GREEN)
            surface.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, 
                                    SCREEN_HEIGHT // 2 - 100))
            font_small = pygame.font.SysFont('comicsans', 24)
            restart_text = font_small.render('Press SPACE to restart', True, WHITE)
            surface.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                                        SCREEN_HEIGHT // 2 + 50))
        
        pygame.display.flip()

def main():
    game = Game()
    running = True
    
    while running:
        running = game.handle_events()
        game.update()
        game.draw(screen)
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()