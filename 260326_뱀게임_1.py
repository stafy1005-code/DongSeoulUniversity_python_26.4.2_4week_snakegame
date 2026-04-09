import sys
import os
import random
import pygame
from pygame.locals import (
    QUIT, KEYDOWN, MOUSEBUTTONDOWN,
    K_LEFT, K_RIGHT, K_UP, K_DOWN, K_ESCAPE, Rect
)

pygame.init()

# =========================
# 기본 설정
# =========================
SCREEN_W, SCREEN_H = 600, 600
CELL_SIZE = 30
GRID_W, GRID_H = SCREEN_W // CELL_SIZE, SCREEN_H // CELL_SIZE
START_LENGTH = 3

SURFACE = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Snake Game")
CLOCK = pygame.time.Clock()

# 렌더링 FPS (화면 갱신)
RENDER_FPS = 60

# 색상
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (70, 70, 70)
LIGHT_GRAY = (185, 185, 185)
YELLOW = (255, 220, 70)
RED = (210, 70, 70)
BLUE = (70, 120, 220)
DARK_BLUE = (35, 55, 110)
PANEL = (35, 35, 45)
CONTENT_BG = (20, 20, 30)
TOP_BAR = (15, 20, 35)
OVERLAY_RGBA = (0, 0, 0, 170)

# 메뉴 UI
MENU_BUTTON_RECT = Rect(10, 10, 95, 36)
POPUP_RECT = Rect(110, 40, 380, 520)
CONTENT_RECT = Rect(140, 390, 320, 130)

MENU_ITEMS = ["다시시작", "랭킹", "도움말", "환경설정", "게임종료"]
SPEED_MIN = 4
SPEED_MAX = 14

DIRS = {
    K_LEFT: (-1, 0),
    K_RIGHT: (1, 0),
    K_UP: (0, -1),
    K_DOWN: (0, 1),
}

# 현재 코드 파일이 있는 폴더
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# =========================
# 예비 절대 경로
# =========================
ABS_BG = r"D:\2112059\26.3.26 4주차 뱀게임\뱀 게임 맵.png"
ABS_APPLE = r"D:\2112059\26.3.26 4주차 뱀게임\사과.png"
ABS_HEAD = r"D:\2112059\26.3.26 4주차 뱀게임\뱀머리.png"
ABS_BODY = r"D:\2112059\26.3.26 4주차 뱀게임\뱀몸통.png"
ABS_TAIL = r"D:\2112059\26.3.26 4주차 뱀게임\뱀꼬리.png"
ABS_CORNER = r"D:\2112059\26.3.26 4주차 뱀게임\뱀꼬리꺽인점.png"

# 코너 이미지는 선택 사항
ABS_CORNER = None


# =========================
# 유틸
# =========================
def pos_to_px(pos):
    return pos[0] * CELL_SIZE, pos[1] * CELL_SIZE


def pos_to_rect(pos):
    x, y = pos_to_px(pos)
    return Rect(x, y, CELL_SIZE, CELL_SIZE)

def make_font(size, bold=False):
    return pygame.font.SysFont("malgungothic", size, bold=bold)


def find_first_asset(names, fallback_abs=None):
    if isinstance(names, str):
        names = [names]

    for name in names:
        local_path = os.path.join(BASE_DIR, name)
        if os.path.exists(local_path):
            return local_path

    if fallback_abs and os.path.exists(fallback_abs):
        return fallback_abs

    return None


def load_scaled_image(names, fallback_abs=None, size=None):
    path = find_first_asset(names, fallback_abs)
    if path is None:
        return None

    try:
        image = pygame.image.load(path).convert_alpha()
        if size is not None:
            image = pygame.transform.smoothscale(image, size)
        return image
    except Exception:
        return None


def pos_to_px(pos):
    return pos[0] * CELL_SIZE, pos[1] * CELL_SIZE


def blit_image_center(surface, image, cell_rect, offset=(0, 0)):
    img_rect = image.get_rect(center=cell_rect.center)
    img_rect.x += offset[0]
    img_rect.y += offset[1]
    surface.blit(image, img_rect.topleft)


