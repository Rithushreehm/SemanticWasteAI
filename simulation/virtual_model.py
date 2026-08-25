import json
import math
import os
import random
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 1100, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Semantic Waste AI - Autonomous Virtual Robot")
CLOCK = pygame.time.Clock()
FONT = pygame.font.SysFont("arial", 20)
BIG_FONT = pygame.font.SysFont("arial", 28, bold=True)

# Colors
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
GRAY = (130, 130, 130)
DARK_GRAY = (70, 70, 70)
GREEN = (60, 180, 75)
BLUE = (70, 130, 255)
RED = (220, 60, 60)
BROWN = (139, 90, 43)
YELLOW = (245, 210, 80)
ORANGE = (255, 160, 70)
CYAN = (60, 220, 220)
PURPLE = (160, 90, 220)

# Play area / geofence
GEOFENCE = pygame.Rect(40, 40, 760, 620)

# Robot
robot_size = 30
robot = pygame.Rect(90, 90, robot_size, robot_size)
robot_speed = 3

# Pickup distance: stop the base here and let the arm pick
PICKUP_RADIUS = 60

# Safety margins
OBSTACLE_BUFFER = 10
PERSON_BUFFER = 100

# Reactive avoidance memory
avoid_side = 1
avoid_timer = 0
AVOID_DURATION = 35

# Obstacles
obstacles = [
    {"name": "wall", "rect": pygame.Rect(200, 140, 35, 300), "color": GRAY},
    {"name": "bench", "rect": pygame.Rect(330, 110, 180, 40), "color": BROWN},
    {"name": "person", "rect": pygame.Rect(520, 260, 35, 70), "color": RED},
    {"name": "stairs", "rect": pygame.Rect(110, 470, 180, 70), "color": BLACK},
    {"name": "door", "rect": pygame.Rect(610, 520, 120, 25), "color": DARK_GRAY},
]

# Demo waste objects for standalone simulation
wastes = [
    {"name": "banana peel", "type": "WET", "rect": pygame.Rect(120, 200, 18, 18), "color": GREEN, "picked": False},
    {"name": "paper cup", "type": "DRY", "rect": pygame.Rect(260, 560, 18, 18), "color": YELLOW, "picked": False},
    {"name": "plastic bottle", "type": "RECYCLABLE", "rect": pygame.Rect(420, 180, 18, 18), "color": CYAN, "picked": False},
    {"name": "candy wrapper", "type": "DRY", "rect": pygame.Rect(640, 320, 18, 18), "color": ORANGE, "picked": False},
]

# State machine
state = "SEARCHING"
current_target = None
external_target = None
picked_count = 0
last_message = "Autonomous patrol started"
wait_timer = 0
reroute_timer = 0
pick_timer = 0
deliver_timer = 0
arm_extension = 0.0
lid_tilt = 0.0


def draw_text(text, x, y, color=BLACK, font=FONT):
    surface = font.render(text, True, color)
    SCREEN.blit(surface, (x, y))


def robot_center():
    return robot.centerx, robot.centery


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def nearest_waste():
    alive = [w for w in wastes if not w["picked"]]
    if not alive:
        return None
    rc = robot_center()
    return min(alive, key=lambda w: distance(rc, w["rect"].center))


def can_move(rect):
    if not GEOFENCE.contains(rect):
        return False

    for item in obstacles:
        buffer = PERSON_BUFFER if item["name"] == "person" else OBSTACLE_BUFFER
        safe_zone = item["rect"].inflate(buffer * 2, buffer * 2)
        if rect.colliderect(safe_zone):
            return False

    return True


def detect_person_blocking():
    for item in obstacles:
        if item["name"] == "person":
            inflated = robot.inflate(120, 120)
            if inflated.colliderect(item["rect"]):
                return True
    return False


