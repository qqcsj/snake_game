import pygame
import sys
import random
import math
from .score_utils import load_high_score
from .constant import SNAKE_SKINS
from .sound_manager import Sound


# <--- 修改部分开始 --->
# --- 1. 更新调色板，以匹配“中心黑，四周蓝”的效果 ---
COLOR_GRADIENT_CENTER = (0, 0, 0)  # 中心：纯黑
COLOR_GRADIENT_EDGE = (10, 20, 70)  # 边缘：科技蓝
COLOR_PARTICLE_BLUE = (0, 191, 255)
COLOR_PARTICLE_YELLOW = (255, 215, 0)
COLOR_HEXAGON_LINE = (255, 255, 255, 30)

# <--- 修改部分结束 --->


# --- 2. 核心元素类和辅助函数 (这部分代码保持不变) ---
class Particle:
    def __init__(self, x, y):
        self.anchor_pos = pygame.Vector2(x, y)
        self.pos = pygame.Vector2(x, y)
        self.angle1 = random.uniform(0, 2 * math.pi)
        self.angle2 = random.uniform(0, 2 * math.pi)
        self.speed1 = random.uniform(0.01, 0.03)
        self.speed2 = random.uniform(0.01, 0.03)
        self.radius1 = random.uniform(5, 15)
        self.radius2 = random.uniform(5, 15)
        self.color = random.choice([COLOR_PARTICLE_BLUE, COLOR_PARTICLE_YELLOW])
        self.radius = random.uniform(1, 2.5)

    def update(self):
        self.angle1 += self.speed1
        self.angle2 += self.speed2
        offset_x = math.cos(self.angle1) * self.radius1 + math.cos(self.angle2) * self.radius2
        offset_y = math.sin(self.angle1) * self.radius1 + math.sin(self.angle2) * self.radius2
        self.pos = self.anchor_pos + pygame.Vector2(offset_x, offset_y)

    def draw(self, surface, glow_image):
        size = int(self.radius * 6)
        scaled_glow = pygame.transform.scale(glow_image, (size, size))
        colored_glow = scaled_glow.copy()
        colored_glow.fill(self.color, special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(colored_glow, self.pos - pygame.Vector2(size / 2, size / 2), special_flags=pygame.BLEND_RGBA_ADD)


class MovingHexagon:
    def __init__(self, x, y, size, screen_w, screen_h):
        self.pos = pygame.Vector2(x, y)
        self.size = size
        self.angle = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-0.1, 0.1)
        self.vel = pygame.Vector2(random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5))
        self.screen_w, self.screen_h = screen_w, screen_h
        self.max_speed = 0.5
        self.drag = 0.995

    def update(self):
        random_force = pygame.Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
        random_force.scale_to_length(0.02)
        self.vel += random_force
        if self.vel.length() > self.max_speed:
            self.vel.scale_to_length(self.max_speed)
        self.vel *= self.drag
        self.pos += self.vel
        self.angle += self.rotation_speed

        if self.pos.x > self.screen_w + self.size: self.pos.x = -self.size
        if self.pos.x < -self.size: self.pos.x = self.screen_w + self.size
        if self.pos.y > self.screen_h + self.size: self.pos.y = -self.size
        if self.pos.y < -self.size: self.pos.y = self.screen_h + self.size

    def get_points(self):
        points = []
        for i in range(6):
            point_angle = math.radians(self.angle + i * 60)
            x = self.pos.x + self.size * math.cos(point_angle)
            y = self.pos.y + self.size * math.sin(point_angle)
            points.append((x, y))
        return points

    def draw(self, surface):
        points = self.get_points()
        if len(points) > 1:
            pygame.draw.lines(surface, COLOR_HEXAGON_LINE, True, points, 1)


def create_glow_surface(radius, color):
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(surf, color, (radius, radius), radius)
    return surf


def create_radial_gradient_background(width, height, center_color, edge_color):
    """创建从中心向四周扩散的径向渐变背景"""
    bg = pygame.Surface((width, height))
    center_x, center_y = width // 2, height // 2
    max_radius = int(math.sqrt(center_x ** 2 + center_y ** 2))
    for r in range(max_radius, 0, -1):
        progress = r / max_radius
        color = (
            int(edge_color[0] + (center_color[0] - edge_color[0]) * (1 - progress)),
            int(edge_color[1] + (center_color[1] - edge_color[1]) * (1 - progress)),
            int(edge_color[2] + (center_color[2] - edge_color[2]) * (1 - progress))
        )
        pygame.draw.circle(bg, color, (center_x, center_y), r)
    return bg