def rotate_image_for_direction(image, direction):
    """
    기본 이미지가 '오른쪽'을 향한다고 가정
    """
    if image is None:
        return None

    if direction == (1, 0):      # 오른쪽
        return image
    if direction == (-1, 0):     # 왼쪽
        return pygame.transform.rotate(image, 180)
    if direction == (0, -1):     # 위
        return pygame.transform.rotate(image, 90)
    if direction == (0, 1):      # 아래
        return pygame.transform.rotate(image, -90)
    return image

def rotate_head_tail_for_direction(image, direction):
    """
    머리/꼬리 이미지는 현재 기준이 몸통 기준과 180도 반대라서
    방향 회전 후 한 번 더 180도 보정
    """
    img = rotate_image_for_direction(image, direction)
    return pygame.transform.rotate(img, 180)

def is_opposite(a, b):
    return a[0] == -b[0] and a[1] == -b[1]


def sample_visible_color(image, default=(0, 210, 230)):
    if image is None:
        return default

    w, h = image.get_width(), image.get_height()
    sample_points = [
        (w // 2, h // 2),
        (w // 2, h // 3),
        (w // 2, 2 * h // 3),
        (w // 3, h // 2),
        (2 * w // 3, h // 2),
    ]

    for x, y in sample_points:
        try:
            c = image.get_at((x, y))
            if len(c) >= 4 and c[3] > 20:
                return (c[0], c[1], c[2])
        except Exception:
            pass

    return default


def create_default_head_surface():
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    color = (65, 215, 80)
    pygame.draw.rect(surf, color, (3, 4, CELL_SIZE - 9, CELL_SIZE - 8), border_radius=7)
    pygame.draw.polygon(
        surf, color,
        [(CELL_SIZE - 8, 4), (CELL_SIZE - 2, CELL_SIZE // 2), (CELL_SIZE - 8, CELL_SIZE - 4)]
    )
    pygame.draw.circle(surf, BLACK, (CELL_SIZE - 11, CELL_SIZE // 2 - 4), 2)
    pygame.draw.circle(surf, BLACK, (CELL_SIZE - 11, CELL_SIZE // 2 + 4), 2)
    return surf


def create_default_tail_surface(color):
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    thickness = max(8, CELL_SIZE // 3)
    cy = CELL_SIZE // 2
    pygame.draw.rect(
        surf, color,
        (2, cy - thickness // 2, CELL_SIZE - 10, thickness),
        border_radius=thickness // 2
    )
    pygame.draw.polygon(
        surf, color,
        [(CELL_SIZE - 10, 5), (CELL_SIZE - 2, cy), (CELL_SIZE - 10, CELL_SIZE - 5)]
    )
    return surf


def create_default_straight_body_surface(color):
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    thickness = max(10, CELL_SIZE // 3 + 1)
    cy = CELL_SIZE // 2
    pygame.draw.rect(
        surf, color,
        (2, cy - thickness // 2, CELL_SIZE - 4, thickness),
        border_radius=thickness // 2
    )
    return surf


def create_default_corner_surface(color):
    """
    기본 방향: 오른쪽 + 아래로 연결되는 ㄴ 모양
    """
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    thickness = max(10, CELL_SIZE // 3 + 1)
    cx = CELL_SIZE // 2
    cy = CELL_SIZE // 2
    half = thickness // 2

    # 중앙에서 오른쪽
    pygame.draw.rect(
        surf, color,
        (cx - half, cy - half, CELL_SIZE - (cx - half), thickness),
        border_radius=half
    )

    # 중앙에서 아래
    pygame.draw.rect(
        surf, color,
        (cx - half, cy - half, thickness, CELL_SIZE - (cy - half)),
        border_radius=half
    )

    # 중앙 연결부
    pygame.draw.circle(surf, color, (cx, cy), half + 1)
    return surf


def rotate_corner_for_dirs(image, dir_a, dir_b):
    """
    원본 코너 이미지 방향:
    LEFT + DOWN
    즉, 왼쪽으로 이어지다가 아래로 꺾이는 형태가 기본
    """
    pair = frozenset([dir_a, dir_b])

    angle_map = {
        frozenset([(-1, 0), (0, 1)]): 0,      # 왼쪽 + 아래
        frozenset([(-1, 0), (0, -1)]): 90,    # 왼쪽 + 위
        frozenset([(1, 0), (0, -1)]): 180,    # 오른쪽 + 위
        frozenset([(1, 0), (0, 1)]): 270,     # 오른쪽 + 아래
    }

    angle = angle_map.get(pair, 0)
    return pygame.transform.rotate(image, angle)


def draw_button(surface, rect, text, font, active=False, fill=None):
    if fill is None:
        fill = BLUE if active else DARK_BLUE
    pygame.draw.rect(surface, fill, rect, border_radius=8)
    pygame.draw.rect(surface, WHITE, rect, 2, border_radius=8)
    text_surf = font.render(text, True, WHITE)
    text_rect = text_surf.get_rect(center=rect.center)
    surface.blit(text_surf, text_rect)


def add_food(foods, snake):
    while True:
        pos = (random.randint(0, GRID_W - 1), random.randint(0, GRID_H - 1))
        if pos not in foods and pos not in snake:
            foods.append(pos)
            return


def move_food(foods, snake, eaten_pos):
    if eaten_pos in foods:
        foods.remove(eaten_pos)
    add_food(foods, snake)


def save_score(rankings, score):
    if score <= 0:
        return
    rankings.append(score)
    rankings.sort(reverse=True)
    del rankings[10:]


def get_score_from_length(length):
    return max(0, length - START_LENGTH)


def reset_game():
    cx = GRID_W // 2
    cy = GRID_H // 2

    snake = [
        (cx, cy),       # 머리
        (cx - 1, cy),   # 몸통
        (cx - 2, cy),   # 꼬리
    ]
    foods = []
    for _ in range(10):
        add_food(foods, snake)

    direction = (1, 0)
    pending_direction = direction
    game_over = False
    score_saved = False
    return snake, foods, direction, pending_direction, game_over, score_saved


# =========================
# 메뉴 UI
# =========================
def get_menu_item_rects():
    rects = {}
    x = POPUP_RECT.x + 50
    y = POPUP_RECT.y + 55
    w = POPUP_RECT.width - 100
    h = 46
    gap = 10

    for i, name in enumerate(MENU_ITEMS):
        rects[name] = Rect(x, y + i * (h + gap), w, h)

    return rects


def get_setting_rects():
    minus_rect = Rect(CONTENT_RECT.x + 35, CONTENT_RECT.y + 68, 50, 35)
    plus_rect = Rect(CONTENT_RECT.right - 85, CONTENT_RECT.y + 68, 50, 35)
    return minus_rect, plus_rect


def draw_menu_popup(surface, selected_menu, rankings, speed):
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill(OVERLAY_RGBA)
    surface.blit(overlay, (0, 0))

    pygame.draw.rect(surface, PANEL, POPUP_RECT, border_radius=14)
    pygame.draw.rect(surface, WHITE, POPUP_RECT, 2, border_radius=14)

    title_font = make_font(30, True)
    btn_font = make_font(24, True)
    body_font = make_font(20)
    small_font = make_font(18)

    title = title_font.render("게임 메뉴", True, WHITE)
    surface.blit(title, title.get_rect(center=(POPUP_RECT.centerx, POPUP_RECT.y + 28)))

    button_rects = get_menu_item_rects()
    for name in MENU_ITEMS:
        draw_button(surface, button_rects[name], name, btn_font, active=(selected_menu == name))

    pygame.draw.rect(surface, CONTENT_BG, CONTENT_RECT, border_radius=10)
    pygame.draw.rect(surface, LIGHT_GRAY, CONTENT_RECT, 2, border_radius=10)

    if selected_menu == "랭킹":
        header = body_font.render("세션 랭킹 TOP 5", True, WHITE)
        surface.blit(header, (CONTENT_RECT.x + 15, CONTENT_RECT.y + 12))

        if rankings:
            for i, rank_score in enumerate(rankings[:5], start=1):
                line = small_font.render(f"{i}위  -  {rank_score}점", True, WHITE)
                surface.blit(line, (CONTENT_RECT.x + 20, CONTENT_RECT.y + 40 + (i - 1) * 18))
        else:
            line = small_font.render("아직 저장된 점수가 없습니다.", True, WHITE)
            surface.blit(line, (CONTENT_RECT.x + 20, CONTENT_RECT.y + 52))

    elif selected_menu == "도움말":
        lines = [
            "방향키 : 이동",
            "ESC : 메뉴 열기 / 닫기",
            "메뉴가 열리면 게임은 일시정지됩니다.",
            "사과를 먹으면 길이가 1칸 늘어납니다.",
        ]
        for i, text in enumerate(lines):
            line = small_font.render(text, True, WHITE)
            surface.blit(line, (CONTENT_RECT.x + 15, CONTENT_RECT.y + 15 + i * 24))

    elif selected_menu == "환경설정":
        label = body_font.render("게임 속도", True, WHITE)
        value = title_font.render(str(speed), True, YELLOW)
        minus_rect, plus_rect = get_setting_rects()

        surface.blit(label, (CONTENT_RECT.x + 15, CONTENT_RECT.y + 16))
        surface.blit(value, value.get_rect(center=(CONTENT_RECT.centerx, CONTENT_RECT.y + 86)))

        draw_button(surface, minus_rect, "-", btn_font, fill=RED)
        draw_button(surface, plus_rect, "+", btn_font, fill=(60, 140, 80))

        guide = small_font.render(f"속도 범위: {SPEED_MIN} ~ {SPEED_MAX}", True, WHITE)
        surface.blit(guide, (CONTENT_RECT.x + 15, CONTENT_RECT.bottom - 30))

    else:
        lines = [
            "원하는 메뉴를 선택하세요.",
            "다시시작 : 게임 다시 시작",
            "랭킹 : 현재 세션 점수 확인",
            "도움말 / 환경설정도 여기서 확인 가능",
        ]
        for i, text in enumerate(lines):
            line = small_font.render(text, True, WHITE)
            surface.blit(line, (CONTENT_RECT.x + 15, CONTENT_RECT.y + 15 + i * 24))


# =========================
# 이미지 로드
# =========================
BACKGROUND_IMG = load_scaled_image(
    ["뱀 게임 맵.png", "배경.png"],
    ABS_BG,
    size=(SCREEN_W, SCREEN_H)
)
APPLE_IMG = load_scaled_image("사과.png", ABS_APPLE, size=(CELL_SIZE, CELL_SIZE))

HEAD_IMG_RAW = load_scaled_image("뱀머리.png", ABS_HEAD, size=(CELL_SIZE, CELL_SIZE))
BODY_STRAIGHT_RAW = load_scaled_image("뱀몸통.png", ABS_BODY, size=(CELL_SIZE, CELL_SIZE))
TAIL_IMG_RAW = load_scaled_image("뱀꼬리.png", ABS_TAIL, size=(CELL_SIZE, CELL_SIZE))

BODY_CORNER_RAW = load_scaled_image(
    ["뱀꼬리꺽인점.png", "뱀몸통_코너.png", "뱀몸통코너.png", "뱀코너.png"],
    ABS_CORNER,
    size=(CELL_SIZE, CELL_SIZE)
)

# 네가 준 코너 이미지 기준이 180도 반대로 들어가 있으므로,
# 로드 직후 한 번 뒤집어서 기준 이미지로 사용
if BODY_CORNER_RAW:
    BODY_CORNER_RAW = pygame.transform.rotate(BODY_CORNER_RAW, 180)

body_color = sample_visible_color(BODY_STRAIGHT_RAW, default=(0, 210, 230))

HEAD_IMG = HEAD_IMG_RAW if HEAD_IMG_RAW else create_default_head_surface()
BODY_STRAIGHT_IMG = BODY_STRAIGHT_RAW if BODY_STRAIGHT_RAW else create_default_straight_body_surface(body_color)
TAIL_IMG = TAIL_IMG_RAW if TAIL_IMG_RAW else create_default_tail_surface(body_color)
BODY_CORNER_IMG = BODY_CORNER_RAW if BODY_CORNER_RAW else create_default_corner_surface(body_color)


# =========================
# 그리기
# =========================
def draw_food(surface, food_pos):
    rect = pos_to_rect(food_pos)
    if APPLE_IMG:
        surface.blit(APPLE_IMG, rect.topleft)
    else:
        pygame.draw.ellipse(surface, (80, 220, 80), rect)


def draw_head(surface, pos, direction):
    rect = pos_to_rect(pos)
    img = rotate_head_tail_for_direction(HEAD_IMG, direction)
    offset = HEAD_DRAW_OFFSET.get(direction, (0, 0))
    blit_image_center(surface, img, rect, offset)


def draw_tail(surface, pos, direction):
    rect = pos_to_rect(pos)
    img = rotate_head_tail_for_direction(TAIL_IMG, direction)
    offset = TAIL_DRAW_OFFSET.get(direction, (0, 0))
    blit_image_center(surface, img, rect, offset)
    
HEAD_DRAW_OFFSET = {
    (1, 0): (0, 0),
    (-1, 0): (0, 0),
    (0, -1): (0, 0),
    (0, 1): (0, 0),
}

TAIL_DRAW_OFFSET = {
    (1, 0): (0, 0),
    (-1, 0): (0, 0),
    (0, -1): (0, 0),
    (0, 1): (0, 0),
}


def draw_body_segment(surface, curr, prev_part, next_part):
    """
    prev_part = 머리 쪽 이웃
    next_part = 꼬리 쪽 이웃
    """
    rect = pos_to_rect(curr)

    # 현재 칸 기준으로 이전/다음 칸 방향
    dir_to_prev = (prev_part[0] - curr[0], prev_part[1] - curr[1])
    dir_to_next = (next_part[0] - curr[0], next_part[1] - curr[1])

    # 직선
    if is_opposite(dir_to_prev, dir_to_next):
        # 가로
        if dir_to_prev[1] == 0:
            img = BODY_STRAIGHT_IMG
        # 세로
        else:
            img = pygame.transform.rotate(BODY_STRAIGHT_IMG, 90)

        surface.blit(img, rect.topleft)
        return

    # 코너
    corner_img = rotate_corner_for_dirs(BODY_CORNER_IMG, dir_to_prev, dir_to_next)
    surface.blit(corner_img, rect.topleft)


def draw_snake(surface, snake):
    length = len(snake)

    if length == 1:
        draw_head(surface, snake[0], (1, 0))
        return

    # 머리 방향: 두 번째 칸에서 머리로 향하는 방향
    head_dir = (snake[0][0] - snake[1][0], snake[0][1] - snake[1][1])
    draw_head(surface, snake[0], head_dir)

    # 몸통
    for i in range(1, length - 1):
        draw_body_segment(surface, snake[i], snake[i - 1], snake[i + 1])

    # 꼬리 방향: 이전 칸에서 꼬리 바깥으로 향하는 방향
    tail_dir = (snake[-1][0] - snake[-2][0], snake[-1][1] - snake[-2][1])
    draw_tail(surface, snake[-1], tail_dir)


def draw_game(surface, snake, foods, game_over, score):
    # 배경
    if BACKGROUND_IMG:
        surface.blit(BACKGROUND_IMG, (0, 0))
    else:
        surface.fill(BLACK)

    # 격자
    for index in range(GRID_W + 1):
        pygame.draw.line(surface, GRAY, (index * CELL_SIZE, 0), (index * CELL_SIZE, SCREEN_H))
    for index in range(GRID_H + 1):
        pygame.draw.line(surface, GRAY, (0, index * CELL_SIZE), (SCREEN_W, index * CELL_SIZE))

    # 먹이
    for food in foods:
        draw_food(surface, food)

    # 뱀
    draw_snake(surface, snake)

    # 상단 UI 바
    pygame.draw.rect(surface, TOP_BAR, (0, 0, SCREEN_W, 58))

    title_font = make_font(22, True)
    info_font = make_font(20)

    draw_button(surface, MENU_BUTTON_RECT, "메뉴", info_font, fill=(50, 80, 140))

    score_surf = title_font.render(f"점수: {score}", True, WHITE)
    surface.blit(score_surf, (SCREEN_W - score_surf.get_width() - 15, 15))

    if game_over:
        msg_font = make_font(42, True)
        sub_font = make_font(20)
        msg = msg_font.render("게임 오버", True, YELLOW)
        sub = sub_font.render("ESC 또는 메뉴 버튼으로 메뉴를 열 수 있습니다.", True, WHITE)
        surface.blit(msg, msg.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 - 20)))
        surface.blit(sub, sub.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 + 25)))


# =========================
# 게임 이동
# =========================
def step_snake(snake, foods, direction):
    new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
    will_eat = new_head in foods

    # 먹이를 안 먹는 경우, 꼬리는 빠질 예정이라 마지막 칸 제외하고 충돌 검사
    body_to_check = snake if will_eat else snake[:-1]

    hit_wall = (
        new_head[0] < 0 or new_head[0] >= GRID_W or
        new_head[1] < 0 or new_head[1] >= GRID_H
    )
    hit_body = new_head in body_to_check

    if hit_wall or hit_body:
        return False  # 죽음

    snake.insert(0, new_head)

    if will_eat:
        move_food(foods, snake, new_head)
    else:
        snake.pop()

    return True


# =========================
# 메인
# =========================
def main():
    snake, foods, direction, pending_direction, game_over, score_saved = reset_game()

    menu_open = False
    selected_menu = "메인"
    rankings = []
    speed = 8

    move_accumulator = 0

    while True:
        dt = CLOCK.tick(RENDER_FPS)

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    menu_open = not menu_open
                    move_accumulator = 0
                    if not menu_open:
                        selected_menu = "메인"

                elif not menu_open and not game_over and event.key in DIRS:
                    next_dir = DIRS[event.key]

                    # 현재 예약된 방향 기준으로 반대 방향 방지
                    base_dir = pending_direction
                    if len(snake) == 1 or next_dir != (-base_dir[0], -base_dir[1]):
                        pending_direction = next_dir

            elif event.type == MOUSEBUTTONDOWN and event.button == 1:
                if MENU_BUTTON_RECT.collidepoint(event.pos):
                    menu_open = not menu_open
                    move_accumulator = 0
                    if not menu_open:
                        selected_menu = "메인"

                elif menu_open:
                    button_rects = get_menu_item_rects()

                    if button_rects["다시시작"].collidepoint(event.pos):
                        # 현재 진행 점수 저장
                        current_score = get_score_from_length(len(snake))
                        if current_score > 0 and not score_saved:
                            save_score(rankings, current_score)

                        snake, foods, direction, pending_direction, game_over, score_saved = reset_game()
                        move_accumulator = 0
                        menu_open = False
                        selected_menu = "메인"

                    elif button_rects["랭킹"].collidepoint(event.pos):
                        selected_menu = "랭킹"

                    elif button_rects["도움말"].collidepoint(event.pos):
                        selected_menu = "도움말"

                    elif button_rects["환경설정"].collidepoint(event.pos):
                        selected_menu = "환경설정"

                    elif button_rects["게임종료"].collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

                    elif selected_menu == "환경설정":
                        minus_rect, plus_rect = get_setting_rects()
                        if minus_rect.collidepoint(event.pos):
                            speed = max(SPEED_MIN, speed - 1)
                            move_accumulator = 0
                        elif plus_rect.collidepoint(event.pos):
                            speed = min(SPEED_MAX, speed + 1)
                            move_accumulator = 0

        # 메뉴 중엔 멈춤
        if not menu_open and not game_over:
            move_accumulator += dt
            move_interval = 1000 / speed  # 칸 이동 주기(ms)

            while move_accumulator >= move_interval:
                move_accumulator -= move_interval
                direction = pending_direction

                alive = step_snake(snake, foods, direction)
                if not alive:
                    game_over = True
                    break
        else:
            move_accumulator = 0

        if game_over and not score_saved:
            save_score(rankings, get_score_from_length(len(snake)))
            score_saved = True

        current_score = get_score_from_length(len(snake))
        draw_game(SURFACE, snake, foods, game_over, current_score)

        if menu_open:
            draw_menu_popup(SURFACE, selected_menu, rankings, speed)

        pygame.display.update()


if __name__ == "__main__":
    main()