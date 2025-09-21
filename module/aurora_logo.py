import pygame
import random
import math


class AuroraLogo:
    def __init__(self, screen_width, y_pos, speed=1.5):
        self.screen_width = screen_width
        self.y_pos = y_pos
        self.speed = speed
        self.width = 400
        self.height = 180
        self.center_x = 0
        self.reset()

        self.info_font = pygame.font.SysFont("Simsun", 22, bold=True)

        ##########################################################################
        ## --- 修改点 1：将姓名和学号的颜色改为黑色 --- ##
        ##########################################################################
        self.name_surf = self.info_font.render("姓名: 薛琦", True, (0, 0, 0))  # 黑色
        self.id_surf = self.info_font.render("学号: 0241122033", True, (0, 0, 0))  # 黑色
        ##########################################################################

        self.wisps = []  # 主要的“能量云”
        self.rings = []  # 环绕的“星环”
        self.time = 0

        ##########################################################################
        ## --- 修改点 2：加深主能量云的颜色 --- ##
        ##########################################################################
        # 为主能量云和环绕粒子定义不同亮度的调色板
        self.main_palette = [(0, 128, 255), (220, 20, 60)]  # 更深的蓝色 (DodgerBlue), 更深的红色 (Crimson)
        self.dark_palette = [(0, 100, 200), (180, 50, 90)]  # 深蓝, 深红 (保持不变)
        ##########################################################################

        for i in range(10):  # 创建10个主要的能量云
            self.wisps.append({
                'rel_pos': pygame.Vector2(random.uniform(-self.width / 2.5, self.width / 2.5),
                                          random.uniform(-self.height / 2.5, self.height / 2.5)),
                'base_radius': random.uniform(8, 15),
                'vel': pygame.Vector2(random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3)),
                'pulse_time': random.uniform(0, 2 * math.pi),
                'breath_time': random.uniform(0, 2 * math.pi),
                'color': random.choice(self.main_palette)
            })

        self.rings.append(self.create_ring(60, 80, 0.006, 40))
        self.rings.append(self.create_ring(100, 120, -0.004, 60))

        self.glow_cache = {}

    def create_aurora_glow(self, radius, color):
        """
        最终版 - 动态创建一个无分层的、中心明亮的柔和光晕 Surface
        """
        key = (int(radius), color)
        if key in self.glow_cache:
            return self.glow_cache[key]

        if radius < 2: radius = 2
        diameter = int(radius * 2)
        glow_surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)

        # 从中心向外绘制，alpha值由高到低平滑衰减
        for i in range(int(radius), 0, -1):
            # 使用指数衰减函数，模拟真实光照的衰减效果
            alpha = int(255 * math.exp(- (i / (radius * 0.5)) ** 2))
            if alpha < 1: continue

            pygame.draw.circle(glow_surface, (*color, alpha), (radius, radius), i)

        self.glow_cache[key] = glow_surface
        return glow_surface

    def create_ring(self, min_rad, max_rad, speed, num_particles):
        ring = {'angle': 0, 'speed': speed, 'particles': []}
        for _ in range(num_particles):
            ring['particles'].append({
                'angle_offset': random.uniform(0, 2 * math.pi),
                'radius': random.uniform(min_rad, max_rad),
                'color': random.choice(self.dark_palette),
                'size': random.uniform(2, 4)
            })
        return ring

    def reset(self):
        self.center_x = -self.width / 2

    def update(self):
        self.time += 1
        self.center_x += self.speed
        if self.center_x - self.width > self.screen_width: self.reset()

        for wisp in self.wisps:
            wisp['rel_pos'] += wisp['vel']
            if not (-self.width / 2 < wisp['rel_pos'].x < self.width / 2): wisp['vel'].x *= -1
            if not (-self.height / 2 < wisp['rel_pos'].y < self.height / 2): wisp['vel'].y *= -1
            wisp['pulse_time'] += 0.08
            wisp['breath_time'] += 0.01

        for ring in self.rings:
            ring['angle'] += ring['speed']

        if self.time % 300 == 0:
            self.glow_cache.clear()

    def draw(self, screen):
        current_center = pygame.Vector2(self.center_x, self.y_pos)

        # --- 绘制银河粒子环 ---
        for ring in self.rings:
            for p in ring['particles']:
                angle = ring['angle'] + p['angle_offset']
                pos_x = current_center.x + p['radius'] * math.cos(angle)
                pos_y = current_center.y + p['radius'] * math.sin(angle) * 0.6
                pos = (pos_x, pos_y)

                glow_img = self.create_aurora_glow(p['size'] * 1.5, p['color'])
                screen.blit(glow_img, glow_img.get_rect(center=pos), special_flags=pygame.BLEND_RGBA_ADD)

        # --- 绘制主要的能量云 ---
        for wisp in self.wisps:
            pos = current_center + wisp['rel_pos']
            breath_radius = wisp['base_radius'] + math.sin(wisp['breath_time']) * 3
            pulse_radius = breath_radius + math.sin(wisp['pulse_time']) * 1.5
            color = wisp['color']

            glow_img = self.create_aurora_glow(pulse_radius * 2.5, color)
            screen.blit(glow_img, glow_img.get_rect(center=pos), special_flags=pygame.BLEND_RGBA_ADD)

        # --- 绘制固定的姓名和学号 ---
        name_pos = (current_center.x, current_center.y - 15)
        id_pos = (current_center.x, current_center.y + 15)
        screen.blit(self.name_surf, self.name_surf.get_rect(center=name_pos))
        screen.blit(self.id_surf, self.id_surf.get_rect(center=id_pos))