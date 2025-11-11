#test.py

print("aaa")

# 간단한 테트리스 구현 (pygame 필요)
import pygame
import random
import sys

# 화면 설정
CELL_SIZE = 30
COLS = 10
ROWS = 20
WIDTH = CELL_SIZE * COLS
HEIGHT = CELL_SIZE * ROWS
FPS = 60
FALL_EVENT = pygame.USEREVENT + 1
FALL_SPEED = 700  # ms

# 색상
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
WHITE = (255, 255, 255)
COLORS = [
    (0, 255, 255),  # I
    (0, 0, 255),    # J
    (255, 165, 0),  # L
    (255, 255, 0),  # O
    (0, 255, 0),    # S
    (128, 0, 128),  # T
    (255, 0, 0)     # Z
]

# 블록 모양 (회전은 각 블록의 회전 상태 리스트로 관리)
S = [['.....',
      '.....',
      '..XX.',
      '.XX..',
      '.....'],
     ['.....',
      '..X..',
      '..XX.',
      '...X.',
      '.....']]

Z = [['.....',
      '.....',
      '.XX..',
      '..XX.',
      '.....'],
     ['.....',
      '..X..',
      '.XX..',
      '.X...',
      '.....']]

I = [['..X..',
      '..X..',
      '..X..',
      '..X..',
      '.....'],
     ['.....',
      '.....',
      'XXXX.',
      '.....',
      '.....']]

O = [['.....',
      '.....',
      '.XX..',
      '.XX..',
      '.....']]

J = [['.....',
      '.X...',
      '.XXX.',
      '.....',
      '.....'],
     ['.....',
      '..XX.',
      '..X..',
      '..X..',
      '.....'],
     ['.....',
      '.....',
      '.XXX.',
      '...X.',
      '.....'],
     ['.....',
      '..X..',
      '..X..',
      '.XX..',
      '.....']]

L = [['.....',
      '...X.',
      '.XXX.',
      '.....',
      '.....'],
     ['.....',
      '..X..',
      '..X..',
      '..XX.',
      '.....'],
     ['.....',
      '.....',
      '.XXX.',
      '.X...',
      '.....'],
     ['.....',
      '.XX..',
      '..X..',
      '..X..',
      '.....']]

T = [['.....',
      '..X..',
      '.XXX.',
      '.....',
      '.....'],
     ['.....',
      '..X..',
      '..XX.',
      '..X..',
      '.....'],
     ['.....',
      '.....',
      '.XXX.',
      '..X..',
      '.....'],
     ['.....',
      '..X..',
      '.XX..',
      '..X..',
      '.....']]

SHAPES = [S, Z, I, O, J, L, T]

class Piece:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = COLORS[SHAPES.index(shape)]
        self.rotation = 0

def create_grid(locked_positions={}):
    grid = [[BLACK for _ in range(COLS)] for _ in range(ROWS)]
    for (col, row), color in locked_positions.items():
        if 0 <= row < ROWS and 0 <= col < COLS:
            grid[row][col] = color
    return grid

def convert_shape_format(piece):
    positions = []
    format = piece.shape[piece.rotation % len(piece.shape)]

    for i, line in enumerate(format):
        row = list(line)
        for j, column in enumerate(row):
            if column == 'X':
                positions.append((piece.x + j - 2, piece.y + i - 4))
    return positions

def valid_space(piece, grid):
    accepted_positions = [(j, i) for i in range(ROWS) for j in range(COLS) if grid[i][j] == BLACK]
    formatted = convert_shape_format(piece)
    for pos in formatted:
        if pos not in accepted_positions:
            if pos[1] > -1:
                return False
    return True

def check_lost(positions):
    for (col, row) in positions:
        if row < 1:
            return True
    return False

def get_shape():
    return Piece(COLS // 2, 0, random.choice(SHAPES))

def draw_grid(surface, grid):
    for i in range(ROWS):
        for j in range(COLS):
            pygame.draw.rect(surface, grid[i][j],
                             (j * CELL_SIZE, i * CELL_SIZE, CELL_SIZE, CELL_SIZE), 0)
    # 격자선
    for i in range(ROWS + 1):
        pygame.draw.line(surface, GRAY, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE))
    for j in range(COLS + 1):
        pygame.draw.line(surface, GRAY, (j * CELL_SIZE, 0), (j * CELL_SIZE, HEIGHT))

