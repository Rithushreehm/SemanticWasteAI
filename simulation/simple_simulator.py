import json
import math
import os
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 1280, 760
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Semantic Waste AI - Simple Transparent Bin Simulator")
CLOCK = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 18)
BIG_FONT = pygame.font.SysFont("arial", 28, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 15)

WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
GRAY = (175, 175, 175)
LIGHT_GRAY = (230, 230, 230)
DARK_GRAY = (85, 85, 85)
BLUE = (70, 130, 255)
GREEN = (60, 180, 75)
YELLOW = (245, 210, 80)
CYAN = (60, 220, 220)
ORANGE = (255, 160, 70)
PURPLE = (160, 90, 220)

PLAY_AREA = pygame.Rect(30, 40, 840, 670)
INFO_PANEL = pygame.Rect(900, 40, 350, 670)

QUEUE_PATH = "output/bridge_queue.json"

robot = pygame.Rect(120, 330, 270, 250)

state = "IDLE"
current_target = None
last_message = "Waiting for webcam decision..."
picked_count = 0
arm_timer = 0
deliver_timer = 0
fall_progress = 0.0
spawn_index = 0
current_bin_name = "DRY_BIN"
deposited_items = []

spawn_points = [
    (160, 180),
    (320, 150),
    (500, 220),
    (700, 160),
    (240, 520),
    (620, 430),
    (760, 300),
]


def draw_text(text, x, y, color=BLACK, font=FONT):
    surf = font.render(text, True, color)
    SCREEN.blit(surf, (x, y))


def robot_center():
    return robot.centerx, robot.centery


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def compartment_index(bin_name):
    if bin_name == "WET_BIN":
        return 0
    if bin_name == "DRY_BIN":
        return 1
    return 2


def waste_color(bin_name):
    if bin_name == "WET_BIN":
        return GREEN
    if bin_name == "DRY_BIN":
        return YELLOW
    if bin_name == "RECYCLABLE_BIN":
        return BLUE
    return ORANGE


