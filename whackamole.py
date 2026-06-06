import pygame, sys, random, math

pygame.init()
W, H = 680, 480
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Whack-a-Mole")
clock = pygame.time.Clock()
font = pygame.font.SysFont("monospace", 18)
big_font = pygame.font.SysFont("monospace", 32)

HOLES = [
    (100,130),(340,130),(580,130),
    (100,260),(340,260),(580,260),
    (100,390),(340,390),(580,390),
]
HR = 52
GAME_TIME = 30

def make_mole(i):
    return {"hole":i,"state":"hidden","rise":0,"show":0,"show_max":80,"sink":0,"hit":False,"angry":False}

def reset():
    return ([make_mole(i) for i in range(9)],
            0, 3, 1, 0, 0, 0, GAME_TIME, "playing", [], 0, 60)

moles, score, lives, level, hits, misses, combo, time_left, state, particles, spawn_timer, spawn_interval = reset()

def spawn_particles(x, y, color, text):
    for _ in range(8):
        a = random.uniform(0, math.pi*2)
        s = random.uniform(2, 5)
        particles.append({"x":x,"y":y,"vx":math.cos(a)*s,"vy":math.sin(a)*s-3,
                          "life":1.0,"color":color,"size":random.randint(2,4),"text":None})
    particles.append({"x":x,"y":y-10,"vx":0,"vy":-2,"life":60,"color":(255,255,255),
                      "size":18,"text":text})

def get_mole_y(m):
    hx, hy = HOLES[m["hole"]]
    base = hy + HR
    top = hy + HR - int(HR * 0.85)
    if m["state"] == "hidden": return base
    if m["state"] == "rising":
        t = m["rise"] / 18
        ease = 1 - (1-t)**3
        return base - int(HR * 0.85 * ease)
    if m["state"] == "visible": return top
    if m["state"] == "sinking":
        t = m["sink"] / 14
        return base - int(HR * 0.85 * (1-t))
    return base

def draw_mole(m):
    if m["state"] == "hidden": return
    hx, hy = HOLES[m["hole"]]
    my = get_mole_y(m)
    color = (251,191,36) if m["hit"] else (248,113,113) if m["angry"] else (146,64,14)
    face = (253,230,138) if m["angry"] else (217,119,6)
    pygame.draw.ellipse(screen, color, (hx-int(HR*0.72), my-HR//2, int(HR*1.44), int(HR*1.1)))
    pygame.draw.ellipse(screen, face, (hx-int(HR*0.55), my-HR//2-6, int(HR*1.1), int(HR)))
    pygame.draw.circle(screen, (255,255,255), (hx-12, my-14), 8)
    pygame.draw.circle(screen, (255,255,255), (hx+12, my-14), 8)
    ec = (220,38,38) if m["angry"] else (28,25,23)
    pygame.draw.circle(screen, ec, (hx-12, my-14), 4)
    pygame.draw.circle(screen, ec, (hx+12, my-14), 4)
    pygame.draw.ellipse(screen, (154,52,18), (hx-8, my-7, 16, 10))

running = True
sec_timer = 0
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if state in ("dead","end"):
                moles,score,lives,level,hits,misses,combo,time_left,state,particles,spawn_timer,spawn_interval = reset()
            elif state == "playing":
                hit_any = False
                for m in moles:
                    if m["state"] != "visible" or m["hit"]: continue
                    hx, hy = HOLES[m["hole"]]
                    moly = get_mole_y(m)
                    if math.sqrt((mx-hx)**2+(my-(moly-10))**2) < HR*0.8:
                        m["hit"] = True; m["state"] = "sinking"; m["sink"] = 0
                        combo += 1
                        pts = 10 * min(combo,5) * (2 if m["angry"] else 1)
                        score += pts; hits += 1
                        spawn_particles(hx, moly-20, (74,222,128), f"+{pts}")
                        hit_any = True; break

    if state == "playing":
        sec_timer += 1
        if sec_timer >= 60:
            sec_timer = 0; time_left -= 1
            if time_left <= 0:
                state = "end"

        level = 1 + score // 100
        spawn_interval = max(30, 60 - (level-1)*5)
        spawn_timer += 1
        if spawn_timer >= spawn_interval:
            spawn_timer = 0
            hidden = [m for m in moles if m["state"]=="hidden"]
            if hidden:
                m = random.choice(hidden)
                m["state"] = "rising"; m["rise"] = 0
                m["show_max"] = max(40, 90-(level-1)*8)
                m["angry"] = random.random() < 0.2

        for m in moles:
            if m["state"] == "rising":
                m["rise"] += 1
                if m["rise"] >= 18: m["state"] = "visible"
            elif m["state"] == "visible":
                m["show"] += 1
                if m["show"] >= m["show_max"]:
                    if not m["hit"]:
                        misses += 1; combo = 0; lives -= 1
                        if lives <= 0: state = "dead"
                    m["state"] = "sinking"; m["sink"] = 0
            elif m["state"] == "sinking":
                m["sink"] += 1
                if m["sink"] >= 14:
                    m["state"] = "hidden"; m["hit"] = False; m["show"] = 0

        for p in particles:
            p["x"] += p["vx"]; p["y"] += p["vy"]
            if p["text"]: p["life"] -= 1
            else: p["vy"] += 0.15; p["life"] -= 0.04
        particles = [p for p in particles if p["life"] > 0]

    screen.fill((26,58,26))
    for i in range(9):
        hx, hy = HOLES[i]
        pygame.draw.ellipse(screen, (10,32,10), (hx-HR, hy+int(HR*0.3)-int(HR*0.35), HR*2, int(HR*0.7)))

    for m in moles:
        draw_mole(m)

    for p in particles:
        if p["text"]:
            alpha = min(255, int(p["life"]*4))
            s = font.render(p["text"], True, p["color"])
            screen.blit(s, (int(p["x"]), int(p["y"])))
        else:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), p["size"])

    pygame.draw.rect(screen, (0,0,0,150), (0,0,W,36))
    screen.blit(font.render(f"Score:{score}  Combo:x{max(1,combo)}  Lives:{'❤'*lives}  Time:{time_left}s", True,(255,255,255)),(10,10))
    bar_w = int((time_left/GAME_TIME)*(W-20))
    pygame.draw.rect(screen,(55,65,81),(10,32,W-20,5))
    pygame.draw.rect(screen,(74,222,128) if time_left>10 else (239,68,68),(10,32,bar_w,5))

    if state in ("dead","end"):
        acc = round(hits/(hits+misses)*100) if hits+misses>0 else 0
        label = "Game Over" if state == "dead" else "Time's Up"
        msg = big_font.render(f"{label}!  Score:{score}", True,(248,113,113))
        sub = font.render(f"Accuracy: {acc}%  |  Click to restart", True,(180,180,180))
        screen.blit(msg,(W//2-msg.get_width()//2, H//2-20))
        screen.blit(sub,(W//2-sub.get_width()//2, H//2+20))

    pygame.display.flip()

pygame.quit()
sys.exit()