def clear_rows(grid, locked):
    inc = 0
    for i in range(ROWS - 1, -1, -1):
        row = grid[i]
        if BLACK not in row:
            inc += 1
            # 해당 행의 블록들을 locked에서 제거
            for j in range(COLS):
                try:
                    del locked[(j, i)]
                except:
                    continue
    if inc > 0:
        # 아래로 블록 이동
        new_locked = {}
        for (col, row), color in sorted(locked.items(), key=lambda x: x[0][1], reverse=True):
            new_row = row + inc
            new_locked[(col, new_row)] = color
        locked.clear()
        locked.update(new_locked)
    return inc

def draw_window(surface, grid, score=0):
    surface.fill(BLACK)
    # 점수
    font = pygame.font.SysFont('comicsans', 30)
    label = font.render(f'Score: {score}', True, WHITE)
    surface.blit(label, (WIDTH + 10, 10))
    # 게임 필드
    draw_grid(surface, grid)
    pygame.draw.rect(surface, WHITE, (0, 0, WIDTH, HEIGHT), 4)

def draw_next_shape(surface, shape):
    font = pygame.font.SysFont('comicsans', 24)
    label = font.render('Next', True, WHITE)
    surface.blit(label, (WIDTH + 10, 50))
    format = shape.shape[shape.rotation % len(shape.shape)]
    for i, line in enumerate(format):
        for j, c in enumerate(line):
            if c == 'X':
                pygame.draw.rect(surface, shape.color,
                                 (WIDTH + 30 + j * CELL_SIZE, 80 + i * CELL_SIZE, CELL_SIZE, CELL_SIZE), 0)

def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH + 200, HEIGHT))
    pygame.display.set_caption('Tetris')
    clock = pygame.time.Clock()
    locked_positions = {}
    grid = create_grid(locked_positions)

    change_piece = False
    run = True
    current_piece = get_shape()
    next_piece = get_shape()
    fall_time = 0
    score = 0

    pygame.time.set_timer(FALL_EVENT, FALL_SPEED)

    while run:
        clock.tick(FPS)
        grid = create_grid(locked_positions)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                pygame.quit()
                sys.exit()

            if event.type == FALL_EVENT:
                current_piece.y += 1
                if not valid_space(current_piece, grid) and current_piece.y > 0:
                    current_piece.y -= 1
                    change_piece = True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current_piece.x -= 1
                    if not valid_space(current_piece, grid):
                        current_piece.x += 1
                elif event.key == pygame.K_RIGHT:
                    current_piece.x += 1
                    if not valid_space(current_piece, grid):
                        current_piece.x -= 1
                elif event.key == pygame.K_DOWN:
                    current_piece.y += 1
                    if not valid_space(current_piece, grid):
                        current_piece.y -= 1
                elif event.key == pygame.K_UP:
                    current_piece.rotation = (current_piece.rotation + 1) % len(current_piece.shape)
                    if not valid_space(current_piece, grid):
                        current_piece.rotation = (current_piece.rotation - 1) % len(current_piece.shape)
                elif event.key == pygame.K_SPACE:
                    # 하드드롭
                    while valid_space(current_piece, grid):
                        current_piece.y += 1
                    current_piece.y -= 1
                    change_piece = True
                elif event.key == pygame.K_p:
                    # 일시정지
                    paused = True
                    font = pygame.font.SysFont('comicsans', 50)
                    text = font.render('PAUSED', True, WHITE)
                    win.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - text.get_height() // 2))
                    pygame.display.update()
                    while paused:
                        for e in pygame.event.get():
                            if e.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            if e.type == pygame.KEYDOWN and e.key == pygame.K_p:
                                paused = False

        shape_pos = convert_shape_format(current_piece)

        # 현재 조각을 그리기 (임시)
        for (x, y) in shape_pos:
            if y > -1:
                grid[y][x] = current_piece.color

        # 충돌하여 고정되는 경우 처리
        if change_piece:
            for pos in shape_pos:
                if pos[1] > -1:
                    locked_positions[(pos[0], pos[1])] = current_piece.color
            current_piece = next_piece
            next_piece = get_shape()
            change_piece = False
            # 줄 제거 및 점수 증가
            cleared = clear_rows(grid, locked_positions)
            if cleared > 0:
                score += cleared * 100
                # 속도 증가 (옵션)
                new_speed = max(100, FAll_SPEED := FAll_SPEED if False else FAll_SPEED)  # noop to avoid lint
            if check_lost(locked_positions):
                run = False

        draw_window(win, grid, score)
        draw_next_shape(win, next_piece)
        pygame.display.update()

    # 게임 오버 화면
    font = pygame.font.SysFont('comicsans', 60)
    label = font.render('GAME OVER', True, WHITE)
    win.blit(label, (WIDTH // 2 - label.get_width() // 2, HEIGHT // 2 - label.get_height() // 2))
    pygame.display.update()
    pygame.time.delay(2000)
    pygame.quit()

if __name__ == '__main__':
    main()