def load_queue():
    if not os.path.exists(QUEUE_PATH):
        return []
    try:
        with open(QUEUE_PATH, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    except Exception:
        return []
    return []


def save_queue(queue):
    os.makedirs("output", exist_ok=True)
    with open(QUEUE_PATH, "w") as f:
        json.dump(queue, f)


def load_next_job():
    global current_target, state, last_message, spawn_index, current_bin_name

    if current_target is not None:
        return

    queue = load_queue()
    if not queue:
        return

    job = queue.pop(0)
    save_queue(queue)

    spawn = spawn_points[spawn_index % len(spawn_points)]
    spawn_index += 1

    current_bin_name = job.get("bin_name", "DRY_BIN")

    current_target = {
        "name": job.get("object_name", "Detected Waste"),
        "bin_name": current_bin_name,
        "color": waste_color(current_bin_name),
        "rect": pygame.Rect(spawn[0], spawn[1], 22, 22),
        "picked": False,
    }

    state = "APPROACHING"
    last_message = f"Loaded target: {current_target['name']}"


def move_toward(tx, ty):
    global robot

    rx, ry = robot_center()
    dx = tx - rx
    dy = ty - ry

    if abs(dx) <= 8 and abs(dy) <= 8:
        return True

    step_x = 0
    step_y = 0

    if abs(dx) > abs(dy):
        step_x = 3 if dx > 0 else -3
    else:
        step_y = 3 if dy > 0 else -3

    robot.x += step_x
    robot.y += step_y
    return False


def reset_sim():
    global robot, state, current_target, picked_count, last_message
    global arm_timer, deliver_timer, fall_progress, current_bin_name, deposited_items

    robot.x, robot.y = 120, 330
    state = "IDLE"
    current_target = None
    picked_count = 0
    arm_timer = 0
    deliver_timer = 0
    fall_progress = 0.0
    current_bin_name = "DRY_BIN"
    deposited_items = []
    last_message = "Waiting for webcam decision..."


def draw_two_wheels():
    wheel_left = (robot.x + 55, robot.bottom - 8)
    wheel_right = (robot.right - 55, robot.bottom - 8)

    for pos in [wheel_left, wheel_right]:
        pygame.draw.circle(SCREEN, BLACK, pos, 34)
        pygame.draw.circle(SCREEN, DARK_GRAY, pos, 24)
        pygame.draw.circle(SCREEN, LIGHT_GRAY, pos, 10)


def draw_front_cameras():
    cam1 = pygame.Rect(robot.x + 24, robot.y + 208, 46, 30)
    cam2 = pygame.Rect(robot.x + 92, robot.y + 208, 46, 30)

    pygame.draw.rect(SCREEN, BLACK, cam1, border_radius=4)
    pygame.draw.rect(SCREEN, BLACK, cam2, border_radius=4)

    pygame.draw.circle(SCREEN, DARK_GRAY, cam1.center, 10)
    pygame.draw.circle(SCREEN, DARK_GRAY, cam2.center, 10)
    pygame.draw.circle(SCREEN, WHITE, cam1.center, 4)
    pygame.draw.circle(SCREEN, WHITE, cam2.center, 4)


def draw_transparent_bin():
    window_x = robot.x + 45
    window_y = robot.y + 82
    window_w = robot.w - 90
    window_h = 112

    bin_surface = pygame.Surface((window_w, window_h), pygame.SRCALPHA)

    pygame.draw.rect(
        bin_surface,
        (180, 180, 180, 85),
        (0, 0, window_w, window_h),
        border_radius=14
    )
    pygame.draw.rect(
        bin_surface,
        (255, 255, 255, 160),
        (4, 4, window_w - 8, window_h - 8),
        2,
        border_radius=12
    )

    x1 = window_w // 3
    x2 = (2 * window_w) // 3
    pygame.draw.line(bin_surface, (255, 255, 255, 180), (x1, 10), (x1, window_h - 10), 3)
    pygame.draw.line(bin_surface, (255, 255, 255, 180), (x2, 10), (x2, window_h - 10), 3)

    label_font = pygame.font.SysFont("arial", 16, bold=True)
    wet = label_font.render("WET", True, (30, 30, 30))
    dry = label_font.render("DRY", True, (30, 30, 30))
    rec = label_font.render("RECYCLABLE", True, (30, 30, 30))

    bin_surface.blit(wet, (window_w // 6 - wet.get_width() // 2, window_h // 2 - wet.get_height() // 2))
    bin_surface.blit(dry, (window_w // 2 - dry.get_width() // 2, window_h // 2 - dry.get_height() // 2))
    bin_surface.blit(rec, (5 * window_w // 6 - rec.get_width() // 2, window_h // 2 - rec.get_height() // 2))

    SCREEN.blit(bin_surface, (window_x, window_y))
    return pygame.Rect(window_x, window_y, window_w, window_h)


def draw_deposited_items():
    if not deposited_items:
        return

    window = pygame.Rect(robot.x + 45, robot.y + 82, robot.w - 90, 112)
    comp_w = window.w // 3

    counts = {"WET_BIN": 0, "DRY_BIN": 0, "RECYCLABLE_BIN": 0}

    for item in deposited_items:
        idx = compartment_index(item["bin_name"])
        counts[item["bin_name"]] += 1

        offset_x = (counts[item["bin_name"]] % 3) * 8 - 8
        offset_y = ((counts[item["bin_name"]] - 1) // 3) * 10

        x = window.x + comp_w * idx + comp_w // 2 + offset_x
        y = window.y + window.h // 2 + 18 + offset_y

        pygame.draw.circle(SCREEN, item["color"], (x, y), 8)
        pygame.draw.circle(SCREEN, BLACK, (x, y), 2)


def draw_lid(active=False):
    lid_w, lid_h = 168, 44
    lid_surface = pygame.Surface((lid_w, lid_h), pygame.SRCALPHA)

    if active:
        base_alpha = 115
        inner_alpha = 190
        angle = -55
    else:
        base_alpha = 95
        inner_alpha = 150
        angle = 0

    pygame.draw.rect(
        lid_surface,
        (70, 70, 70, base_alpha),
        (0, 0, lid_w, lid_h),
        border_radius=10
    )
    pygame.draw.rect(
        lid_surface,
        (255, 255, 255, inner_alpha),
        (4, 4, lid_w - 8, lid_h - 8),
        2,
        border_radius=8
    )

    rotated = pygame.transform.rotate(lid_surface, angle)
    rect = rotated.get_rect(center=(robot.centerx + 20, robot.y + 76))
    SCREEN.blit(rotated, rect)


def draw_arm():
    if state not in {"PICKING", "DELIVERING"}:
        base_x = robot.right - 8
        base_y = robot.y + 88
        elbow_x = base_x + 22
        elbow_y = base_y + 8
        hand_x = elbow_x + 16
        hand_y = elbow_y + 10

        pygame.draw.line(SCREEN, BLACK, (base_x, base_y), (elbow_x, elbow_y), 5)
        pygame.draw.line(SCREEN, BLACK, (elbow_x, elbow_y), (hand_x, hand_y), 5)
        pygame.draw.circle(SCREEN, BLACK, (hand_x, hand_y), 6)
        return

    base_x = robot.right - 8
    base_y = robot.y + 88

    if current_target is not None:
        tx, ty = current_target["rect"].center
    else:
        tx, ty = robot.right + 40, robot.y + 40

    hand_x = int((base_x + tx) / 2 + 18)
    hand_y = int((base_y + ty) / 2 - 8)

    elbow_x = int((base_x + hand_x) / 2)
    elbow_y = int((base_y + hand_y) / 2)

    pygame.draw.line(SCREEN, BLACK, (base_x, base_y), (elbow_x, elbow_y), 6)
    pygame.draw.line(SCREEN, DARK_GRAY, (elbow_x, elbow_y), (hand_x, hand_y), 5)
    pygame.draw.circle(SCREEN, BLACK, (hand_x, hand_y), 7)

    pygame.draw.line(SCREEN, DARK_GRAY, (hand_x, hand_y), (hand_x + 10, hand_y - 6), 3)
    pygame.draw.line(SCREEN, DARK_GRAY, (hand_x, hand_y), (hand_x + 10, hand_y + 6), 3)


def draw_robot():
    shadow = pygame.Rect(robot.x + 8, robot.y + 12, robot.w - 16, robot.h - 4)
    pygame.draw.rect(SCREEN, (200, 200, 200), shadow, border_radius=22)

    pygame.draw.rect(SCREEN, (230, 230, 235), robot, border_radius=18)
    pygame.draw.rect(SCREEN, BLACK, robot, 2, border_radius=18)

    draw_transparent_bin()
    draw_deposited_items()
    draw_front_cameras()
    draw_two_wheels()
    draw_arm()
    draw_lid(active=(state in {"PICKING", "DELIVERING"}))

    lamp_color = GREEN if state in {"IDLE", "APPROACHING"} else YELLOW if state == "PICKING" else CYAN
    pygame.draw.circle(SCREEN, lamp_color, (robot.centerx, robot.y + 238), 8)


def draw_target():
    if current_target is None or current_target.get("picked", False):
        return
    pygame.draw.ellipse(SCREEN, current_target["color"], current_target["rect"])
    pygame.draw.ellipse(SCREEN, BLACK, current_target["rect"], 2)


def drop_point_for_bin(bin_name):
    window = pygame.Rect(robot.x + 45, robot.y + 82, robot.w - 90, 112)
    idx = compartment_index(bin_name)
    comp_w = window.w // 3
    x = window.x + comp_w * idx + comp_w // 2
    y = window.y + window.h // 2 + 18
    return x, y


def draw_falling_waste():
    if state != "DELIVERING" or current_target is None:
        return

    start_x = robot.right + 6
    start_y = robot.y + 92

    target_x, target_y = drop_point_for_bin(current_target["bin_name"])

    p = min(1.0, max(0.0, fall_progress))
    fx = int(start_x + (target_x - start_x) * p)
    fy = int(start_y + (target_y - start_y) * p)

    pygame.draw.circle(SCREEN, current_target["color"], (fx, fy), 9)
    pygame.draw.circle(SCREEN, BLACK, (fx, fy), 2)


def draw_scene():
    SCREEN.fill(WHITE)

    draw_text("Semantic Waste AI - Clean Robot Simulator", 40, 10, PURPLE, BIG_FONT)
    pygame.draw.rect(SCREEN, GRAY, PLAY_AREA, 2)
    draw_text("SAFE AREA", 55, 45, DARK_GRAY)

    draw_target()
    draw_robot()
    draw_falling_waste()

    wet_box = pygame.Rect(920, 110, 250, 110)
    dry_box = pygame.Rect(920, 250, 250, 110)
    rec_box = pygame.Rect(920, 390, 250, 110)

    pygame.draw.rect(SCREEN, GREEN, wet_box)
    pygame.draw.rect(SCREEN, BLACK, wet_box, 2)
    draw_text("WET BIN", wet_box.x + 88, wet_box.y + 42, BLACK)

    pygame.draw.rect(SCREEN, YELLOW, dry_box)
    pygame.draw.rect(SCREEN, BLACK, dry_box, 2)
    draw_text("DRY BIN", dry_box.x + 90, dry_box.y + 42, BLACK)

    pygame.draw.rect(SCREEN, BLUE, rec_box)
    pygame.draw.rect(SCREEN, BLACK, rec_box, 2)
    draw_text("RECYCLABLE BIN", rec_box.x + 46, rec_box.y + 42, BLACK)

    info = pygame.Rect(920, 545, 250, 135)
    pygame.draw.rect(SCREEN, (235, 235, 235), info)
    pygame.draw.rect(SCREEN, BLACK, info, 2)
    draw_text(f"Picked: {picked_count}", 935, 560)
    draw_text(f"State: {state}", 935, 586)
    draw_text(f"Bin: {current_bin_name}", 935, 612)
    draw_text(last_message, 935, 638, DARK_GRAY, SMALL_FONT)

    draw_text("SPACE = demo target", 40, 690, DARK_GRAY)
    draw_text("R = reset", 250, 690, DARK_GRAY)
    draw_text("Q / ESC = quit", 350, 690, DARK_GRAY)


def create_demo_target():
    global current_target, state, last_message, current_bin_name

    current_bin_name = "DRY_BIN"
    current_target = {
        "name": "demo waste",
        "bin_name": current_bin_name,
        "color": waste_color(current_bin_name),
        "rect": pygame.Rect(520, 210, 22, 22),
        "picked": False,
    }
    state = "APPROACHING"
    last_message = "Demo target created"


running = True
while running:
    CLOCK.tick(60)

    if current_target is None:
        queue = load_queue()
        if queue:
            job = queue.pop(0)
            save_queue(queue)

            spawn = spawn_points[spawn_index % len(spawn_points)]
            spawn_index += 1

            current_bin_name = job.get("bin_name", "DRY_BIN")
            current_target = {
                "name": job.get("object_name", "Detected Waste"),
                "bin_name": current_bin_name,
                "color": waste_color(current_bin_name),
                "rect": pygame.Rect(spawn[0], spawn[1], 22, 22),
                "picked": False,
            }
            state = "APPROACHING"
            last_message = f"Loaded target: {current_target['name']}"

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_r:
                reset_sim()

            if event.key == pygame.K_SPACE and state == "IDLE" and current_target is None:
                create_demo_target()

    if state == "IDLE":
        if current_target is None:
            last_message = "Waiting for webcam decision..."

    elif state == "APPROACHING":
        if current_target is None:
            state = "IDLE"
        else:
            reached = move_toward(current_target["rect"].centerx, current_target["rect"].centery)
            if reached:
                state = "PICKING"
                arm_timer = 28
                last_message = f"Arm picking {current_target['name']}"

    elif state == "PICKING":
        arm_timer -= 1
        last_message = f"Picking {current_target['name']} with arm..."
        if arm_timer <= 0 and current_target is not None:
            current_target["picked"] = True
            picked_count += 1
            state = "DELIVERING"
            deliver_timer = 40
            fall_progress = 0.0
            last_message = f"Placed {current_target['name']} on smart lid"

    elif state == "DELIVERING":
        if current_target is not None:
            deliver_timer -= 1
            fall_progress = 1.0 - max(0, deliver_timer) / 40.0
            last_message = f"Tilt lid to {current_target['bin_name']}"

            if deliver_timer <= 0:
                deposited_items.append({
                    "bin_name": current_target["bin_name"],
                    "color": current_target["color"]
                })
                last_message = f"Dropped waste into {current_target['bin_name']}"
                current_target = None
                state = "IDLE"
                fall_progress = 0.0

    draw_scene()
    pygame.display.flip()

pygame.quit()
sys.exit()