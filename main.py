import pygame as pg
import json
import os
import random
from Rock import Rock

SCREEN_W, SCREEN_H = 800, 600
FPS = 60
SAVE_FILE = "save.json"

# Colors
WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0)
GRAY   = (150, 150, 150)
GOLD   = (255, 215, 0)
DARK   = (30,  20,  10)
PURPLE = (80,  60,  120)

GEM_POOL = {
    "Common Gem":    ["Opal", "Quartz", "Jade", "Malachite",
                      "Aquamarine", "Turquoise", "Amber", "Garnet"],
    "Rare Gem":      ["Amethyst", "Diamond", "Emerald", "Topaz", "Ruby"],
    "Very Rare Gem": ["Moonstone", "Sapphire", "Black Opal", "Peacock Topaz"],
    "Legendary Gem": ["Crown Jewel"],
}

MINES = [
    ("Nova Stella",  "resources/green_cave.png"),
    ("Twin Creeks",  "resources/sparkle_cave.gif"),
    ("Ebony Abyss",  "resources/dark_cave.png"),
]

ROCKS_PER_MINE = 12
ROCK_COLS      = 4
ROCK_ROWS      = 3
ROCK_SIZE      = 80
ROCK_PAD       = 24

# Screens
TITLE       = "title"
MINE_SELECT = "mine_select"
MINING      = "mining"
COLLECTION  = "collection"


def load_player():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE) as f:
            return json.load(f)
    return {"gems": []}


def save_player(player):
    with open(SAVE_FILE, "w") as f:
        json.dump(player, f, indent=2)


def pick_gem(rarity):
    pool = GEM_POOL.get(rarity)
    return random.choice(pool) if pool else None


def draw_text(surf, text, size, x, y, color=WHITE, center=True):
    font = pg.font.SysFont(None, size)
    rendered = font.render(text, True, color)
    rect = rendered.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surf.blit(rendered, rect)


def draw_button(surf, rect, label, size=28, bg=GRAY, fg=BLACK):
    pg.draw.rect(surf, bg, rect, border_radius=8)
    draw_text(surf, label, size, rect.centerx, rect.centery, fg)