def steer_toward(tx, ty):
    """
    Reactive steering with short avoidance memory.
    No predefined path planning.
    """
    global robot, avoid_side, avoid_timer

    rx, ry = robot_center()
    dx = tx - rx
    dy = ty - ry

    # Close enough for the base
    if abs(dx) <= 8 and abs(dy) <= 8:
        return True

    # Main direction
    if abs(dx) > abs(dy):
        step_x = robot_speed if dx > 0 else -robot_speed
        step_y = 0
    else:
        step_x = 0
        step_y = robot_speed if dy > 0 else -robot_speed

    # Side-step based on memory
    if step_x != 0:
        side_x = 0
        side_y = robot_speed * avoid_side
    else:
        side_x = robot_speed * avoid_side
        side_y = 0

    if avoid_timer > 0:
        avoid_timer -= 1
        candidates = [
            (step_x + side_x, step_y + side_y),
            (side_x, side_y),
            (step_x, step_y),
            (step_x - side_x, step_y - side_y),
        ]
    else:
        candidates = [
            (step_x, step_y),
            (step_x + side_x, step_y + side_y),
            (step_x - side_x, step_y - side_y),
        ]

    for sx, sy in candidates:
        candidate = robot.move(sx, sy)
        if can_move(candidate):
            robot.x, robot.y = candidate.x, candidate.y
            return True

    avoid_side *= -1
    avoid_timer = AVOID_DURATION
    return False


def target_center(target):
    return target["rect"].center


def internal_bin_for_type(waste_type):
    if waste_type == "WET":
        return "WET_BIN"
    if waste_type == "RECYCLABLE":
        return "RECYCLABLE_BIN"
    return "DRY_BIN"


def begin_pick(target):
    global state, last_message, pick_timer, arm_extension, reroute_timer
    state = "PICKING"
    pick_timer = 20
    arm_extension = 0.0
    reroute_timer = 0
    last_message = f"Stopping near {target['name']} for pickup"


def set_external_target(object_name, bin_name):
    """
    Called when output/bridge.json is loaded.
    It creates a visible target in the simulation world.
    """
    global current_target, external_target, state, last_message
    global reroute_timer, pick_timer, deliver_timer, arm_extension, lid_tilt

    candidate_points = [
        (120, 200),
        (250, 170),
        (420, 180),
        (640, 320),
        (180, 560),
        (500, 430),
    ]

    seed_value = sum(ord(c) for c in (object_name + bin_name))
    rng = random.Random(seed_value)
    rng.shuffle(candidate_points)

    spawn_rect = None
    for x, y in candidate_points:
        rect = pygame.Rect(x, y, 18, 18)
        if can_move(rect.inflate(10, 10)):
            spawn_rect = rect
            break

    if spawn_rect is None:
        spawn_rect = pygame.Rect(430, 350, 18, 18)

    waste_type_map = {
        "WET_BIN": "WET",
        "DRY_BIN": "DRY",
        "RECYCLABLE_BIN": "RECYCLABLE",
    }

    waste_type = waste_type_map.get(bin_name, "DRY")

    external_target = {
        "name": object_name,
        "type": waste_type,
        "rect": spawn_rect,
        "color": ORANGE,
        "picked": False,
    }

    current_target = external_target
    state = "APPROACHING"
    last_message = f"Target loaded: {object_name}"
    reroute_timer = 0
    pick_timer = 0
    deliver_timer = 0
    arm_extension = 0.0
    lid_tilt = 0.0


def load_external_target_from_bridge():
    bridge_path = "output/bridge.json"
    if not os.path.exists(bridge_path):
        return

    try:
        with open(bridge_path, "r") as f:
            data = json.load(f)

        object_name = data.get("object_name", "Detected Waste")
        bin_name = data.get("bin_name", "DRY_BIN")

        set_external_target(object_name, bin_name)
        os.remove(bridge_path)

    except Exception as e:
        print("Bridge load error:", e)


