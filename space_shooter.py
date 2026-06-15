import pygame
import random
import math
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 700
FPS = 60

# ── Colours ──────────────────────────────────────────────────────────────────
BLACK     = (0,   0,   0)
WHITE     = (255, 255, 255)
YELLOW    = (255, 220,  50)
ORANGE    = (255, 140,   0)
RED       = (220,  40,  40)
GREEN     = (60,  200,  80)
CYAN      = (0,   220, 220)
BLUE      = (50,  100, 220)
DARK_BLUE = (8,   12,  35)
GREY      = (100, 100, 120)
LGREY     = (190, 190, 200)
GOLD      = (255, 195,   0)
PURPLE    = (160,  60, 220)
PINK      = (255, 100, 180)
TEAL      = (0,   180, 160)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SPACE SHOOTER")
clock  = pygame.time.Clock()

font_huge  = pygame.font.SysFont("consolas", 64, bold=True)
font_big   = pygame.font.SysFont("consolas", 44, bold=True)
font_mid   = pygame.font.SysFont("consolas", 28, bold=True)
font_small = pygame.font.SysFont("consolas", 19)
font_tiny  = pygame.font.SysFont("consolas", 14)

# ── Stars ────────────────────────────────────────────────────────────────────
NUM_STARS = 220
stars = [{"x": random.randint(0,WIDTH), "y": random.randint(0,HEIGHT),
           "speed": random.uniform(0.4,2.2), "size": random.randint(1,3),
           "b": random.randint(100,255)} for _ in range(NUM_STARS)]

def update_stars(speed_mult=1.0):
    for s in stars:
        s["y"] += s["speed"] * speed_mult
        if s["y"] > HEIGHT:
            s["y"] = 0; s["x"] = random.randint(0,WIDTH)

def draw_stars(surf):
    for s in stars:
        c = s["b"]
        pygame.draw.circle(surf,(c,c,c),(int(s["x"]),int(s["y"])),s["size"])

# ── Helpers ───────────────────────────────────────────────────────────────────
def pulse(base, amp, spd, t):
    return max(0, min(255, int(base + amp * math.sin(spd * t))))

def txt_c(surf, text, font, col, cx, cy, shad=True):
    if shad:
        s = font.render(text,True,BLACK); surf.blit(s,s.get_rect(center=(cx+2,cy+2)))
    r = font.render(text,True,col); surf.blit(r,r.get_rect(center=(cx,cy)))

def txt(surf, text, font, col, x, y, shad=True):
    if shad:
        s = font.render(text,True,BLACK); surf.blit(s,(x+2,y+2))
    r = font.render(text,True,col); surf.blit(r,(x,y))

def lerp_col(c1,c2,t):
    return tuple(max(0, min(255, int(c1[i]+(c2[i]-c1[i])*t))) for i in range(3))