# --- 3. 全新的主函数 ---
def draw_end_screen(screen, screen_w, screen_h, sound_manager, final_score, settings):
    clock = pygame.time.Clock()

    # 调用背景生成函数时，交换中心色和边缘色的位置
    # 中心色传入 COLOR_GRADIENT_CENTER (黑色)
    # 边缘色传入 COLOR_GRADIENT_EDGE (蓝色)
    background_surface = create_radial_gradient_background(screen_w, screen_h, COLOR_GRADIENT_CENTER,
                                                           COLOR_GRADIENT_EDGE)

    # 初始化动态元素
    particles = [Particle(random.uniform(0, screen_w), random.uniform(0, screen_h)) for _ in range(300)]
    glow_image = create_glow_surface(32, (100, 100, 100))
    hexagons = [MovingHexagon(random.uniform(0, screen_w), random.uniform(0, screen_h),
                              random.uniform(50, 100), screen_w, screen_h) for _ in range(20)]

    # 字体和UI
    #调整并新增了多种字体以适应新UI
    font_title = pygame.font.SysFont("Simsun", 72, bold=True)
    font_option_title = pygame.font.SysFont("Simsun", 40, bold=True)
    font_option = pygame.font.SysFont("Simsun", 20, bold=True)
    font_score = pygame.font.SysFont("Simsun", 28)
    font_button = pygame.font.SysFont("Simsun", 32, bold=True)
    # <--- 【修改 1/4】新增：为弹出窗口增加字体 --->
    font_dialog_title = pygame.font.SysFont("Simsun", 28, bold=True)
    font_dialog_button = pygame.font.SysFont("Simsun", 22, bold=True)
    # <--- 【修改 1/4】结束 --->

    # --- 修改: 为800x800屏幕调整了按钮布局 ---
    btn_width, btn_height, btn_y_gap, btn_x_gap = 180, 45, 100, 20
    start_y = 270

    mode_buttons = {
        'simple': pygame.Rect(screen_w / 2 - btn_width * 1.5 - btn_x_gap, start_y, btn_width, btn_height),
        'ai': pygame.Rect(screen_w / 2 - btn_width * 0.5, start_y, btn_width, btn_height),
        'endless': pygame.Rect(screen_w / 2 + btn_width * 0.5 + btn_x_gap, start_y, btn_width, btn_height)
    }
    skin_buttons = {
        'default': pygame.Rect(screen_w / 2 - btn_width * 1.5 - btn_x_gap, start_y + btn_y_gap, btn_width, btn_height),
        'fire': pygame.Rect(screen_w / 2 - btn_width * 0.5, start_y + btn_y_gap, btn_width, btn_height),
        'ice': pygame.Rect(screen_w / 2 + btn_width * 0.5 + btn_x_gap, start_y + btn_y_gap, btn_width, btn_height)
    }
    logo_buttons = {
        'cloud': pygame.Rect(screen_w / 2 - btn_width * 1.5 - btn_x_gap, start_y + 2 * btn_y_gap, btn_width,
                             btn_height),
        'aurora': pygame.Rect(screen_w / 2 - btn_width * 0.5, start_y + 2 * btn_y_gap, btn_width, btn_height),
        'whale': pygame.Rect(screen_w / 2 + btn_width * 0.5 + btn_x_gap, start_y + 2 * btn_y_gap, btn_width, btn_height)
    }

    # 新增背景颜色按钮的定义
    bgcolor_buttons = {
        'grey': pygame.Rect(screen_w / 2 - btn_width * 1.5 - btn_x_gap, start_y + 3 * btn_y_gap, btn_width, btn_height),
        'green': pygame.Rect(screen_w / 2 - btn_width * 0.5, start_y + 3 * btn_y_gap, btn_width, btn_height),
        'yellow': pygame.Rect(screen_w / 2 + btn_width * 0.5 + btn_x_gap, start_y + 3 * btn_y_gap, btn_width,
                              btn_height)
    }
    back_button = pygame.Rect(screen_w // 2 - 180, 710, 360, 60)

    # <--- 【修改 2/4】新增：定义退出确认窗口所需的状态和UI元素 --->
    show_exit_dialog = False  # 用于控制弹窗是否显示的标志
    dialog_rect = pygame.Rect(screen_w // 2 - 200, screen_h // 2 - 100, 400, 200)  # 弹窗主体
    confirm_button_rect = pygame.Rect(dialog_rect.centerx - 125, dialog_rect.bottom - 70, 100, 40)  # 确定按钮
    cancel_button_rect = pygame.Rect(dialog_rect.centerx + 25, dialog_rect.bottom - 70, 100, 40)  # 取消按钮
    # <--- 【修改 2/4】结束 --->


    while True:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            # 步骤A: 捕获窗口关闭事件(点击'X')，不再直接退出，而是设置标志位
            if event.type == pygame.QUIT:
                show_exit_dialog = True
                continue  # 立刻进入下一轮循环，以便绘制弹窗，不再处理本轮后续事件

            # 步骤B: 如果弹窗已显示，则只处理弹窗内的事件
            if show_exit_dialog:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # 点击“确定”按钮，则退出游戏
                    if confirm_button_rect.collidepoint(mouse_pos):
                        pygame.quit()
                        sys.exit()
                    # 点击“取消”按钮，则关闭弹窗
                    if cancel_button_rect.collidepoint(mouse_pos):
                        show_exit_dialog = False
                continue  # 关键！阻止事件继续传递到下层的主界面按钮

            ## --- 修改标记：在这里增加对键盘ENTER键的监听 --- ##
            # 步骤C: 主界面事件处理 (仅在弹窗不显示时执行)
            # 如果事件是“键盘按下”
            if event.type == pygame.KEYDOWN:
                # 并且按下的键是“回车键”（在Pygame中叫K_RETURN）
                if event.key == pygame.K_RETURN:
                    # 就执行和点击按钮完全一样的操作：返回信号和设置，以开始新游戏
                    return "back_to_start", settings

            # 处理对新功能按钮的鼠标点击事件 --- ##
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # 遍历模式按钮，检查是否被点击，如果被点击则更新settings对象
                for mode, rect in mode_buttons.items():
                    if rect.collidepoint(mouse_pos): settings.game_mode = mode
                # 遍历皮肤按钮
                for skin, rect in skin_buttons.items():
                    if rect.collidepoint(mouse_pos): settings.snake_skin = skin
                # 遍历Logo按钮
                for logo, rect in logo_buttons.items():
                    if rect.collidepoint(mouse_pos): settings.logo_style = logo
                #增加对背景颜色按钮的点击事件处理
                for color, rect in bgcolor_buttons.items():
                    if rect.collidepoint(mouse_pos): settings.background_color = color
                # 检查最下方的“开始游戏”按钮是否被点击
                if back_button.collidepoint(mouse_pos):
                    # 如果是，则退出结束界面，并返回更新后的settings
                    return "back_to_start", settings

        # 更新
        for p in particles: p.update()
        for h in hexagons: h.update()

        # 1. 绘制新的反向渐变背景
        screen.blit(background_surface, (0, 0))

        # 2. 绘制蓝黄色晕染小分子
        particle_surface = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        for p in particles:
            p.draw(particle_surface, glow_image)
        screen.blit(particle_surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

        # 3. 绘制动态相交六边形
        hex_surface = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        for h in hexagons:
            h.draw(hex_surface)
        screen.blit(hex_surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

        # 4. 绘制UI
        # --- 修改: 为800x800调整了标题和分数的位置 ---
        title_surf = font_title.render("游戏结束", True, (255, 215, 0))
        screen.blit(title_surf, title_surf.get_rect(center=(screen_w // 2, 80)))
        score_text = f"最终分数: {final_score}"
        score_surf = font_score.render(score_text, True, (255, 255, 255))
        screen.blit(score_surf, score_surf.get_rect(center=(screen_w // 2, 150)))
        high_score_text = f"当前最高: {load_high_score()}"
        high_score_surf = font_score.render(high_score_text, True, (255, 215, 0))
        screen.blit(high_score_surf, high_score_surf.get_rect(center=(screen_w // 2, 190)))

        # 绘制所有新功能选项按钮的辅助函数和调用
        def draw_options(title, buttons, current_selection, y_pos):
            # 绘制选项标题，如“选择模式”
            title_surf = font_option_title.render(title, True, (255, 255, 255))
            screen.blit(title_surf, title_surf.get_rect(center=(screen_w / 2, y_pos - 31)))
            for key, rect in buttons.items():
                is_selected = (key == current_selection)
                color = (255, 215, 0) if is_selected else (0, 191, 255)
                pygame.draw.rect(screen, (*color, 30), rect, border_radius=8)
                pygame.draw.rect(screen, color, rect, 2, border_radius=8)

                ## --- 修改：中文化所有按钮文字 --- ##
                display_text = {
                    'simple': '简单模式', 'ai': '人机对战', 'endless': '无尽模式',
                    'cloud': '云朵Logo', 'aurora': '光晕Logo', 'whale': '鲸鱼Logo',
                    'grey': '灰色背景', 'green': '绿色背景', 'yellow': '黄色背景'
                }
                # 如果是皮肤，则从常量中获取中文名，否则从上面的字典中获取
                text_to_show = SNAKE_SKINS[key]['name'] if title == "贪吃蛇形态" else display_text.get(key, key)
                ## --- 结束修改 --- ##

                text_surf = font_option.render(text_to_show, True, (255, 255, 255))
                screen.blit(text_surf, text_surf.get_rect(center=rect.center))

        # --- 修改: 为绘制选项调整了Y坐标 ---
        draw_options("选择模式", mode_buttons, settings.game_mode, start_y)
        draw_options("贪吃蛇形态", skin_buttons, settings.snake_skin, start_y + btn_y_gap)
        draw_options("LOGO样式", logo_buttons, settings.logo_style, start_y + 2 * btn_y_gap)
        #调用绘制函数来显示新的背景颜色选项
        draw_options("背景主题", bgcolor_buttons, settings.background_color, start_y + 3 * btn_y_gap)

        # 绘制主按钮
        button_color = (255, 215, 0) if back_button.collidepoint(mouse_pos) else (0, 191, 255)
        pygame.draw.rect(screen, (*button_color, 20), back_button, border_radius=8)
        pygame.draw.rect(screen, button_color, back_button, 2, border_radius=8)
        button_text_surf = font_button.render("开始新游戏(ENTER键）", True, (255, 255, 255))
        screen.blit(button_text_surf, button_text_surf.get_rect(center=back_button.center))

        # <--- 【修改 4/4】新增：在主循环末尾，根据标志位绘制退出确认窗口 --->
        if show_exit_dialog:
            # 1. 绘制半透明黑色遮罩，让背景变暗
            overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))  # 最后一个值180是透明度
            screen.blit(overlay, (0, 0))

            # 2. 绘制对话框背景
            pygame.draw.rect(screen, COLOR_GRADIENT_EDGE, dialog_rect, border_radius=15)
            pygame.draw.rect(screen, COLOR_PARTICLE_BLUE, dialog_rect, 2, border_radius=15)

            # 3. 绘制对话框文字
            dialog_text_surf = font_dialog_title.render("你确定要退出贪吃蛇吗？", True, (255, 255, 255))
            screen.blit(dialog_text_surf, dialog_text_surf.get_rect(center=(dialog_rect.centerx, dialog_rect.top + 60)))

            # 4. 绘制"确定"按钮
            confirm_color = (255, 215, 0) if confirm_button_rect.collidepoint(mouse_pos) else (0, 191, 255)
            pygame.draw.rect(screen, (*confirm_color, 30), confirm_button_rect, border_radius=8)
            pygame.draw.rect(screen, confirm_color, confirm_button_rect, 2, border_radius=8)
            confirm_text_surf = font_dialog_button.render("确定", True, (255, 255, 255))
            screen.blit(confirm_text_surf, confirm_text_surf.get_rect(center=confirm_button_rect.center))

            # 5. 绘制"取消"按钮
            cancel_color = (255, 215, 0) if cancel_button_rect.collidepoint(mouse_pos) else (0, 191, 255)
            pygame.draw.rect(screen, (*cancel_color, 30), cancel_button_rect, border_radius=8)
            pygame.draw.rect(screen, cancel_color, cancel_button_rect, 2, border_radius=8)
            cancel_text_surf = font_dialog_button.render("取消", True, (255, 255, 255))
            screen.blit(cancel_text_surf, cancel_text_surf.get_rect(center=cancel_button_rect.center))
        # <--- 【修改 4/4】结束 --->

        pygame.display.update()
        clock.tick(60)