def draw_arm_and_lid():
    """
    Simple arm + smart lid visualization.
    """
    rx, ry = robot.centerx, robot.centery

    # Arm only while picking or delivering
    if state in {"PICKING", "DELIVERING"}:
        arm_len = 40 + int(arm_extension * 40)
        end_x = rx + arm_len
        end_y = ry - 10

        pygame.draw.line(SCREEN, BLACK, (rx, ry), (end_x, end_y), 5)
        pygame.draw.circle(SCREEN, BLACK, (end_x, end_y), 6)

        # Gripper
        pygame.draw.line(SCREEN, DARK_GRAY, (end_x, end_y), (end_x + 10, end_y - 6), 3)
        pygame.draw.line(SCREEN, DARK_GRAY, (end_x, end_y), (end_x + 10, end_y + 6), 3)

    # Smart lid on top of robot
    lid_rect = pygame.Rect(robot.x + 2, robot.y - 6, robot.width - 4, 10)

    if state == "DELIVERING" and current_target is not None:
        if current_target["type"] == "WET":
            lid_color = GREEN
        elif current_target["type"] == "RECYCLABLE":
            lid_color = CYAN
        else:
            lid_color = YELLOW
    else:
        lid_color = DARK_GRAY

    pygame.draw.rect(SCREEN, lid_color, lid_rect)
    pygame.draw.rect(SCREEN, BLACK, lid_rect, 1)

    if state in {"PICKING", "DELIVERING"} and current_target is not None:
        label = f"SMART LID -> {internal_bin_for_type(current_target['type'])}"
        draw_text(label, robot.x - 40, robot.y - 26, BLACK)


def draw_environment():
    SCREEN.fill(WHITE)

    draw_text("Semantic Waste AI - Autonomous 2D Virtual Model", 40, 10, PURPLE, BIG_FONT)

    # Geofence / room
    pygame.draw.rect(SCREEN, (230, 230, 230), GEOFENCE)
    pygame.draw.rect(SCREEN, BLACK, GEOFENCE, 2)
    draw_text("GEOFENCE / SAFE AREA", 55, 45, DARK_GRAY)

    # Obstacles
    for item in obstacles:
        pygame.draw.rect(SCREEN, item["color"], item["rect"])
        pygame.draw.rect(SCREEN, BLACK, item["rect"], 2)
        draw_text(item["name"].upper(), item["rect"].x, item["rect"].y - 22, item["color"])

    # Internal bin indicators for display only
    wet_box = pygame.Rect(850, 70, 200, 120)
    dry_box = pygame.Rect(850, 230, 200, 120)
    rec_box = pygame.Rect(850, 390, 200, 120)

    pygame.draw.rect(SCREEN, (190, 255, 190), wet_box)
    pygame.draw.rect(SCREEN, BLACK, wet_box, 2)
    draw_text("WET BIN", 905, 115, BLACK)

    pygame.draw.rect(SCREEN, (255, 245, 180), dry_box)
    pygame.draw.rect(SCREEN, BLACK, dry_box, 2)
    draw_text("DRY BIN", 905, 275, BLACK)

    pygame.draw.rect(SCREEN, (180, 240, 255), rec_box)
    pygame.draw.rect(SCREEN, BLACK, rec_box, 2)
    draw_text("RECYCLABLE BIN", 870, 435, BLACK)

    # Waste
    for w in wastes:
        if not w["picked"]:
            pygame.draw.ellipse(SCREEN, w["color"], w["rect"])
            pygame.draw.ellipse(SCREEN, BLACK, w["rect"], 2)

    # Current target
    if current_target is not None and not current_target.get("picked", False):
        pygame.draw.ellipse(SCREEN, current_target["color"], current_target["rect"])
        pygame.draw.ellipse(SCREEN, BLACK, current_target["rect"], 2)

    # Robot
    pygame.draw.rect(SCREEN, BLUE, robot)
    pygame.draw.rect(SCREEN, BLACK, robot, 2)
    draw_text("ROBOT", robot.x - 2, robot.y - 22, BLUE)

    draw_arm_and_lid()

    # Info panel
    pygame.draw.rect(SCREEN, (235, 235, 235), (840, 550, 230, 110))
    pygame.draw.rect(SCREEN, BLACK, (840, 550, 230, 110), 2)
    draw_text(f"Picked waste: {picked_count}", 850, 565)
    draw_text(f"State: {state}", 850, 592)
    draw_text(last_message, 850, 619)


