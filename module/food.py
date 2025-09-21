import pygame
import os
import random
import math
# 从main模块导入特殊食物配置
#from main import SPECIAL_FOOD_TYPES
"""循环导入，相互导入会报错"""
# 从constants.py导入需要的常量
from .constant import SPECIAL_FOOD_TYPES


# 食物类
# 方法： 放置/移除
# 点以25为单位
class Food:
    def __init__(self,base_dir):
        # 普通食物属性
        self.normal_rect = pygame.Rect(-25, 0, 25, 25)

        # 特殊食物属性
        self.special_rect = pygame.Rect(-25, 0, 25, 25)
        self.is_special_active = False  # 特殊食物是否激活
        self.special_type = None  # 特殊食物类型（1/2/3）
        self.special_remaining_time = 0  # 特殊食物剩余时间

        self.base_dir = base_dir  # 资源文件基础路径

        # 加载食物图片（带容错）
        self.image, self.original_image = self._load_food_image()

        # ========== 食物动画相关变量 ==========
        self.animation_time = 0
        self.max_scale = 1.3  # 最大缩放比例
        self.min_scale = 0.7  # 最小缩放比例
        self.scale_speed = 0.05  # 缩放速度
        self.current_normal_scale = 1.0  # 普通食物当前缩放比例
        self.current_special_scale = 1.0  # 特殊食物当前缩放比例
        self.scale_direction = 1  # 1表示放大，-1表示缩小

    # 新增：设置特殊食物类型
    # 特殊食物操作
    def set_special(self, screen_x, special_type, snake_body, obstacles):
        """设置特殊食物位置和类型"""
        self.special_type = special_type
        allpos = []
        for pos in range(25, screen_x - 25, 25):
            allpos.append(pos)

        # 随机选择位置，确保不与蛇身、障碍物和普通食物重叠
        while True:
            self.special_rect.left = random.choice(allpos)
            self.special_rect.top = random.choice(allpos)

            overlap = False
            # 检查与蛇身重叠
            if self.special_rect in snake_body:
                overlap = True

            # 检查与障碍物重叠
            for obs in obstacles:
                if self.special_rect.colliderect(obs["rect"]):
                    overlap = True
                    break

            # 检查与普通食物重叠
            if self.normal_rect.x != -25 and self.special_rect.colliderect(self.normal_rect):
                overlap = True

            if not overlap:
                break

        self.is_special_active = True
        self.special_remaining_time = 30  # 30秒倒计时

    def remove_special(self):
        """移除特殊食物"""
        self.special_rect.x = -25
        self.is_special_active = False
        self.special_type = None
        self.special_remaining_time = 0



    def _load_food_image(self):
        """加载食物图片"""
        food_path = os.path.join(self.base_dir, "food.png")
        try:
            img = pygame.image.load(food_path)
            return img, img
        except Exception as e:
            print(f"❌ 食物图片缺失！请将 food.png 放在 {self.base_dir} 目录")
            print(f"   错误详情：{str(e)}")
            return None, None

    # 普通食物操作
    def remove_normal(self):
        """将普通食物移到屏幕外（被吃掉后）"""
        self.normal_rect.x = -25

    # 生成食物时避开蛇身和动态障碍物和特殊食物
    def set_normal(self, screen_x, snake_body, obstacles):
        """设置普通食物位置"""
        if self.normal_rect.x == -25:
            allpos = []
            # 不靠墙太近 25 ~ SCREEN_X-25 之间
            for pos in range(25, screen_x - 25, 25):
                allpos.append(pos)

            # 随机选择位置，直到找到不与蛇身、障碍物和特殊食物重叠的位置
            while True:
                self.normal_rect.left = random.choice(allpos)
                self.normal_rect.top = random.choice(allpos)

                # 检查是否与蛇身重叠
                overlap = False
                if self.normal_rect in snake_body:
                    overlap = True

                # 检查是否与障碍物重叠
                for obs in obstacles:
                    if self.normal_rect.colliderect(obs["rect"]):
                        overlap = True
                        break

                # 检查是否与特殊食物重叠
                if self.is_special_active and self.normal_rect.colliderect(self.special_rect):
                    overlap = True

                if not overlap:
                    break

    # ========== 添加食物动画更新方法 ==========
    def update(self):
        """更新食物的缩放动画和特殊食物倒计时"""
        # 更新缩放动画
        self.animation_time += 1

        # 普通食物缩放
        self.current_normal_scale += self.scale_speed * self.scale_direction
        if self.current_normal_scale >= self.max_scale:
            self.current_normal_scale = self.max_scale
            self.scale_direction = -1
        elif self.current_normal_scale <= self.min_scale:
            self.current_normal_scale = self.min_scale
            self.scale_direction = 1

        # 特殊食物缩放（与普通食物保持同步）
        self.current_special_scale = self.current_normal_scale

        # 更新特殊食物倒计时
        if self.is_special_active:
            self.special_remaining_time -= 1/10  # 按帧率减少时间
            if self.special_remaining_time <= 0:
                self.remove_special()


    # ========== 修改食物绘制方法 ==========
    def draw(self, screen):
        """绘制普通食物和特殊食物"""
        # 绘制普通食物
        if self.normal_rect.x != -25:  # 普通食物存在时
            if self.image:
                scaled_size = (int(25 * self.current_normal_scale), int(25 * self.current_normal_scale))
                scaled_image = pygame.transform.scale(self.image, scaled_size)

                # 计算位置，使食物中心保持不变
                pos = (
                    self.normal_rect.x + (25 - scaled_size[0]) // 2,
                    self.normal_rect.y + (25 - scaled_size[1]) // 2
                )
                screen.blit(scaled_image, pos)
            else:
                # 图片加载失败时的备选绘制
                scaled_size = (int(25 * self.current_normal_scale), int(25 * self.current_normal_scale))
                food_rect = pygame.Rect(
                    self.normal_rect.x + (25 - scaled_size[0]) // 2,
                    self.normal_rect.y + (25 - scaled_size[1]) // 2,
                    scaled_size[0],
                    scaled_size[1]
                )
                pygame.draw.rect(screen, (136, 0, 21), food_rect)
                pygame.draw.rect(screen, (255, 200, 0), food_rect, 2)

        # 绘制特殊食物（如果激活）
        if self.is_special_active and self.special_type in SPECIAL_FOOD_TYPES:
            cfg = SPECIAL_FOOD_TYPES[self.special_type]
            scaled_size = (int(25 * self.current_special_scale), int(25 * self.current_special_scale))
            food_rect = pygame.Rect(
                self.special_rect.x + (25 - scaled_size[0]) // 2,
                self.special_rect.y + (25 - scaled_size[1]) // 2,
                scaled_size[0],
                scaled_size[1]
            )

            # 1. 绘制第一种特殊食物（蓝色边框紫色圆形）
            if self.special_type == 1:
                pygame.draw.circle(screen, cfg["inner_color"],
                                   (food_rect.centerx, food_rect.centery),
                                   scaled_size[0] // 2)
                pygame.draw.circle(screen, cfg["border_color"],
                                   (food_rect.centerx, food_rect.centery),
                                   scaled_size[0] // 2, cfg["border_width"])

            # 2. 绘制第二种特殊食物（粉瓣柠檬黄花）
            elif self.special_type == 2:
                # 绘制8片花瓣（正八边形分布）
                petal_radius = scaled_size[0] // 2
                center = (food_rect.centerx, food_rect.centery)
                for angle in range(0, 360, 45):
                    rad = math.radians(angle)
                    x = center[0] + petal_radius * math.cos(rad)
                    y = center[1] + petal_radius * math.sin(rad)
                    pygame.draw.circle(screen, cfg["petal_color"], (int(x), int(y)), petal_radius // 2)
                # 绘制花心
                pygame.draw.circle(screen, cfg["center_color"], center, petal_radius // 3)

            # 3. 绘制第三种特殊食物（浅绿色创意食物）
            elif self.special_type == 3:
                # 主体圆形
                pygame.draw.circle(screen, cfg["inner_color"],
                                   (food_rect.centerx, food_rect.centery),
                                   scaled_size[0] // 2)
                pygame.draw.circle(screen, cfg["border_color"],
                                   (food_rect.centerx, food_rect.centery),
                                   scaled_size[0] // 2, cfg["border_width"])
                # 创意花纹（十字线+斜十字）
                pygame.draw.line(screen, cfg["pattern_color"],
                                 (food_rect.left + 5, food_rect.centery),
                                 (food_rect.right - 5, food_rect.centery), 2)
                pygame.draw.line(screen, cfg["pattern_color"],
                                 (food_rect.centerx, food_rect.top + 5),
                                 (food_rect.centerx, food_rect.bottom - 5), 2)
                pygame.draw.line(screen, cfg["pattern_color"],
                                 (food_rect.left + 5, food_rect.top + 5),
                                 (food_rect.right - 5, food_rect.bottom - 5), 2)
                pygame.draw.line(screen, cfg["pattern_color"],
                                 (food_rect.right - 5, food_rect.top + 5),
                                 (food_rect.left + 5, food_rect.bottom - 5), 2)


