import math
import random
from collections import deque

import pygame

# -------------------- 설정 --------------------
WIDTH, HEIGHT = 1000, 700
FPS = 60

MOVE_SPEED = 300          # 뱀 머리 이동 속도 (픽셀/초)
HEAD_RADIUS = 14
BODY_RADIUS = 12
SEGMENT_SPACING = 18      # 몸통 간격
START_LENGTH = 10

FOOD_RADIUS = 9
PATH_RESOLUTION = 4       # 경로 기록 해상도(작을수록 부드러움)

BG_COLOR = (20, 24, 30)
GRID_COLOR = (30, 35, 42)
HEAD_COLOR = (80, 220, 120)
BODY_COLOR = (50, 180, 90)
FOOD_COLOR = (255, 110, 120)
TEXT_COLOR = (240, 240, 240)


def draw_text(surface, text, size, x, y, color=TEXT_COLOR, center=False):
    font = pygame.font.SysFont("malgungothic", size)
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(img, rect)


def reset_game():
    head = pygame.Vector2(WIDTH * 0.35, HEIGHT * 0.5)
    path_points = deque(maxlen=12000)

    # 시작 시 몸통이 자연스럽게 보이도록 초기 경로를 채워 둔다.
    for i in range(500):
        path_points.appendleft(head - pygame.Vector2(i * 2, 0))

    snake_length = START_LENGTH
    score = 0
    game_over = False

    snake_positions = sample_snake_positions(head, path_points, snake_length)
    food = spawn_food(snake_positions)
    return head, path_points, snake_length, snake_positions, food, score, game_over


def spawn_food(snake_positions):
    while True:
        pos = pygame.Vector2(
            random.randint(40, WIDTH - 40),
            random.randint(40, HEIGHT - 40)
        )
        ok = True
        for seg in snake_positions:
            if pos.distance_to(seg) < 50:
                ok = False
                break
        if ok:
            return pos


def extend_path(path_points, old_head, new_head):
    distance = old_head.distance_to(new_head)
    steps = max(1, int(distance / PATH_RESOLUTION))

    for i in range(1, steps + 1):
        p = old_head.lerp(new_head, i / steps)
        path_points.appendleft(p)


def get_point_along_path(path_points, distance_needed):
    walked = 0.0
    pts = list(path_points)

    if not pts:
        return pygame.Vector2(0, 0)
    if len(pts) == 1:
        return pygame.Vector2(pts[0])

    for i in range(len(pts) - 1):
        a = pygame.Vector2(pts[i])
        b = pygame.Vector2(pts[i + 1])
        seg_len = a.distance_to(b)

        if seg_len <= 1e-8:
            continue

        if walked + seg_len >= distance_needed:
            t = (distance_needed - walked) / seg_len

            # 부동소수점 오차 방지
            t = max(0.0, min(1.0, t))

            return a.lerp(b, t)

        walked += seg_len

    return pygame.Vector2(pts[-1])


def sample_snake_positions(head, path_points, snake_length):
    positions = [pygame.Vector2(head)]
    for i in range(1, snake_length):
        pos = get_point_along_path(path_points, i * SEGMENT_SPACING)
        positions.append(pos)
    return positions


def check_self_collision(head, snake_positions):
    # 머리 바로 뒤 몇 칸은 제외해야 자기 몸과 겹친 것으로 오인하지 않는다.
    for seg in snake_positions[5:]:
        if head.distance_to(seg) < HEAD_RADIUS + BODY_RADIUS - 4:
            return True
    return False


def draw_background(screen):
    screen.fill(BG_COLOR)
    gap = 40
    for x in range(0, WIDTH, gap):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, gap):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WIDTH, y), 1)


def draw_food(screen, food_pos):
    pygame.draw.circle(screen, (255, 180, 190), (int(food_pos.x), int(food_pos.y)), FOOD_RADIUS + 5, 2)
    pygame.draw.circle(screen, FOOD_COLOR, (int(food_pos.x), int(food_pos.y)), FOOD_RADIUS)


def draw_snake(screen, snake_positions, mouse_pos):
    # 꼬리부터 그리기
    total = len(snake_positions)
    for i in range(total - 1, 0, -1):
        seg = snake_positions[i]
        t = i / max(1, total - 1)
        radius = max(6, int(BODY_RADIUS - t * 3))
        pygame.draw.circle(screen, BODY_COLOR, (int(seg.x), int(seg.y)), radius)

    head = snake_positions[0]
    pygame.draw.circle(screen, HEAD_COLOR, (int(head.x), int(head.y)), HEAD_RADIUS)

    # 눈 방향은 마우스 방향
    direction = pygame.Vector2(mouse_pos) - head
    if direction.length_squared() > 0:
        direction = direction.normalize()
    else:
        direction = pygame.Vector2(1, 0)

    eye_offset = direction * 6
    side = pygame.Vector2(-direction.y, direction.x) * 4

    eye1 = head + eye_offset + side
    eye2 = head + eye_offset - side

    pygame.draw.circle(screen, (10, 10, 10), (int(eye1.x), int(eye1.y)), 2)
    pygame.draw.circle(screen, (10, 10, 10), (int(eye2.x), int(eye2.y)), 2)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("마우스 뱀 게임")
    clock = pygame.time.Clock()

    head, path_points, snake_length, snake_positions, food, score, game_over = reset_game()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 0.03)  # 순간 프레임 드랍 시 튀는 현상 완화

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and game_over:
                    head, path_points, snake_length, snake_positions, food, score, game_over = reset_game()

        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())

        if not game_over:
            to_mouse = mouse_pos - head
            if to_mouse.length() > 3:
                direction = to_mouse.normalize()
                new_head = head + direction * MOVE_SPEED * dt

                # 화면 밖으로 나가면 게임오버
                if not (HEAD_RADIUS <= new_head.x <= WIDTH - HEAD_RADIUS and
                        HEAD_RADIUS <= new_head.y <= HEIGHT - HEAD_RADIUS):
                    game_over = True
                else:
                    old_head = head.copy()
                    head = new_head
                    extend_path(path_points, old_head, head)

                    snake_positions = sample_snake_positions(head, path_points, snake_length)

                    # 먹이 먹기
                    if head.distance_to(food) < HEAD_RADIUS + FOOD_RADIUS:
                        snake_length += 1
                        score += 1
                        snake_positions = sample_snake_positions(head, path_points, snake_length)
                        food = spawn_food(snake_positions)

                    # 자기 몸 충돌
                    if check_self_collision(head, snake_positions):
                        game_over = True

        draw_background(screen)
        draw_food(screen, food)
        draw_snake(screen, snake_positions, mouse_pos)

        draw_text(screen, f"Score : {score}", 28, 20, 15)
        draw_text(screen, "마우스로 이동 / R = 다시 시작 / ESC = 종료", 24, 20, 50)

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 130))
            screen.blit(overlay, (0, 0))

            draw_text(screen, "GAME OVER", 52, WIDTH // 2, HEIGHT // 2 - 40, center=True)
            draw_text(screen, f"최종 점수 : {score}", 32, WIDTH // 2, HEIGHT // 2 + 10, center=True)
            draw_text(screen, "R 키를 누르면 다시 시작합니다", 26, WIDTH // 2, HEIGHT // 2 + 55, center=True)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()