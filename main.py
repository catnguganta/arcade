import arcade
import random

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_TITLE = "Eleven vs Monsters"
PLAYER_SPEED = 5
BULLET_SPEED = 10
MONSTER_BASE_SPEED = 3
WALL_HEIGHT = 500


class GridGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        self.all_sprites = arcade.SpriteList()
        self.monsters = arcade.SpriteList()
        self.bullets = arcade.SpriteList()

        self.player = None
        self.hole = None
        self.score = 0
        self.level = 1
        self.game_state = "PLAYING"

    def setup(self):
        self.all_sprites.clear()
        self.monsters.clear()
        self.bullets.clear()
        self.score = 0
        self.level = 1
        self.game_state = "PLAYING"

        # Фон
        try:
            background = arcade.Sprite('room.png', scale=1)
            background.center_x = SCREEN_WIDTH // 2
            background.center_y = SCREEN_HEIGHT // 2
            self.all_sprites.append(background)
        except:
            pass

        # Яма
        try:
            self.hole = arcade.Sprite('hole.png', scale=1.2)
            self.hole.bottom = 50
            self.hole.right = SCREEN_WIDTH - 100
            self.all_sprites.append(self.hole)
        except:
            # Если нет картинки ямы, создаем невидимую точку для спавна
            self.hole = arcade.SpriteSolidColor(10, 10, arcade.color.BLACK)
            self.hole.position = (SCREEN_WIDTH - 150, 100)

        # Оди
        self.player = arcade.Sprite('eleven.png', scale=2)
        self.player.center_x = 200
        self.player.bottom = 50
        self.all_sprites.append(self.player)

    def spawn_monster(self):
        names = ['demogorgon.png', 'vecna.png', 'slime.png']
        try:
            m = arcade.Sprite(random.choice(names), scale=0.9)
        except:
            m = arcade.SpriteSolidColor(50, 70, arcade.color.DARK_RED)

        m.center_x = self.hole.center_x
        m.center_y = self.hole.center_y
        m.speed = MONSTER_BASE_SPEED + (self.level ** 1.8)
        self.monsters.append(m)
        self.all_sprites.append(m)

    def on_draw(self):
        self.clear()

        if self.game_state == "PLAYING":
            self.all_sprites.draw()
            self.bullets.draw()
            targets = {1: 5, 2: 10, 3: 20}
            arcade.draw_text(f"Уровень: {self.level} | Убито: {self.score}/{targets[self.level]}",
                             20, SCREEN_HEIGHT - 40, arcade.color.WHITE, 18)

        elif self.game_state == "GAME_OVER":
            # Просто черный экран и текст
            arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, arcade.color.BLACK)
            arcade.draw_text("YOU LOSE :(", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20,
                             arcade.color.RED, 40, anchor_x="center")
            arcade.draw_text("Нажми R для рестарта", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40,
                             arcade.color.WHITE, 20, anchor_x="center")

        elif self.game_state == "WIN":
            arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, arcade.color.BLACK)
            arcade.draw_text("YOU WIN :)", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             arcade.color.GOLD, 50, anchor_x="center")

    def on_update(self, delta_time):
        if self.game_state != "PLAYING":
            return

        self.player.update()

        # Ограничения (стены и края)
        if self.player.left < 0: self.player.left = 0
        if self.player.right > SCREEN_WIDTH: self.player.right = SCREEN_WIDTH
        if self.player.bottom < 0: self.player.bottom = 0
        if self.player.top > WALL_HEIGHT: self.player.top = WALL_HEIGHT

        if len(self.monsters) == 0:
            self.spawn_monster()

        for m in self.monsters:
            if m.center_x > self.player.center_x:
                m.change_x = -m.speed
            else:
                m.change_x = m.speed
            if m.center_y > self.player.center_y:
                m.change_y = -m.speed
            else:
                m.change_y = m.speed
            m.update()

            if arcade.check_for_collision(self.player, m):
                self.game_state = "GAME_OVER"

        self.bullets.update()
        for bullet in self.bullets:
            hit_list = arcade.check_for_collision_with_list(bullet, self.monsters)
            if hit_list:
                bullet.remove_from_sprite_lists()
                for m in hit_list:
                    m.remove_from_sprite_lists()
                    self.score += 1
            if bullet.left > SCREEN_WIDTH or bullet.right < 0:
                bullet.remove_from_sprite_lists()

        targets = {1: 5, 2: 10, 3: 20}
        if self.score >= targets.get(self.level, 999):
            self.level += 1
            self.score = 0
            if self.level > 3:
                self.game_state = "WIN"

    def on_key_press(self, key, modifiers):
        if key == arcade.key.R:
            self.setup()

        if self.game_state != "PLAYING": return

        if key in [arcade.key.UP, arcade.key.W]:
            self.player.change_y = PLAYER_SPEED
        elif key in [arcade.key.DOWN, arcade.key.S]:
            self.player.change_y = -PLAYER_SPEED
        elif key in [arcade.key.LEFT, arcade.key.A]:
            self.player.change_x = -PLAYER_SPEED
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player.change_x = PLAYER_SPEED

        if key == arcade.key.SPACE or key == arcade.key.E:
            try:
                waffle = arcade.Sprite('waffle.png', scale=1)
            except:
                waffle = arcade.SpriteSolidColor(20, 15, arcade.color.YELLOW)
            waffle.center_x = self.player.center_x
            waffle.center_y = self.player.center_y
            waffle.change_x = BULLET_SPEED
            self.bullets.append(waffle)

    def on_key_release(self, key, modifiers):
        if key in [arcade.key.UP, arcade.key.DOWN, arcade.key.W, arcade.key.S]: self.player.change_y = 0
        if key in [arcade.key.LEFT, arcade.key.RIGHT, arcade.key.A, arcade.key.D]: self.player.change_x = 0


def main():
    game = GridGame(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()
