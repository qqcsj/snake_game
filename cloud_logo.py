import pygame

class CloudLogo:
    def __init__(self,screen_width):
        # 云朵Logo位置 - 初始化在右侧外
        self.cloud_x = screen_width + 50  # 从屏幕右侧开始
        self.cloud_y = 50
        # 云朵移动速度
        self.cloud_speed = 0.5  # 每帧移动0.5像素
        self.screen_width=screen_width

    def update_position(self):
        """更新云朵位置，移出屏幕后重置"""
        self.cloud_x -= self.cloud_speed
        if self.cloud_x < -200:  # 完全移出屏幕左侧后重置
            self.cloud_x = self.screen_width + 50


    # 绘制云朵logo函数
    def draw_cloud_logo(self,screen):
        #增加向左偏移量
        offset_x=100
        # 1.先画背景框，添加一个简单的装饰框，浅粉色
        padding = 26# 背景框范围
        # 临时画文字，云朵内部的灰色文字
        game_text_rect = self.show_text(screen, (self.cloud_x - 50-offset_x, self.cloud_y + 10), "My Snake Game", (100, 100, 100), False, 20)
        # 姓名和学号信息（黑色）
        name_rect = self.show_text(screen, (self.cloud_x - 30-offset_x, self.cloud_y + 50), "姓名: 薛琦", (0, 0, 0), False, 18)
        id_rect = self.show_text(screen, (self.cloud_x - 30-offset_x, self.cloud_y  + 80), "学号: 0241122033", (0, 0, 0), False, 18)
        min_x = min(self.cloud_x - 70-offset_x, game_text_rect.left, name_rect.left,id_rect.left) - padding
        max_x = max(self.cloud_x + 80-offset_x, game_text_rect.right,name_rect.right, id_rect.right) + padding
        min_y = min(self.cloud_y - 40, game_text_rect.top) - padding
        max_y = max(self.cloud_y  + 100, id_rect.bottom) + padding
        # 绘制圆角矩形背景
        pygame.draw.rect(screen, (255, 220, 225), (min_x, min_y, max_x - min_x, max_y - min_y), border_radius=15)
        pygame.draw.rect(screen, (250, 180, 190), (min_x, min_y, max_x - min_x, max_y - min_y), 2, border_radius=15)
        # 2.重新绘制文字以确保在顶层
        self.show_text(screen, (self.cloud_x - 20-offset_x, self.cloud_y  + 10), "My Snake Game", (100, 100, 100), False, 20)
        self.show_text(screen, (self.cloud_x - 70-offset_x, self.cloud_y + 50), "姓名: 薛琦", (0, 0, 0), False, 18)
        self.show_text(screen, (self.cloud_x - 70-offset_x, self.cloud_y  + 80), "学号: 0241122033", (0, 0, 0), False, 18)
        #3.画云朵
        self.draw_cloud_shape(screen, self.cloud_x - offset_x, self.cloud_y)
        #4.再画文字
        self.show_text(screen, (self.cloud_x - 20 - offset_x,  + 10), "My Snake Game", (100, 100, 100), False, 20)
        self.show_text(screen, (self.cloud_x - 70 - offset_x, self.cloud_y + 50), "姓名: 薛琦", (0, 0, 0), False, 18)
        self.show_text(screen, (self.cloud_x - 70 - offset_x, self.cloud_y + 80), "学号: 0241122033", (0, 0, 0), False, 18)

    # 绘制云朵形状函数
    def draw_cloud_shape(self,screen, x, y):
        # 云朵颜色 (浅蓝色)
        cloud_color = (173, 216, 230)

        # 绘制更自然的云朵形状
        pygame.draw.ellipse(screen, cloud_color, (x - 40, y - 10, 120, 60))  # 主椭圆
        pygame.draw.ellipse(screen, cloud_color, (x - 20, y - 30, 80, 50))  # 上凸部分
        pygame.draw.ellipse(screen, cloud_color, (x - 60, y + 5, 50, 40))  # 左凸部分
        pygame.draw.ellipse(screen, cloud_color, (x + 30, y - 15, 70, 45))  # 右上凸
        pygame.draw.ellipse(screen, cloud_color, (x + 40, y + 5, 60, 40))  # 右凸部分
        pygame.draw.ellipse(screen, cloud_color, (x - 10, y + 20, 90, 35))  # 下凸部分

        # 添加高光效果
        highlight_color = (200, 230, 245)
        pygame.draw.ellipse(screen, highlight_color, (x - 30, y - 20, 60, 30))

    def show_text(self,screen, pos, text, color, font_bold = False, font_size = 60, font_italic = False):
        #获取系统字体，并设置文字大小
        cur_font = pygame.font.SysFont("Simsun", font_size)
        #设置是否加粗属性
        cur_font.set_bold(font_bold)
        #设置是否斜体属性
        cur_font.set_italic(font_italic)
        #设置文字内容
        text_fmt = cur_font.render(text, 1, color)
        #获取文本的矩形区域
        text_rect=text_fmt.get_rect()
        #设置文本位置
        text_rect.topleft=pos
        #绘制文字
        screen.blit(text_fmt, text_rect)
        #返回文本的矩形区域，方便后续计算装饰框
        return text_rect
