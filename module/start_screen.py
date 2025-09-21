import pygame
import sys
import random

# 科技感配色体系（蓝黄主色调）
TECH_BG = (8, 12, 28)  # 深空黑底
MOLECULE_BLUE = (0, 191, 255)  # 分子蓝色
MOLECULE_YELLOW = (255, 215, 0)  # 分子黄色
GRID_COLOR = (0, 120, 200, 40)  # 透明蓝网格
PARTICLE_BLUE = (0, 170, 255, 180)  # 蓝色粒子
PARTICLE_YELLOW = (255, 200, 0, 180)  # 黄色粒子
TITLE_GRADIENT_START = (0, 220, 255)  # 标题渐变起点
TITLE_GRADIENT_END = (255, 230, 0)  # 标题渐变终点
BUTTON_BG = (0, 150, 220, 60)  # 按钮背景
BUTTON_HOVER_BG = (255, 200, 0, 70)  # 按钮hover效果


class Molecule:
    """蓝黄分子交织核心类"""

    def __init__(self, screen_w, screen_h, color):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.x = random.randint(50, screen_w - 50)
        self.y = random.randint(50, screen_h - 50)
        self.radius = random.randint(3, 8)
        self.color = color
        self.speed_x = random.choice([-1, 1]) * random.uniform(0.2, 0.5)
        self.speed_y = random.choice([-1, 1]) * random.uniform(0.2, 0.5)
        self.scale_dir = 1  # 缩放方向
        self.scale_speed = random.uniform(0.01, 0.03)
        self.base_radius = self.radius

    def update(self):
        """更新分子位置和缩放状态"""
        # 边界反弹
        if self.x - self.radius <= 0 or self.x + self.radius >= self.screen_w:
            self.speed_x *= -1
        if self.y - self.radius <= 0 or self.y + self.radius >= self.screen_h:
            self.speed_y *= -1

        self.x += self.speed_x
        self.y += self.speed_y

        # 呼吸缩放效果
        self.radius += self.scale_dir * self.scale_speed
        if self.radius >= self.base_radius * 1.5:
            self.scale_dir = -1
        elif self.radius <= self.base_radius * 0.7:
            self.scale_dir = 1

    def draw(self, screen, other_molecules):
        """绘制分子及连接线条"""
        # 外发光效果
        glow_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (*self.color[:3], 30), (self.radius * 2, self.radius * 2), self.radius * 2)
        screen.blit(glow_surface, (self.x - self.radius * 2, self.y - self.radius * 2))

        # 分子核心
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.radius))

        # 与其他分子的连接线
        for mol in other_molecules:
            distance = ((self.x - mol.x) ** 2 + (self.y - mol.y) ** 2) ** 0.5
            if distance < 120:
                alpha = int(100 - (distance / 120) * 80)
                line_color = (
                    (self.color[0] + mol.color[0]) // 2,
                    (self.color[1] + mol.color[1]) // 2,
                    (self.color[2] + mol.color[2]) // 2,
                    alpha
                )
                pygame.draw.line(screen, line_color, (int(self.x), int(self.y)), (int(mol.x), int(mol.y)), 1)