def set_next_target():
    global current_target, state, last_message

    if external_target is not None and not external_target["picked"]:
        current_target = external_target
        state = "APPROACHING"
        last_message = f"Target acquired: {current_target['name']}"
        return

    current_target = nearest_waste()
    if current_target is None:
        state = "PATROL"
        last_message = "All waste collected."
    else:
        state = "APPROACHING"
        last_message = f"Target acquired: {current_target['name']}"


running = True
set_next_target()

while running:
    CLOCK.tick(60)

    # Load bridge from webcam if available
    load_external_target_from_bridge()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                robot.x, robot.y = 90, 90
                for w in wastes:
                    w["picked"] = False
                picked_count = 0
                state = "SEARCHING"
                current_target = None
                external_target = None
                wait_timer = 0
                reroute_timer = 0
                pick_timer = 0
                deliver_timer = 0
                avoid_timer = 0
                avoid_side = 1
                arm_extension = 0.0
                lid_tilt = 0.0
                last_message = "Reset complete"
                set_next_target()

    if state == "SEARCHING":
        set_next_target()

    elif state == "APPROACHING":
        if current_target is None or current_target["picked"]:
            state = "SEARCHING"
        else:
            tx, ty = target_center(current_target)

            if detect_person_blocking():
                state = "WAITING_FOR_PERSON"
                wait_timer = 180
                last_message = "Excuse me, can you please go aside?"
            else:
                moved = steer_toward(tx, ty)

                if moved:
                    last_message = f"Moving toward {current_target['name']}"
                    reroute_timer = 0
                else:
                    reroute_timer += 1
                    last_message = "Path blocked. Avoiding..."

                # Stop the base when close enough; let the arm do the pickup
                if distance(robot_center(), current_target["rect"].center) <= PICKUP_RADIUS:
                    begin_pick(current_target)

                if reroute_timer > 120:
                    state = "SKIP_TARGET"
                    last_message = "Target unreachable. Skipping."

    elif state == "WAITING_FOR_PERSON":
        wait_timer -= 1
        last_message = "Excuse me, can you please go aside?"
        if wait_timer <= 0:
            if detect_person_blocking():
                wait_timer = 180
            else:
                state = "APPROACHING"
                last_message = "Path clear. Resuming navigation."

    elif state == "PICKING":
        pick_timer -= 1
        arm_extension = min(1.0, arm_extension + 0.05)
        last_message = f"Picking {current_target['name']} with arm..."

        if pick_timer <= 0 and current_target is not None:
            current_target["picked"] = True
            picked_count += 1
            state = "DELIVERING"
            deliver_timer = 30
            lid_tilt = 1.0
            last_message = f"Picked {current_target['name']} and placing on smart lid..."

    elif state == "DELIVERING":
        if current_target is None:
            state = "SEARCHING"
        else:
            deliver_timer -= 1

            if current_target["type"] == "WET":
                last_message = f"Tilt smart lid to WET bin for {current_target['name']}"
            elif current_target["type"] == "RECYCLABLE":
                last_message = f"Tilt smart lid to RECYCLABLE bin for {current_target['name']}"
            else:
                last_message = f"Tilt smart lid to DRY bin for {current_target['name']}"

            if deliver_timer <= 0:
                last_message = f"Dropped waste into {internal_bin_for_type(current_target['type'])}"
                state = "SEARCHING"
                current_target = None
                external_target = None
                arm_extension = 0.0
                lid_tilt = 0.0
                set_next_target()

    elif state == "SKIP_TARGET":
        current_target = None
        state = "SEARCHING"
        last_message = "Skipping unsafe target"
        set_next_target()

    draw_environment()

    if current_target is not None:
        draw_text(f"Suggested direction: toward {current_target['name']}", 40, 665, RED)
    else:
        draw_text("No active target", 40, 665, RED)

    pygame.display.flip()

pygame.quit()
sys.exit()