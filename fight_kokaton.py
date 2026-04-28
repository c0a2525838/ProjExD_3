import os
import random
import sys
import time
import math
import pygame as pg

WIDTH = 1100
HEIGHT = 650
NUM_OF_BOMBS = 5

os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    delta = {
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)
    imgs = {
        (+5, 0): img,
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),
        (-5, 0): img0,
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),
    }

    def __init__(self, xy):
        self.img = Bird.imgs[(+5, 0)]
        self.rct = self.img.get_rect()
        self.rct.center = xy
        self.dire = (+5, 0)  # ★ 追加：向き

    def change_img(self, num, screen):
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst, screen):
        sum_mv = [0, 0]
        for k, mv in Bird.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])

        if sum_mv != [0, 0]:
            self.dire = tuple(sum_mv)  # ★ 向きを更新
            self.img = Bird.imgs[self.dire]

        screen.blit(self.img, self.rct)


class Beam:
    def __init__(self, bird):
        # ★ Bird の向きベクトルを取得
        self.vx, self.vy = bird.dire

        # ★ 角度計算（pygame座標系に合わせて -vy）
        theta = math.atan2(-self.vy, self.vx)
        deg = math.degrees(theta)

        # ★ ビーム画像を回転
        img0 = pg.image.load("fig/beam.png")
        self.img = pg.transform.rotozoom(img0, deg, 1.0)
        self.rct = self.img.get_rect()

        # ★ 発射位置（向きに応じて調整）
        bx = bird.rct.centerx + bird.rct.width * (self.vx / 5)
        by = bird.rct.centery + bird.rct.height * (self.vy / 5)
        self.rct.center = (bx, by)

    def update(self, screen):
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)


class Bomb:
    def __init__(self):
        self.img = pg.Surface((20, 20))
        pg.draw.circle(self.img, (255, 0, 0), (10, 10), 10)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = 5, 5

    def update(self, screen):
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)


class Explosion:
    def __init__(self, center):
        img0 = pg.image.load("fig/explosion.gif")
        img1 = pg.transform.flip(img0, True, True)

        self.imgs = [img0, img1]
        self.rct = img0.get_rect()
        self.rct.center = center

        self.life = 20
        self.frame = 0

    def update(self, screen):
        if self.life <= 0:
            return
        self.frame = (self.frame + 1) % 2
        screen.blit(self.imgs[self.frame], self.rct)
        self.life -= 1


class Score:
    def __init__(self):
        self.fonto = pg.font.SysFont(None, 30)
        self.color = (0, 0, 255)
        self.score = 0
        self.img = self.fonto.render(f"Score: {self.score}", 0, self.color)
        self.rct = self.img.get_rect()
        self.rct.center = (100, HEIGHT - 50)

    def add(self, amount=1):
        self.score += amount

    def update(self, screen):
        self.img = self.fonto.render(f"Score: {self.score}", 0, self.color)
        screen.blit(self.img, self.rct)


def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")

    bird = Bird((300, 200))
    bombs = [Bomb() for _ in range(NUM_OF_BOMBS)]
    beam_list = []
    explosions = []
    score = Score()

    clock = pg.time.Clock()

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                beam_list.append(Beam(bird))

        screen.blit(bg_img, (0, 0))

        # ゲームオーバー判定
        for bomb in bombs:
            if bomb is None:
                continue
            if bird.rct.colliderect(bomb.rct):
                bird.change_img(8, screen)
                fonto = pg.font.Font(None, 80)
                txt = fonto.render("Game Over", True, (255, 0, 0))
                screen.blit(txt, (WIDTH//2 - 150, HEIGHT//2))
                pg.display.update()
                time.sleep(2)
                return

        # None 除去
        bombs = [b for b in bombs if b is not None]
        beam_list = [b for b in beam_list if b is not None]

        # ビーム vs 爆弾
        for bi, beam in enumerate(beam_list):
            if beam is None:
                continue
            for i, bomb in enumerate(bombs):
                if bomb is None:
                    continue

                if beam.rct.colliderect(bomb.rct):

                    # 爆発エフェクト
                    explosions.append(Explosion(bomb.rct.center))

                    # 喜びエフェクト
                    bird.change_img(6, screen)
                    bomb.update(screen)
                    pg.display.update()
                    time.sleep(0.2)
                    bird.change_img(3, screen)

                    score.add(1)

                    bombs[i] = None
                    beam_list[bi] = None
                    break

        # None 除去
        bombs = [b for b in bombs if b is not None]
        beam_list = [b for b in beam_list if b is not None]

        # 画面外ビーム削除
        beam_list = [b for b in beam_list if b.rct.left < WIDTH and b.rct.right > 0]

        # 爆発の寿命管理
        explosions = [ex for ex in explosions if ex.life > 0]

        # 更新
        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)

        for beam in beam_list:
            beam.update(screen)

        for bomb in bombs:
            bomb.update(screen)

        for ex in explosions:
            ex.update(screen)

        score.update(screen)

        pg.display.update()
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()