class ParticleStream:
    """流向中心的粒子流效果"""

    def __init__(self, screen_w, screen_h, color):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.color = color
        self.particles = self._generate_particles()

    def _generate_particles(self):
        """生成从边缘流向中心的粒子"""
        particles = []
        for _ in range(15):
            edge = random.choice(["top", "bottom", "left", "right"])
            if edge == "top":
                x = random.randint(0, self.screen_w)
                y = -10
            elif edge == "bottom":
                x = random.randint(0, self.screen_w)
                y = self.screen_h + 10
            elif edge == "left":
                x = -10
                y = random.randint(0, self.screen_h)
            else:
                x = self.screen_w + 10
                y = random.randint(0, self.screen_h)

            # 计算流向中心的方向
            dir_x = (self.screen_w // 2 - x) / 100
            dir_y = (self.screen_h // 2 - y) / 100

            particles.append({
                "x": x, "y": y,
                "dir_x": dir_x, "dir_y": dir_y,
                "length": random.randint(3, 8),
                "speed": random.uniform(1.5, 3),
                "life": random.randint(60, 120)
            })
        return particles

    def update(self):
        """更新粒子状态"""
        for particle in self.particles[:]:
            particle["x"] += particle["dir_x"] * particle["speed"]
            particle["y"] += particle["dir_y"] * particle["speed"]
            particle["life"] -= 1
            if particle["life"] <= 0:
                self.particles.remove(particle)

        if len(self.particles) < 10:
            self.particles.extend(self._generate_particles()[:5])

    def draw(self, screen):
        """绘制粒子流"""
        for particle in self.particles:
            alpha = int((particle["life"] / 120) * 150)
            if alpha <= 0:
                continue

            end_x = particle["x"] + particle["dir_x"] * particle["length"]
            end_y = particle["y"] + particle["dir_y"] * particle["length"]

            pygame.draw.line(
                screen,
                (*self.color[:3], alpha),
                (int(particle["x"]), int(particle["y"])),
                (int(end_x), int(end_y)),
                2
            )


class GradientText:
    """绘制渐变文字的工具类"""

    @staticmethod
    def draw_gradient_text(screen, text, font, pos, start_color, end_color):
        """绘制水平渐变文字"""
        text_surf = font.render(text, True, (120, 120, 120))
        text_rect = text_surf.get_rect(topleft=pos)
        gradient_surf = pygame.Surface(text_rect.size, pygame.SRCALPHA)

        for x in range(text_rect.width):
            ratio = x / text_rect.width
            r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
            g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
            b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
            pygame.draw.line(gradient_surf, (r, g, b), (x, 0), (x, text_rect.height), 1)

        gradient_surf.blit(text_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(gradient_surf, text_rect)
        return text_rect


def draw_start_screen(screen, screen_w, screen_h, sound_manager):
    """开始界面主逻辑"""
    pygame.mixer.music.set_volume(0.4)
    clock = pygame.time.Clock()

    # 初始化分子和粒子流
    blue_molecules = [Molecule(screen_w, screen_h, MOLECULE_BLUE) for _ in range(15)]
    yellow_molecules = [Molecule(screen_w, screen_h, MOLECULE_YELLOW) for _ in range(15)]
    all_molecules = blue_molecules + yellow_molecules

    blue_particle_stream = ParticleStream(screen_w, screen_h, PARTICLE_BLUE)
    yellow_particle_stream = ParticleStream(screen_w, screen_h, PARTICLE_YELLOW)

    # 字体设置
    title_font = pygame.font.SysFont("Simsun", 60, bold=True)
    button_font = pygame.font.SysFont("Simsun", 32, bold=True)
    tip_font = pygame.font.SysFont("Simsun", 18)

    # 开始按钮
    start_button_rect = pygame.Rect(
        screen_w // 2 - 200,
        screen_h // 2 + 40,
        300,
        60
    )
    button_text = "开始游戏（按ENTER）"
    tip_text = "方向键控制蛇移动 | Backspace在游戏中退出"

    while True:
        mouse_pos = pygame.mouse.get_pos()
        mouse_hover_button = start_button_rect.collidepoint(mouse_pos)

        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                pygame.mixer.quit()
                sys.exit()
            # 仅响应Enter键开始游戏
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                sound_manager.play_sound("start_game")
                pygame.mixer.music.set_volume(0.6)
                return "enter_game"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and mouse_hover_button:
                sound_manager.play_sound("start_game")
                pygame.mixer.music.set_volume(0.6)
                return "enter_game"

        # 绘制背景
        screen.fill(TECH_BG)

        # 绘制网格
        grid_spacing = 35
        for x in range(0, screen_w, grid_spacing):
            pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, screen_h), 1)
        for y in range(0, screen_h, grid_spacing):
            pygame.draw.line(screen, GRID_COLOR, (0, y), (screen_w, y), 1)

        # 绘制粒子流
        blue_particle_stream.update()
        blue_particle_stream.draw(screen)
        yellow_particle_stream.update()
        yellow_particle_stream.draw(screen)

        # 绘制分子
        for mol in blue_molecules:
            mol.update()
            mol.draw(screen, all_molecules)
        for mol in yellow_molecules:
            mol.update()
            mol.draw(screen, all_molecules)

        # 绘制标题
        title_text = "欢迎来到我的贪吃蛇"
        # shadow_font = pygame.font.SysFont("Simsun", 60, bold=True)
        # shadow_surf = shadow_font.render(title_text, True, (120, 120, 120))
        # screen.blit(shadow_surf, (screen_w // 2 - 180 + 3, screen_h // 2 - 120 + 3))

        GradientText.draw_gradient_text(
            screen, title_text, title_font,
            (screen_w // 2 - 260, screen_h // 2 - 120),
            TITLE_GRADIENT_START, TITLE_GRADIENT_END
        )

        # 绘制按钮
        button_bg_color = BUTTON_HOVER_BG if mouse_hover_button else BUTTON_BG
        pygame.draw.rect(screen, button_bg_color, start_button_rect, border_radius=8)
        border_color = MOLECULE_YELLOW if mouse_hover_button else MOLECULE_BLUE
        pygame.draw.rect(screen, border_color, start_button_rect, width=3, border_radius=8)

        button_text_surf = button_font.render(button_text, True, (255, 255, 255))
        button_text_rect = button_text_surf.get_rect(center=start_button_rect.center)
        screen.blit(button_text_surf, button_text_rect)

        # 绘制提示文字
        tip_surf = tip_font.render(tip_text, True, (150, 180, 220))
        tip_rect = tip_surf.get_rect(center=(screen_w // 2, screen_h - 30))
        screen.blit(tip_surf, tip_rect)

        # 播放背景音乐
        if not pygame.mixer.music.get_busy():
            sound_manager.resume_background_music()

        pygame.display.update()
        clock.tick(60)