def main():
    pg.init()
    screen = pg.display.set_mode((SCREEN_W, SCREEN_H))
    pg.display.set_caption("Gem Jam")
    clock = pg.time.Clock()

    # ── Assets ────────────────────────────────────────────────────────────────
    title_bg = pg.transform.scale(
        pg.image.load("resources/sparkle_cave.gif").convert(),
        (SCREEN_W, SCREEN_H)
    )

    mine_bgs = {}
    for name, path in MINES:
        mine_bgs[name] = pg.transform.scale(
            pg.image.load(path).convert(),
            (SCREEN_W, SCREEN_H)
        )

    rock_img_raw = pg.image.load("resources/rock_transparent.png").convert_alpha()
    rock_img = pg.transform.scale(rock_img_raw, (ROCK_SIZE, ROCK_SIZE))

    rock_img_used = rock_img.copy()
    rock_img_used.set_alpha(50)

    logo = pg.transform.scale(
        pg.image.load("resources/logo_gem_1.png").convert_alpha(),
        (200, 200)
    )

    # ── State ─────────────────────────────────────────────────────────────────
    player       = load_player()
    screen_state = TITLE
    current_mine = None
    rocks        = []
    result_msg   = ""
    result_timer = 0     # frames remaining to show result

    # ── Layout constants ──────────────────────────────────────────────────────
    grid_total_w = ROCK_COLS * (ROCK_SIZE + ROCK_PAD) - ROCK_PAD
    grid_x = (SCREEN_W - grid_total_w) // 2
    grid_y = 120

    done_btn       = pg.Rect(SCREEN_W // 2 - 90, SCREEN_H - 60, 180, 42)
    collection_btn = pg.Rect(SCREEN_W - 170, 16, 150, 38)
    back_btn       = pg.Rect(20, SCREEN_H - 58, 110, 40)

    def enter_mine(mine_name):
        nonlocal rocks, current_mine, result_msg, result_timer
        current_mine  = mine_name
        result_msg    = ""
        result_timer  = 0
        rocks = []
        for i in range(ROCKS_PER_MINE):
            r         = Rock(i)
            col       = i % ROCK_COLS
            row       = i // ROCK_COLS
            r.px      = grid_x + col * (ROCK_SIZE + ROCK_PAD)
            r.py      = grid_y + row * (ROCK_SIZE + ROCK_PAD)
            r.rect    = pg.Rect(r.px, r.py, ROCK_SIZE, ROCK_SIZE)
            rocks.append(r)

    # ── Main loop ─────────────────────────────────────────────────────────────
    running = True
    while running:
        clock.tick(FPS)

        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

            elif event.type == pg.KEYDOWN and screen_state == TITLE:
                screen_state = MINE_SELECT

            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                if screen_state == TITLE:
                    screen_state = MINE_SELECT

                elif screen_state == MINE_SELECT:
                    if collection_btn.collidepoint(mx, my):
                        screen_state = COLLECTION
                    for i, (name, _) in enumerate(MINES):
                        btn = pg.Rect(SCREEN_W // 2 - 160, 180 + i * 100, 320, 64)
                        if btn.collidepoint(mx, my):
                            enter_mine(name)
                            screen_state = MINING

                elif screen_state == MINING:
                    if done_btn.collidepoint(mx, my):
                        save_player(player)
                        screen_state = MINE_SELECT
                    for rock in rocks:
                        if not rock.extracted and rock.rect.collidepoint(mx, my):
                            rock.extracted = True
                            if rock.contents == "Slag":
                                result_msg   = "Nothing but slag..."
                                result_timer = 150
                            else:
                                gem = pick_gem(rock.contents)
                                if gem:
                                    player["gems"].append(gem)
                                    result_msg   = f"Found: {gem}  ({rock.contents})"
                                    result_timer = 150

                elif screen_state == COLLECTION:
                    if back_btn.collidepoint(mx, my):
                        screen_state = MINE_SELECT

        # ── Draw ──────────────────────────────────────────────────────────────
        if screen_state == TITLE:
            screen.blit(title_bg, (0, 0))
            # Dim overlay so text is readable
            overlay = pg.Surface((SCREEN_W, SCREEN_H), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            screen.blit(logo, (SCREEN_W // 2 - 100, SCREEN_H // 2 - 160))
            draw_text(screen, "GEM  JAM", 90, SCREEN_W // 2, SCREEN_H // 2 + 60, GOLD)
            draw_text(screen, "Click or press any key to start", 30,
                      SCREEN_W // 2, SCREEN_H // 2 + 120)

        elif screen_state == MINE_SELECT:
            screen.fill(DARK)
            draw_text(screen, "Choose a Mine", 54, SCREEN_W // 2, 90, GOLD)
            for i, (name, _) in enumerate(MINES):
                btn = pg.Rect(SCREEN_W // 2 - 160, 180 + i * 100, 320, 64)
                draw_button(screen, btn, name, size=34)
            draw_button(screen, collection_btn, "Collection", bg=PURPLE, fg=WHITE)

        elif screen_state == MINING:
            screen.blit(mine_bgs[current_mine], (0, 0))
            overlay = pg.Surface((SCREEN_W, SCREEN_H), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 80))
            screen.blit(overlay, (0, 0))

            draw_text(screen, current_mine + " Mine", 44, SCREEN_W // 2, 55, GOLD)

            for rock in rocks:
                img = rock_img_used if rock.extracted else rock_img
                screen.blit(img, (rock.px, rock.py))

            if result_timer > 0:
                color = GOLD if "Found" in result_msg else GRAY
                draw_text(screen, result_msg, 34, SCREEN_W // 2, SCREEN_H - 90, color)
                result_timer -= 1

            draw_button(screen, done_btn, "Leave Mine", fg=BLACK)

        elif screen_state == COLLECTION:
            screen.fill(DARK)
            draw_text(screen, "Your Collection", 54, SCREEN_W // 2, 55, GOLD)

            gem_counts = {}
            for g in player["gems"]:
                gem_counts[g] = gem_counts.get(g, 0) + 1

            items = sorted(gem_counts.items())
            if items:
                col_size = 14
                for idx, (gem, count) in enumerate(items):
                    col = idx // col_size
                    row = idx % col_size
                    x   = 80 + col * 300
                    y   = 100 + row * 30
                    label = f"{gem}  x{count}" if count > 1 else gem
                    draw_text(screen, label, 26, x, y, WHITE, center=False)
            else:
                draw_text(screen, "Nothing yet — go mining!", 36,
                          SCREEN_W // 2, SCREEN_H // 2, GRAY)

            total = len(player["gems"])
            draw_text(screen, f"Total gems found: {total}", 26,
                      SCREEN_W // 2, SCREEN_H - 80, GRAY)
            draw_button(screen, back_btn, "Back", fg=BLACK)

        pg.display.flip()

    save_player(player)
    pg.quit()


if __name__ == "__main__":
    main()