# ── Draw routines ─────────────────────────────────────────────────────────────
def draw_player(surf, x, y, ticks, invincible=0, level=1):
    if invincible > 0 and (invincible//5)%2: return
    cx,cy = int(x),int(y)

    # Ship colour / trim upgrades per level
    # Lvl1=blue, Lvl2=teal, Lvl3=green, Lvl4=gold, Lvl5=purple
    SHIP_THEMES = [
        ((60,120,210),(30,80,170),CYAN),
        ((30,180,170),(20,120,110),TEAL),
        ((40,200,80),(20,130,50),GREEN),
        ((200,160,20),(140,100,10),GOLD),
        ((150,50,220),(100,20,160),PURPLE),
    ]
    body_col, wing_col, trim_col = SHIP_THEMES[min(level-1, 4)]

    # thruster glow
    glow_size = pulse(10+level*2, 5+level, 0.15, ticks)
    flame_col = (255, pulse(120,80,0.2,ticks), 0)
    pygame.draw.circle(surf, flame_col, (cx, cy+26), glow_size)

    # Extra side thrusters on level 3+
    if level >= 3:
        pygame.draw.circle(surf, flame_col, (cx-22, cy+18), pulse(5,3,0.2,ticks))
        pygame.draw.circle(surf, flame_col, (cx+22, cy+18), pulse(5,3,0.2,ticks))

    for i in range(4):
        ey = cy+20+i*5; col=(255,max(0,130-i*35),0)
        pygame.draw.ellipse(surf,col,(cx-4+i,ey,8-i*1,5))

    # body
    body=[(cx,cy-30),(cx+16,cy+2),(cx+11,cy+20),(cx-11,cy+20),(cx-16,cy+2)]
    pygame.draw.polygon(surf, body_col, body)
    pygame.draw.polygon(surf, trim_col, body, 2)

    # wings – wider on level 4+
    wext = 8 if level >= 4 else 0
    lw=[(cx-16,cy+2),(cx-30-wext,cy+20),(cx-11,cy+20)]
    rw=[(cx+16,cy+2),(cx+30+wext,cy+20),(cx+11,cy+20)]
    pygame.draw.polygon(surf, wing_col, lw); pygame.draw.polygon(surf, trim_col, lw, 2)
    pygame.draw.polygon(surf, wing_col, rw); pygame.draw.polygon(surf, trim_col, rw, 2)

    # cockpit
    pygame.draw.ellipse(surf,(170,220,255),(cx-7,cy-20,14,16))
    pygame.draw.ellipse(surf,trim_col,(cx-7,cy-20,14,16),2)

    # cannon tips (double cannons on level 2+, nose cannon on level 5)
    pygame.draw.rect(surf,LGREY,(cx-14,cy-8,4,12)); pygame.draw.rect(surf,LGREY,(cx+10,cy-8,4,12))
    if level >= 2:
        pygame.draw.rect(surf,trim_col,(cx-20,cy-2,4,10)); pygame.draw.rect(surf,trim_col,(cx+16,cy-2,4,10))
    if level >= 5:
        pygame.draw.rect(surf,GOLD,(cx-3,cy-34,6,14))

    # aura glow on level 4+
    if level >= 4:
        aura_r = pulse(36,6,0.08,ticks)
        aura_col=(trim_col[0]//3, trim_col[1]//3, trim_col[2]//3)
        pygame.draw.circle(surf, aura_col, (cx,cy), aura_r, 3)

def draw_enemy_fighter(surf, x, y, ticks, col):
    cx,cy=int(x),int(y)
    bob = int(math.sin(ticks*0.07+x*0.05)*3)
    cy+=bob
    body=[(cx,cy+28),(cx-14,cy),(cx-10,cy-14),(cx+10,cy-14),(cx+14,cy)]
    pygame.draw.polygon(surf,col,body); pygame.draw.polygon(surf,WHITE,body,2)
    lw=[(cx-14,cy),(cx-26,cy+14),(cx-10,cy+20)]
    rw=[(cx+14,cy),(cx+26,cy+14),(cx+10,cy+20)]
    pygame.draw.polygon(surf,lerp_col(col,BLACK,0.3),lw); pygame.draw.polygon(surf,WHITE,lw,2)
    pygame.draw.polygon(surf,lerp_col(col,BLACK,0.3),rw); pygame.draw.polygon(surf,WHITE,rw,2)
    pygame.draw.circle(surf,WHITE,(cx,cy-5),6)
    pygame.draw.circle(surf,lerp_col(col,WHITE,0.6),(cx,cy-5),4)
    # engine glow (downward)
    pygame.draw.circle(surf,(255,200,0),(cx,cy+30),pulse(5,3,0.2,ticks+int(x)))

def draw_enemy_heavy(surf, x, y, ticks, col):
    cx,cy=int(x),int(y)
    bob=int(math.sin(ticks*0.05+x*0.03)*2)
    cy+=bob
    pygame.draw.rect(surf,col,(cx-24,cy-18,48,40),border_radius=8)
    pygame.draw.rect(surf,WHITE,(cx-24,cy-18,48,40),2,border_radius=8)
    pygame.draw.rect(surf,lerp_col(col,BLACK,0.4),(cx-30,cy-6,14,24),border_radius=4)
    pygame.draw.rect(surf,lerp_col(col,BLACK,0.4),(cx+16,cy-6,14,24),border_radius=4)
    pygame.draw.circle(surf,WHITE,(cx,cy+4),10)
    pygame.draw.circle(surf,lerp_col(col,WHITE,0.7),(cx,cy+4),7)
    # cannons
    pygame.draw.rect(surf,LGREY,(cx-28,cy+14,8,16))
    pygame.draw.rect(surf,LGREY,(cx+20,cy+14,8,16))
    for gx in [cx-24,cx+24]:
        pygame.draw.circle(surf,(255,150,0),(gx,cy+32),pulse(4,2,0.2,ticks+int(x)))

def draw_boss(surf, x, y, ticks, hp_frac):
    cx,cy=int(x),int(y)
    # Core body
    body_col = lerp_col((200,0,0),(255,100,0),hp_frac)
    pygame.draw.ellipse(surf,body_col,(cx-55,cy-35,110,80))
    pygame.draw.ellipse(surf,WHITE,(cx-55,cy-35,110,80),3)
    # Side pods
    for sx in [-65,65]:
        pygame.draw.rect(surf,lerp_col(body_col,BLACK,0.4),(cx+sx-18,cy-18,36,48),border_radius=6)
        pygame.draw.rect(surf,WHITE,(cx+sx-18,cy-18,36,48),2,border_radius=6)
        pygame.draw.circle(surf,(255,200,0),(cx+sx,cy+36),pulse(6,3,0.25,ticks+abs(sx)))
    # Turrets
    for tx in [-30,0,30]:
        pygame.draw.circle(surf,LGREY,(cx+tx,cy+40),9)
        pygame.draw.rect(surf,LGREY,(cx+tx-3,cy+40,6,18))
    # Eye / core
    eye_col=(255,pulse(50,50,0.15,ticks),0)
    pygame.draw.circle(surf,eye_col,(cx,cy+5),22)
    pygame.draw.circle(surf,WHITE,(cx,cy+5),22,3)
    pygame.draw.circle(surf,(255,255,pulse(100,155,0.2,ticks)),(cx,cy+5),12)
    # HP bar above boss
    bar_w=140; bar_x=cx-70; bar_y=cy-60
    pygame.draw.rect(surf,(60,0,0),(bar_x,bar_y,bar_w,12),border_radius=6)
    pygame.draw.rect(surf,RED,(bar_x,bar_y,int(bar_w*hp_frac),12),border_radius=6)
    pygame.draw.rect(surf,WHITE,(bar_x,bar_y,bar_w,12),2,border_radius=6)
    txt_c(surf,"BOSS",font_tiny,RED,cx,bar_y-10,shad=False)

def draw_asteroid(surf, x, y, radius, angle):
    cx,cy=int(x),int(y)
    pts=[]
    for i in range(8):
        a=angle+i*math.pi/4
        r=radius*random.uniform(0.75,1.25) if False else radius*(0.75+0.25*math.sin(i*1.3))
        pts.append((cx+int(r*math.cos(a)),cy+int(r*math.sin(a))))
    pygame.draw.polygon(surf,(130,110,90),pts)
    pygame.draw.polygon(surf,(180,160,140),pts,2)

def draw_explosion(surf, x, y, frame, big=False):
    if frame>=20: return
    scale=2.0 if big else 1.0
    r=int(frame*5*scale)
    col=(255,max(0,220-frame*12),0)
    if r>0:
        pygame.draw.circle(surf,col,(int(x),int(y)),r,max(1,3-frame//7))
    for i in range(8):
        a=math.radians(i*45+frame*18)
        sr=r*0.7
        sx=int(x+sr*math.cos(a)); sy=int(y+sr*math.sin(a))
        pygame.draw.circle(surf,YELLOW,(sx,sy),max(1,int(5*scale)-frame//4))

def draw_laser(surf, x1,y1,x2,y2,col,width=3):
    pygame.draw.line(surf,WHITE,(x1,y1),(x2,y2),1)
    pygame.draw.line(surf,col,(x1,y1),(x2,y2),width)

def draw_shield(surf, x, y, ticks):
    r = pulse(36,4,0.1,ticks)
    col=(0,pulse(180,75,0.1,ticks),pulse(200,55,0.15,ticks))
    pygame.draw.circle(surf,col,(int(x),int(y)),r,3)

def draw_powerup(surf, x, y, kind, ticks):
    cx,cy=int(x),int(y)
    g=pulse(160,95,0.1,ticks)
    cols={"health":(0,g,0),"rapid":(g,g,0),"shield":(0,g//2,g),"bomb":(g,0,0),"spread":(g,g//2,0)}
    labels={"health":"+","rapid":"R","shield":"S","bomb":"B","spread":"3"}
    c=cols.get(kind,(g,g,g))
    pygame.draw.circle(surf,c,(cx,cy),16)
    pygame.draw.circle(surf,WHITE,(cx,cy),16,2)
    txt_c(surf,labels.get(kind,"?"),font_small,WHITE,cx,cy)

def draw_enemy_bullet(surf, x, y, col=RED):
    pygame.draw.ellipse(surf,col,(int(x)-4,int(y)-9,8,18))
    pygame.draw.ellipse(surf,WHITE,(int(x)-2,int(y)-7,4,14))

def draw_hud(surf, player, level, ticks):
    pygame.draw.rect(surf,(8,8,25),(0,0,WIDTH,48))
    pygame.draw.line(surf,CYAN,(0,48),(WIDTH,48),1)
    txt(surf,f"SCORE {player.score:,}",font_small,GOLD,10,14)
    txt_c(surf,f"LEVEL {level}",font_small,CYAN,WIDTH//2,26)
    # Lives
    for i in range(player.lives):
        lx=WIDTH-22-i*30; ly=24
        body=[(lx,ly-14),(lx+9,ly+2),(lx+6,ly+12),(lx-6,ly+12),(lx-9,ly+2)]
        pygame.draw.polygon(surf,BLUE,body); pygame.draw.polygon(surf,CYAN,body,1)
    # Rapid fire bar
    if player.rapid>0:
        pct=player.rapid/(FPS*6)
        pygame.draw.rect(surf,(60,60,0),(WIDTH//2-60,HEIGHT-18,120,8),border_radius=4)
        pygame.draw.rect(surf,YELLOW,(WIDTH//2-60,HEIGHT-18,int(120*pct),8),border_radius=4)
        txt_c(surf,"RAPID",font_tiny,YELLOW,WIDTH//2,HEIGHT-26)
    if player.shield_hp>0:
        pct=player.shield_hp/3
        pygame.draw.rect(surf,(0,0,60),(WIDTH//2+70,HEIGHT-18,80,8),border_radius=4)
        pygame.draw.rect(surf,CYAN,(WIDTH//2+70,HEIGHT-18,int(80*pct),8),border_radius=4)
        txt_c(surf,"SHIELD",font_tiny,CYAN,WIDTH//2+110,HEIGHT-26)
    if player.bombs>0:
        txt(surf,f"BOMBS:{player.bombs}",font_tiny,RED,10,HEIGHT-20)

# ── Game Objects ─────────────────────────────────────────────────────────────
class Player:
    SPEED=6
    def __init__(self):
        self.x=WIDTH/2; self.y=HEIGHT-80
        self.lives=3; self.score=0
        self.rapid=0; self.invincible=0
        self.shoot_cd=0; self.spread=0
        self.shield_hp=0; self.bombs=2
        self.level=1  # tracked for ship upgrades
    @property
    def rect(self): return pygame.Rect(self.x-12,self.y-26,24,44)
    def update(self,keys):
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: self.x-=self.SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.x+=self.SPEED
        if keys[pygame.K_UP]    or keys[pygame.K_w]: self.y-=self.SPEED
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: self.y+=self.SPEED
        self.x=max(18,min(WIDTH-18,self.x)); self.y=max(55,min(HEIGHT-18,self.y))
        if self.rapid>0: self.rapid-=1
        if self.invincible>0: self.invincible-=1
        if self.shoot_cd>0: self.shoot_cd-=1
        if self.spread>0: self.spread-=1
    def can_shoot(self):
        rate=7 if self.rapid>0 else 18
        if self.shoot_cd==0: self.shoot_cd=rate; return True
        return False
    def hit(self):
        if self.invincible>0: return False
        if self.shield_hp>0: self.shield_hp-=1; self.invincible=90; return False
        self.lives-=1; self.invincible=330; return self.lives<=0  # ~5.5 sec invincible after hit
    def draw(self,surf,ticks):
        if self.shield_hp>0: draw_shield(surf,self.x,self.y,ticks)
        draw_player(surf,self.x,self.y,ticks,self.invincible,self.level)

class PlayerBullet:
    def __init__(self,x,y,vx=0,vy=-16):
        self.x=float(x); self.y=float(y); self.vx=vx; self.vy=vy; self.active=True
    def update(self):
        self.x+=self.vx; self.y+=self.vy
        if self.y<-10 or self.x<-10 or self.x>WIDTH+10: self.active=False
    @property
    def rect(self): return pygame.Rect(self.x-4,self.y-10,8,20)
    def draw(self,surf,ticks):
        cx,cy=int(self.x),int(self.y)
        gc=(pulse(180,75,0.3,ticks),pulse(220,35,0.2,ticks),50)
        pygame.draw.ellipse(surf,gc,(cx-4,cy-10,8,20))
        pygame.draw.ellipse(surf,WHITE,(cx-2,cy-8,4,16))

class EnemyBullet:
    def __init__(self,x,y,vx=0,vy=6,col=RED,laser=False):
        self.x=float(x); self.y=float(y); self.vx=vx; self.vy=vy
        self.col=col; self.laser=laser; self.active=True
    def update(self):
        self.x+=self.vx; self.y+=self.vy
        if self.y>HEIGHT+10 or self.x<-20 or self.x>WIDTH+20: self.active=False
    @property
    def rect(self): return pygame.Rect(self.x-4,self.y-9,8,18)
    def draw(self,surf): draw_enemy_bullet(surf,self.x,self.y,self.col)

class Enemy:
    def __init__(self,x,y,kind,level):
        self.x=float(x); self.y=float(y)
        self.kind=kind  # "fighter","heavy","chicken"
        self.alive=True
        if kind=="fighter": self.hp=1; self.score_val=100; self.col=(220,80,60)
        elif kind=="heavy":  self.hp=3; self.score_val=300; self.col=(160,60,200)
        else:                self.hp=1; self.score_val=80;  self.col=(255,170,50)
        self.hp+=level//2
        self.shoot_cd=random.randint(114,329)
        self.shoot_rate=max(82,326-level*12)
    @property
    def rect(self):
        if self.kind=="heavy": return pygame.Rect(self.x-28,self.y-22,56,62)
        return pygame.Rect(self.x-18,self.y-20,36,50)
    def draw(self,surf,ticks):
        if self.kind=="fighter": draw_enemy_fighter(surf,self.x,self.y,ticks,self.col)
        elif self.kind=="heavy": draw_enemy_heavy(surf,self.x,self.y,ticks,self.col)
        else: draw_enemy_fighter(surf,self.x,self.y,ticks,self.col)
        # HP dots for heavy
        if self.kind=="heavy" and self.hp>1:
            for i in range(self.hp):
                pygame.draw.circle(surf,RED,(int(self.x)-10+i*10,int(self.y)-30),4)
    def shoot(self,player,level):
        bullets=[]
        if self.kind=="fighter":
            bullets.append(EnemyBullet(self.x,self.y+20,0,5+level*0.4))
        elif self.kind=="heavy":
            spd=4+level*0.3
            for vx in [-2,0,2]:
                bullets.append(EnemyBullet(self.x,self.y+30,vx,spd,PURPLE))
        else:
            # aimed shot
            dx=player.x-self.x; dy=player.y-self.y
            dist=math.hypot(dx,dy) or 1
            spd=5+level*0.3
            bullets.append(EnemyBullet(self.x,self.y+20,dx/dist*spd,dy/dist*spd,ORANGE))
        return bullets

class Boss:
    def __init__(self,level):
        self.x=WIDTH/2; self.y=180
        self.max_hp=40+level*20; self.hp=self.max_hp
        self.alive=True; self.level=level
        self.phase=1; self.move_t=0
        self.shoot_cd=0; self.pattern=0
    @property
    def rect(self): return pygame.Rect(self.x-60,self.y-40,120,90)
    @property
    def hp_frac(self): return max(0,self.hp/self.max_hp)
    def update(self):
        self.move_t+=0.015
        self.x=WIDTH/2+math.sin(self.move_t)*260
        self.y=160+math.sin(self.move_t*0.7)*40
        if self.hp_frac<0.5: self.phase=2
        if self.hp_frac<0.25: self.phase=3
        if self.shoot_cd>0: self.shoot_cd-=1
    def can_shoot(self):
        rate=max(40,112-self.level*4-self.phase*8)
        if self.shoot_cd==0: self.shoot_cd=rate; return True
        return False
    def shoot(self,player):
        bullets=[]; px,py=player.x,player.y; bx,by=self.x,self.y
        dx=px-bx; dy=py-by; dist=math.hypot(dx,dy) or 1
        spd=6+self.level*0.5
        self.pattern=(self.pattern+1)%4
        if self.pattern==0:  # aimed
            bullets.append(EnemyBullet(bx,by+50,dx/dist*spd,dy/dist*spd,RED))
        elif self.pattern==1:  # spread 5
            for i in range(5):
                a=math.atan2(dy,dx)+math.radians(-40+i*20)
                bullets.append(EnemyBullet(bx,by+50,math.cos(a)*spd,math.sin(a)*spd,ORANGE))
        elif self.pattern==2:  # ring (phase 2+)
            n=8 if self.phase>=2 else 0
            for i in range(n):
                a=math.radians(i*360//n)
                bullets.append(EnemyBullet(bx,by+50,math.cos(a)*4,math.sin(a)*4,PURPLE))
        else:  # triple down
            for vx in [-3,0,3]:
                bullets.append(EnemyBullet(bx-vx*8,by+50,vx,spd,RED))
        return bullets
    def draw(self,surf,ticks): draw_boss(surf,self.x,self.y,ticks,self.hp_frac)

class Asteroid:
    def __init__(self,x=None,speed=None,radius=None):
        self.x=float(x or random.randint(30,WIDTH-30))
        self.y=float(-30)
        self.vy=speed or random.uniform(1.5,3.5)
        self.vx=random.uniform(-1.0,1.0)
        self.radius=radius or random.randint(18,40)
        self.angle=random.uniform(0,math.pi*2)
        self.spin=random.uniform(-0.03,0.03)
        self.hp=max(1,self.radius//15)
        self.active=True
    def update(self):
        self.x+=self.vx; self.y+=self.vy; self.angle+=self.spin
        if self.y>HEIGHT+60: self.active=False
    @property
    def rect(self): return pygame.Rect(self.x-self.radius,self.y-self.radius,self.radius*2,self.radius*2)
    def draw(self,surf): draw_asteroid(surf,self.x,self.y,self.radius,self.angle)

class Explosion:
    def __init__(self,x,y,big=False): self.x=x;self.y=y;self.frame=0;self.big=big
    def update(self): self.frame+=1
    @property
    def done(self): return self.frame>=20  # Bug fix: match draw_explosion's frame>=20 cutoff for both sizes
    def draw(self,surf): draw_explosion(surf,self.x,self.y,self.frame,self.big)

class Powerup:
    KINDS=["health","rapid","shield","bomb","spread"]
    def __init__(self,x,y):
        self.x=float(x);self.y=float(y)
        self.kind=random.choice(self.KINDS)
        self.active=True; self.vy=1.8
    def update(self):
        self.y+=self.vy
        if self.y>HEIGHT+30: self.active=False
    @property
    def rect(self): return pygame.Rect(self.x-16,self.y-16,32,32)
    def draw(self,surf,ticks): draw_powerup(surf,self.x,self.y,self.kind,ticks)

# ── Level builder ─────────────────────────────────────────────────────────────
def build_level(level):
    enemies=[]
    if level<=5:
        rows=min(2+level,5); cols=min(5+level,10)
        x_gap=min(80,(WIDTH-80)//max(cols,1))
        x0=(WIDTH-x_gap*(cols-1))//2
        for r in range(rows):
            for c in range(cols):
                kind="heavy" if (r==0 and level>=3) else "fighter"
                enemies.append(Enemy(x0+c*x_gap, 90+r*70, kind, level))
    # Extra "chicken" dive-bombers on higher levels
    if level>=2:
        for _ in range(level*2):
            enemies.append(Enemy(random.randint(60,WIDTH-60), random.randint(-200,-60), "chicken", level))
    return enemies

# ── Screen drawers ────────────────────────────────────────────────────────────
def scr_title(surf,ticks,unlocked=1):
    surf.fill(DARK_BLUE); draw_stars(surf)

    # ── Title ──────────────────────────────────────────────────────────
    c=(pulse(200,55,0.05,ticks),pulse(160,95,0.07,ticks),50)
    txt_c(surf,"SPACE SHOOTER",font_big,c,WIDTH//2,52)
    txt_c(surf,"★  GALAXY STRIKE  ★",font_mid,CYAN,WIDTH//2,104)

    # ── Divider ────────────────────────────────────────────────────────
    pygame.draw.line(surf,GREY,(60,126),(WIDTH-60,126),1)

    # ── Level map ──────────────────────────────────────────────────────
    LEVEL_NAMES=["NEBULA ASSAULT","ASTEROID BELT","DARK MATTER","VOID STORM","GALACTIC CORE"]
    LEVEL_COLS =[CYAN, TEAL, GREEN, GOLD, PURPLE]
    lw,lh=130,58; gap=14
    total_w=5*lw+4*gap; x0=(WIDTH-total_w)//2; ly=138
    for i in range(5):
        lnum=i+1
        lx=x0+i*(lw+gap)
        locked=lnum>unlocked
        bg=(18,18,48) if locked else lerp_col((12,28,70),LEVEL_COLS[i],0.18)
        border=GREY if locked else LEVEL_COLS[i]
        pygame.draw.rect(surf,bg,(lx,ly,lw,lh),border_radius=10)
        pygame.draw.rect(surf,border,(lx,ly,lw,lh),2,border_radius=10)
        num_col=GREY if locked else LEVEL_COLS[i]
        txt_c(surf,f"LV{lnum}",font_small,num_col,lx+lw//2,ly+14)
        words=LEVEL_NAMES[i].split()
        txt_c(surf,words[0],font_tiny,GREY if locked else WHITE,lx+lw//2,ly+34)
        txt_c(surf,words[1] if len(words)>1 else "",font_tiny,GREY if locked else LGREY,lx+lw//2,ly+48)
        if locked:
            pygame.draw.rect(surf,GREY,(lx+lw//2-7,ly+lh-20,14,12),border_radius=3)
            pygame.draw.circle(surf,GREY,(lx+lw//2,ly+lh-22),6,2)
        if i<4:
            ax=lx+lw+2; ay=ly+lh//2
            col=LEVEL_COLS[i] if lnum<unlocked else GREY
            pygame.draw.line(surf,col,(ax,ay),(ax+gap-4,ay),2)
            pygame.draw.polygon(surf,col,[(ax+gap-4,ay-4),(ax+gap,ay),(ax+gap-4,ay+4)])

    # ── Divider ────────────────────────────────────────────────────────
    menu_top = ly + lh + 18          # ~214 — start menu right below level map
    pygame.draw.line(surf,GREY,(60,menu_top-6),(WIDTH-60,menu_top-6),1)

    # ── Menu options ───────────────────────────────────────────────────
    ROW = 42                          # vertical spacing between every menu row
    if unlocked == 1:
        menu_items = [
            ("1 – START GAME",  GREEN),
            ("2 – HIGH SCORES", YELLOW),
            ("3 – INSTRUCTIONS",CYAN),
            ("4 – QUIT",        RED),
        ]
    else:
        menu_items = [
            ("1 – NEW GAME  (Level 1)",          GREEN),
            (f"2 – CONTINUE  (Level {unlocked})", CYAN),
            ("3 – HIGH SCORES",                  YELLOW),
            ("4 – INSTRUCTIONS",                 CYAN),
            ("5 – QUIT",                         RED),
        ]

    # Draw a subtle panel behind the menu
    panel_h = len(menu_items)*ROW + 16
    pygame.draw.rect(surf,(12,12,36),(WIDTH//2-200, menu_top-4, 400, panel_h), border_radius=10)
    pygame.draw.rect(surf,(40,40,80),(WIDTH//2-200, menu_top-4, 400, panel_h), 1, border_radius=10)

    for idx,(label,col) in enumerate(menu_items):
        txt_c(surf, label, font_small, col, WIDTH//2, menu_top + 8 + idx*ROW)

    # ── Controls hint at bottom ────────────────────────────────────────
    pygame.draw.line(surf,GREY,(60,HEIGHT-44),(WIDTH-60,HEIGHT-44),1)
    txt_c(surf,"WASD / Arrows = Move   |   Space = Shoot   |   B = Bomb",
          font_tiny,GREY,WIDTH//2,HEIGHT-26)

def scr_instructions(surf):
    surf.fill(DARK_BLUE); draw_stars(surf)
    txt_c(surf,"INSTRUCTIONS",font_mid,CYAN,WIDTH//2,50)
    lines=[
        ("MOVE","WASD or Arrow Keys"),
        ("SHOOT","SPACE  –  hold to rapid-fire"),
        ("BOMB","B key  –  screen-clear bomb"),
        ("HEALTH  +","Restores 1 life (max 5)"),
        ("RAPID   R","6 seconds fast shooting"),
        ("SHIELD  S","3 hits absorbed"),
        ("BOMB    B","Extra screen-clear bomb"),
        ("SPREAD  3","Triple spread shot for 8s"),
        ("SCORING","Fighter=100  Heavy=300  Boss=2000"),
        ("LEVELS","5 levels + Boss every level"),
        ("GOAL","Clear all enemies. Don't die!"),
    ]
    for i,(lab,desc) in enumerate(lines):
        y=110+i*48
        pygame.draw.rect(surf,(18,18,48),(55,y-6,WIDTH-110,40),border_radius=6)
        txt(surf,lab,font_tiny,GOLD,75,y,shad=False)
        txt(surf,desc,font_tiny,LGREY,75,y+18,shad=False)
    txt_c(surf,"ENTER – back to menu",font_small,GREY,WIDTH//2,HEIGHT-36)

def scr_levelclear(surf,level,score,ticks):
    surf.fill(DARK_BLUE); draw_stars(surf)
    c=(pulse(80,175,0.08,ticks),220,pulse(80,175,0.06,ticks))
    txt_c(surf,f"LEVEL {level} CLEAR!",font_big,c,WIDTH//2,210)
    txt_c(surf,f"Score: {score:,}",font_mid,GOLD,WIDTH//2,290)

    # Ship upgrade preview
    UPGRADE_NAMES = ["","TEAL CRUISER","EMERALD STRIKER","GOLDEN EAGLE","VOID PHANTOM",""]
    UPGRADE_DESC  = ["","Side thrusters + dual cannons","Boosted thrusters + triple shot","Wide wings + golden aura","Nose cannon + full power aura",""]
    UPGRADE_COLS  = [None, TEAL, GREEN, GOLD, PURPLE, CYAN]
    next_lvl = level + 1
    if next_lvl <= 5:  # Bug fix: only show upgrade if there IS a next level with an upgrade
        uc = UPGRADE_COLS[next_lvl]
        txt_c(surf,"SHIP UPGRADED!",font_mid,uc,WIDTH//2,355)
        txt_c(surf,UPGRADE_NAMES[next_lvl],font_small,WHITE,WIDTH//2,400)
        txt_c(surf,UPGRADE_DESC[next_lvl],font_tiny,LGREY,WIDTH//2,430)
        txt_c(surf,"✦ +1 Life  ✦  +1 Bomb  ✦  Position Reset ✦",font_tiny,GREEN,WIDTH//2,458)
        # Draw the next-level ship as preview
        draw_player(surf,WIDTH//2,530,ticks,0,next_lvl)

    txt_c(surf,"ENTER – next level",font_small,CYAN,WIDTH//2,HEIGHT-30)

def scr_bosswarn(surf,ticks):
    surf.fill(DARK_BLUE); draw_stars(surf)
    c=(255,pulse(0,255,0.2,ticks),0)
    txt_c(surf,"WARNING!",font_huge,c,WIDTH//2,260)
    txt_c(surf,"BOSS INCOMING",font_mid,RED,WIDTH//2,350)
    txt_c(surf,"Prepare yourself...",font_small,LGREY,WIDTH//2,420)

def scr_gameover(surf,score,hi,ticks):
    surf.fill(DARK_BLUE); draw_stars(surf)
    c=(pulse(200,55,0.1,ticks),40,40)
    txt_c(surf,"GAME OVER",font_big,c,WIDTH//2,230)
    txt_c(surf,f"Score:     {score:,}",font_mid,YELLOW,WIDTH//2,320)
    txt_c(surf,f"High Score:{hi:,}",font_mid,GOLD,WIDTH//2,370)
    txt_c(surf,"ENTER – menu",font_small,CYAN,WIDTH//2,450)

def scr_victory(surf,score,ticks):
    surf.fill(DARK_BLUE); draw_stars(surf)
    c=(GOLD[0],pulse(180,75,0.1,ticks),50)
    txt_c(surf,"GALAXY SAVED!",font_big,c,WIDTH//2,230)
    txt_c(surf,f"Final Score: {score:,}",font_mid,YELLOW,WIDTH//2,330)
    txt_c(surf,"ENTER – menu",font_small,CYAN,WIDTH//2,420)

def scr_highscores(surf,scores,ticks):
    surf.fill(DARK_BLUE); draw_stars(surf)
    txt_c(surf,"HIGH SCORES",font_mid,GOLD,WIDTH//2,60)
    if not scores:
        txt_c(surf,"No scores yet!",font_small,GREY,WIDTH//2,300)
    else:
        cols=[GOLD,CYAN,LGREY]
        for i,s in enumerate(scores[:10]):
            c=cols[min(i,2)]
            txt_c(surf,f"#{i+1:02d}   {s:,}",font_small,c,WIDTH//2,130+i*44)
    txt_c(surf,"ENTER – menu",font_small,GREY,WIDTH//2,HEIGHT-40)

# ── Level runner ──────────────────────────────────────────────────────────────
def run_level(level, player):
    """Returns 'dead','clear','quit'."""
    enemies   = build_level(level)
    p_bullets = []; e_bullets = []; asteroids = []
    explosions= []; powerups  = []

    direction=1; move_t=0
    base_spd=2.2+level*1.0
    ast_timer=random.randint(40,100)
    ticks=0; boss_spawned=False; boss=None

    while True:
        dt=clock.tick(FPS); ticks+=1

        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit();sys.exit()
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_q: return "quit"
                if event.key==pygame.K_b and player.bombs>0:
                    # BOMB: destroy all enemy bullets + damage all enemies
                    player.bombs-=1
                    e_bullets.clear()
                    for e in enemies:
                        if e.alive:
                            e.hp-=2
                            if e.hp<=0:  # Bug fix: properly kill enemies at 0 hp
                                e.alive=False
                                explosions.append(Explosion(e.x,e.y,True))
                    if boss: boss.hp-=10

        keys=pygame.key.get_pressed()
        player.update(keys)

        # Shoot
        if keys[pygame.K_SPACE] and player.can_shoot():
            px,py=player.x,player.y-32
            lv=player.level
            if player.spread>0:
                # spread powerup: always 3 angled shots
                for vx in [-4,0,4]: p_bullets.append(PlayerBullet(px,py,vx,-16))
            elif lv==1:
                # Level 1: single centre bullet
                p_bullets.append(PlayerBullet(px,py))
            elif lv==2:
                # Level 2: two bullets side by side
                p_bullets.append(PlayerBullet(px-7,py,0,-16))
                p_bullets.append(PlayerBullet(px+7,py,0,-16))
            elif lv==3:
                # Level 3: triple spread (like spread powerup but permanent)
                for vx in [-3,0,3]: p_bullets.append(PlayerBullet(px,py,vx,-16))
            elif lv==4:
                # Level 4: four bullets (two pairs)
                for ox in [-12,-4,4,12]: p_bullets.append(PlayerBullet(px+ox,py,0,-16))
            else:
                # Level 5: five bullets — centre + angled pair + wide pair
                p_bullets.append(PlayerBullet(px,py,0,-17))
                for vx in [-3,3]:   p_bullets.append(PlayerBullet(px,py,vx,-15))
                for vx in [-6,6]:   p_bullets.append(PlayerBullet(px,py,vx,-13))
            # Rapid-fire bonus: still adds side bullets on top
            if player.rapid>0 and lv<3:
                p_bullets.append(PlayerBullet(px-14,py+8,0,-14))
                p_bullets.append(PlayerBullet(px+14,py+8,0,-14))

        # ── Enemy grid movement ───────────────────────────────────────────
        move_t+=1
        living=[e for e in enemies if e.alive]
        interval=max(1,8-level*1-len([e for e in enemies if not e.alive])//4)
        if move_t>=interval:
            move_t=0
            if living:
                edge=any(e.x+base_spd*direction>WIDTH-28 or e.x+base_spd*direction<28
                          for e in living)
                if edge:
                    direction*=-1
                    for e in living:
                        e.y+=18
                        if e.y>HEIGHT-100: return "dead"
                for e in living: e.x+=base_spd*direction

        # Enemy shooting
        for e in living:
            e.shoot_cd-=1
            if e.shoot_cd<=0:
                e.shoot_cd=e.shoot_rate
                e_bullets+=e.shoot(player,level)

        # ── Boss ─────────────────────────────────────────────────────────
        if not living and not boss_spawned:
            boss_spawned=True
            boss=Boss(level)
        if boss and boss.alive:
            boss.update()
            if boss.can_shoot(): e_bullets+=boss.shoot(player)
            if boss.rect.colliderect(player.rect) and player.invincible<=0:  # Bug fix: respect invincibility
                if player.hit(): return "dead"

        # ── Asteroids ────────────────────────────────────────────────────
        ast_timer-=1
        if ast_timer<=0:
            ast_timer=random.randint(max(20,90-level*10),max(40,160-level*12))
            asteroids.append(Asteroid())
        for a in asteroids: a.update()
        # asteroid vs player
        for a in asteroids:
            if a.active and a.rect.colliderect(player.rect):
                a.hp-=1
                if a.hp<=0: a.active=False; explosions.append(Explosion(a.x,a.y))
                if player.invincible<=0:  # Bug fix: respect invincibility
                    if player.hit(): return "dead"
        asteroids=[a for a in asteroids if a.active]

        # ── Player bullets ────────────────────────────────────────────────
        for b in p_bullets: b.update()
        for b in p_bullets:
            if not b.active: continue
            # vs enemies — re-check alive so a bullet can't hit an already-killed enemy
            for e in enemies:
                if not e.alive: continue
                if b.rect.colliderect(e.rect):
                    e.hp-=1; b.active=False
                    if e.hp<=0:
                        e.alive=False
                        player.score+=e.score_val*level
                        explosions.append(Explosion(e.x,e.y))
                        if random.random()<0.18: powerups.append(Powerup(e.x,e.y))
                    break
            # vs boss
            if boss and boss.alive and b.rect.colliderect(boss.rect):
                boss.hp-=1; b.active=False
                if boss.hp<=0:
                    boss.alive=False
                    player.score+=2000*level
                    explosions.append(Explosion(boss.x,boss.y,True))
                    explosions.append(Explosion(boss.x-40,boss.y+20,True))
                    explosions.append(Explosion(boss.x+40,boss.y-10,True))
                    powerups.append(Powerup(boss.x,boss.y))
            # vs asteroids
            for a in asteroids:
                if a.active and b.rect.colliderect(a.rect):
                    a.hp-=1; b.active=False
                    if a.hp<=0:
                        a.active=False; explosions.append(Explosion(a.x,a.y))
                        player.score+=50
                    break
        p_bullets=[b for b in p_bullets if b.active]

        # ── Enemy bullets ─────────────────────────────────────────────────
        for b in e_bullets: b.update()
        if player.invincible <= 0:  # Bug fix: skip ALL bullet checks while invincible
            for b in e_bullets:
                if b.active and b.rect.colliderect(player.rect):
                    b.active=False
                    explosions.append(Explosion(player.x,player.y))
                    if player.hit(): return "dead"
        else:
            # Still deactivate bullets that pass through (visual clean-up)
            for b in e_bullets:
                if b.active and b.rect.colliderect(player.rect):
                    b.active=False
        e_bullets=[b for b in e_bullets if b.active]

        # ── Powerups ──────────────────────────────────────────────────────
        for p in powerups: p.update()
        for p in powerups:
            if p.active and p.rect.colliderect(player.rect):
                p.active=False
                k=p.kind
                if k=="health": player.lives=min(5,player.lives+1)
                elif k=="rapid": player.rapid=FPS*6
                elif k=="shield": player.shield_hp=3
                elif k=="bomb": player.bombs=min(5,player.bombs+1)
                elif k=="spread": player.spread=FPS*8
        powerups=[p for p in powerups if p.active]

        # ── Explosions ────────────────────────────────────────────────────
        for ex in explosions: ex.update()
        explosions=[ex for ex in explosions if not ex.done]

        # ── Check clear ───────────────────────────────────────────────────
        if boss_spawned and boss and not boss.alive:
            return "clear"

        # ── Draw ─────────────────────────────────────────────────────────
        screen.fill(DARK_BLUE)
        update_stars(1.0+level*0.15)
        draw_stars(screen)

        for a in asteroids: a.draw(screen)
        for e in enemies:
            if e.alive: e.draw(screen,ticks)
        if boss and boss.alive: boss.draw(screen,ticks)
        for b in e_bullets: b.draw(screen)
        for b in p_bullets: b.draw(screen,ticks)
        for ex in explosions: ex.draw(screen)
        for p in powerups: p.draw(screen,ticks)
        player.draw(screen,ticks)
        draw_hud(screen,player,level,ticks)

        # Boss warning banner
        if boss and boss.alive and boss.hp_frac<0.3:
            c=(255,pulse(0,255,0.25,ticks),0)
            txt_c(screen,"⚠  BOSS ENRAGED  ⚠",font_small,c,WIDTH//2,HEIGHT-50)

        pygame.display.flip()

# ── Main ──────────────────────────────────────────────────────────────────────
MAX_LEVELS=5

def main():
    high_scores=[]; ticks=0; state="title"; player=None; level=1
    warn_timer=0; unlocked_level=1

    while True:
        ticks+=1; update_stars()

        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit();sys.exit()
            if event.type==pygame.KEYDOWN:
                if state=="title":
                    if event.key==pygame.K_1:
                        # New game – always level 1
                        player=Player(); level=1; player.level=1; state="playing"
                    elif event.key==pygame.K_2:
                        if unlocked_level>1:
                            # Continue from highest unlocked level
                            player=Player(); level=unlocked_level; player.level=level; state="playing"
                        else:
                            state="highscores"
                    elif event.key==pygame.K_3:
                        state="highscores" if unlocked_level>1 else "instructions"
                    elif event.key==pygame.K_4:
                        if unlocked_level>1: state="instructions"
                        else: pygame.quit();sys.exit()
                    elif event.key==pygame.K_5:
                        if unlocked_level>1: pygame.quit();sys.exit()
                    elif event.key==pygame.K_ESCAPE: pygame.quit();sys.exit()
                elif state in("instructions","highscores"):
                    if event.key in(pygame.K_RETURN,pygame.K_ESCAPE): state="title"
                elif state=="levelclear":
                    if event.key==pygame.K_RETURN:
                        level+=1; player.level=level
                        if level>unlocked_level: unlocked_level=level
                        # Reset ship for next level
                        player.lives=3
                        player.rapid=0; player.spread=0
                        player.shield_hp=0; player.bombs=min(player.bombs+1,5)
                        player.invincible=0; player.shoot_cd=0
                        player.x=WIDTH/2; player.y=HEIGHT-80
                        warn_timer=FPS*3; state="bosswarn"
                elif state in("gameover","victory"):
                    if event.key==pygame.K_RETURN: state="title"

        # Boss warn countdown
        if state=="bosswarn":
            warn_timer-=1
            if warn_timer<=0: state="playing"

        # Draw static screens
        screen.fill(DARK_BLUE); draw_stars(screen)
        if state=="title":          scr_title(screen,ticks,unlocked_level)
        elif state=="instructions": scr_instructions(screen)
        elif state=="highscores":   scr_highscores(screen,high_scores,ticks)
        elif state=="levelclear":   scr_levelclear(screen,level,player.score,ticks)
        elif state=="bosswarn":     scr_bosswarn(screen,ticks)
        elif state=="gameover":     scr_gameover(screen,player.score,high_scores[0] if high_scores else 0,ticks)
        elif state=="victory":      scr_victory(screen,player.score,ticks)
        elif state=="playing":
            result=run_level(level,player)
            if result=="clear":
                if level>=MAX_LEVELS:
                    high_scores.append(player.score); high_scores.sort(reverse=True)
                    if level>=unlocked_level: unlocked_level=level
                    state="victory"
                else:
                    state="levelclear"
            elif result=="dead":
                high_scores.append(player.score); high_scores.sort(reverse=True)
                state="gameover"
            elif result=="quit":
                high_scores.append(player.score); high_scores.sort(reverse=True)
                state="title"
            continue

        pygame.display.flip(); clock.tick(FPS)

if __name__=="__main__":
    main()