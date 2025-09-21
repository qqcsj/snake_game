import pygame
import random
import math


class WhaleLogo:
    def __init__(self, screen_width, screen_height, name="", student_id=""):
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.width = 280
        self.height = 100
        self.speed = pygame.Vector2(1.2, 0.6)

        self.whale_surface = pygame.Surface((self.width + 120, self.height + 100), pygame.SRCALPHA)
        self.rect = self.whale_surface.get_rect()
        self.time = 0

        self.color_body = (25, 80, 180)
        self.color_belly = (110, 180, 230)
        self.color_highlight = (160, 210, 255)
        self.color_pleats = (90, 160, 220)

        # 环绕鲸鱼的泡泡
        self.bubbles = []
        self.palette_bubbles = [(173, 216, 230), (135, 206, 250), (224, 255, 255)]
        for _ in range(30):
            self.bubbles.append({
                'orbit_radius': random.uniform(80, 180), 'angle': random.uniform(0, 2 * math.pi),
                'speed': random.uniform(0.01, 0.02) * random.choice([-1, 1]), 'radius': random.uniform(1, 6),
                'color': random.choice(self.palette_bubbles), 'alpha_phase': random.uniform(0, 2 * math.pi)
            })

        ##########################################################################
        ## --- 修改点 1：新增鲸鱼后方追踪泡泡的列表和颜色 --- ##
        ##########################################################################
        self.trail_bubbles = []
        # 新增一个更深一些的蓝色泡泡调色板，以示区别和层次感
        self.palette_trail_bubbles = [(90, 160, 220), (120, 190, 240), (70, 130, 190)]
        ##########################################################################

        self.font = pygame.font.SysFont("Simsun", 16, bold=True)
        self.name_surf = self.font.render(f"姓名: {name}", True, (255, 255, 255))
        self.id_surf = self.font.render(f"学号: {student_id}", True, (255, 255, 255))

        self.pos = pygame.Vector2(0, 0)
        self.reset()

    def reset(self):
        self.pos = pygame.Vector2(-self.width - 50, -self.height - 50)
        self.rect.topleft = self.pos
        self.trail_bubbles.clear()  # 重置时清空追踪泡泡

    def update(self):
        self.pos += self.speed
        self.pos.y += math.sin(self.time * 0.03) * 0.5
        self.rect.topleft = round(self.pos.x), round(self.pos.y)
        self.time += 1

        # 更新环绕泡泡
        for bubble in self.bubbles:
            bubble['angle'] += bubble['speed']
            bubble['alpha_phase'] += 0.05

        ##########################################################################
        ## --- 修改点 2：更新和生成鲸鱼后方追踪泡泡 --- ##
        ##########################################################################
        # 每隔一段时间生成新的追踪泡泡
        if self.time % 10 == 0:
            # 泡泡从鲸鱼尾部附近产生
            tail_x = self.rect.centerx - self.width * 0.5 * math.cos(math.radians(-45)) + random.uniform(-10, 10)
            tail_y = self.rect.centery + self.height * 0.5 * math.sin(math.radians(-45)) + random.uniform(-10, 10)
            self.trail_bubbles.append({
                'pos': pygame.Vector2(tail_x, tail_y),
                'radius': random.uniform(2, 8),
                'color': random.choice(self.palette_trail_bubbles),
                'alpha': 200,
                'speed': pygame.Vector2(random.uniform(-0.5, 0.5), random.uniform(-1, -0.5)),  # 向上飘
                'life': 120  # 泡泡生命周期
            })

        # 更新追踪泡泡的位置和透明度
        for bubble in self.trail_bubbles:
            bubble['pos'] += bubble['speed']
            bubble['alpha'] = max(0, bubble['alpha'] - 2)  # 逐渐变淡
            bubble['radius'] = max(0.5, bubble['radius'] - 0.05)  # 逐渐变小
            bubble['life'] -= 1

        # 移除生命周期结束的泡泡
        self.trail_bubbles = [b for b in self.trail_bubbles if b['life'] > 0 and b['alpha'] > 0 and b['radius'] > 0]
        ##########################################################################

        if self.rect.left > self.screen_width + 50 or self.rect.top > self.screen_height + 50:
            self.reset()

    def _draw_whale_body(self, surface, rect, time):
        center_x, center_y = rect.center
        width, height = rect.width, rect.height

        mouth_open_factor = (math.sin(time * 0.07) + 1) / 2

        points_top, points_bottom = [], []
        num_segments = 40
        for i in range(num_segments + 1):
            angle = (i / num_segments) * math.pi
            dx = (width / 2) * math.cos(angle)

            dy_top = -(height / 2.0) * math.sin(angle) ** 0.8
            base_dy_bottom = (height / 1.7) * math.sin(angle) ** 0.9

            jaw_open_offset = 0
            if i > num_segments * 0.6:
                open_progress = (i - num_segments * 0.6) / (num_segments * 0.4)
                jaw_open_offset = mouth_open_factor * 12 * math.sin(open_progress * math.pi / 2)

            dy_bottom = base_dy_bottom + jaw_open_offset

            points_top.append((center_x + dx, center_y + dy_top))
            points_bottom.append((center_x + dx, center_y + dy_bottom))

        full_body_points = points_top + points_bottom[::-1]

        pygame.draw.polygon(surface, self.color_body, full_body_points)
        temp_layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)

        highlight_points = []
        for pt in points_top: highlight_points.append((pt[0], pt[1] + height * 0.2))
        for pt in points_bottom[::-1]: highlight_points.append((pt[0], pt[1] - height * 0.3))
        pygame.draw.polygon(temp_layer, (*self.color_highlight, 80), highlight_points)

        belly_points = [(p[0], p[1] + height * 0.25) for p in points_top] + points_bottom[::-1]
        pygame.draw.polygon(temp_layer, (*self.color_belly, 120), belly_points)

        surface.blit(temp_layer, (0, 0))

        for i in range(8):
            pleat_points = []
            y_offset = height * 0.22 + i * 5
            for j in range(int(num_segments * 0.6), int(num_segments * 0.95)):
                angle = (j / num_segments) * math.pi
                dx = (width / 2) * math.cos(angle)

                open_progress = (j - num_segments * 0.6) / (num_segments * 0.4)
                jaw_open_offset = mouth_open_factor * 12 * math.sin(open_progress * math.pi / 2)

                dy = (y_offset * math.sin(angle) ** 0.9) + jaw_open_offset
                pleat_points.append((center_x + dx, center_y + dy))
            if len(pleat_points) > 1:
                pygame.draw.aalines(surface, (*self.color_pleats, 100), False, pleat_points)

        fin_ratio = 0.3
        fin_angle = fin_ratio * math.pi
        fin_base_x = center_x + (width / 2) * math.cos(fin_angle)
        fin_base_y = center_y - (height / 2.0) * math.sin(fin_angle) ** 0.8
        dorsal_fin_points = [(fin_base_x + 5, fin_base_y), (fin_base_x - 5, fin_base_y - 12),
                             (fin_base_x - 15, fin_base_y)]
        pygame.draw.polygon(surface, self.color_body, dorsal_fin_points)

    def draw(self, screen):
        # 绘制环绕鲸鱼的泡泡
        whale_center = pygame.Vector2(self.rect.center)
        for bubble in self.bubbles:
            pos_x = whale_center.x + bubble['orbit_radius'] * math.cos(bubble['angle'])
            pos_y = whale_center.y + bubble['orbit_radius'] * math.sin(bubble['angle'])
            alpha = 100 + math.sin(bubble['alpha_phase']) * 50
            pygame.draw.circle(screen, (*bubble['color'], alpha), (int(pos_x), int(pos_y)), bubble['radius'])

        ##########################################################################
        ## --- 修改点 3：绘制鲸鱼后方追踪泡泡 --- ##
        ##########################################################################
        for bubble in self.trail_bubbles:
            if bubble['alpha'] > 0 and bubble['radius'] > 0:
                pygame.draw.circle(screen, (*bubble['color'], int(bubble['alpha'])),
                                   (int(bubble['pos'].x), int(bubble['pos'].y)), int(bubble['radius']))
        ##########################################################################

        self.whale_surface.fill((0, 0, 0, 0))
        canvas_center = pygame.Vector2(self.whale_surface.get_width() / 2, self.whale_surface.get_height() / 2)

        tail_sway = math.sin(self.time * 0.12) * 25
        fin_flap = math.sin(self.time * 0.25) * 8
        body_undulation = math.sin(self.time * 0.08) * 6

        animated_canvas_center = canvas_center + pygame.Vector2(0, body_undulation)

        body_rect = pygame.Rect(0, 0, self.width, self.height)
        body_rect.center = animated_canvas_center

        tail_base_x = body_rect.left + 30
        tail_base_y = body_rect.centery
        fin_color = self.color_body
        fin_left = [(tail_base_x, tail_base_y), (tail_base_x - 60, tail_base_y - 30 + tail_sway),
                    (tail_base_x - 55, tail_base_y)]
        pygame.draw.polygon(self.whale_surface, fin_color, fin_left)
        fin_right = [(tail_base_x, tail_base_y), (tail_base_x - 60, tail_base_y + 30 + tail_sway),
                     (tail_base_x - 55, tail_base_y)]
        pygame.draw.polygon(self.whale_surface, fin_color, fin_right)

        self._draw_whale_body(self.whale_surface, body_rect, self.time)

        fin_points = [(body_rect.centerx - 5, body_rect.centery + 10),
                      (body_rect.centerx + 30, body_rect.centery + 35 + fin_flap),
                      (body_rect.centerx + 25, body_rect.centery + 10)]
        pygame.draw.polygon(self.whale_surface, self.color_body, fin_points)

        eye_pos = (body_rect.right - 55, body_rect.centery - 18)
        if self.time % 120 < 8:
            pygame.draw.line(self.whale_surface, (0, 0, 0), (eye_pos[0] - 4, eye_pos[1]), (eye_pos[0] + 4, eye_pos[1]),
                             2)
        else:
            pygame.draw.circle(self.whale_surface, (0, 0, 0), eye_pos, 4)

        final_angle = -45
        rotated_whale_surf = pygame.transform.rotate(self.whale_surface, final_angle)
        rotated_rect = rotated_whale_surf.get_rect(center=self.rect.center)
        screen.blit(rotated_whale_surf, rotated_rect)

        name_pos = (self.rect.centerx - 50, self.rect.centery - 50)
        id_pos = (self.rect.centerx - 50, self.rect.centery - 30)
        screen.blit(self.name_surf, self.name_surf.get_rect(center=name_pos))
        screen.blit(self.id_surf, self.id_surf.get_rect(center=id_pos))