import pygame
import os
import random


# 食物类
# 方法： 放置/移除
# 点以25为单位
class Food:
    def __init__(self,base_dir):
        self.rect = pygame.Rect(-25, 0, 25, 25)
        self.base_dir = base_dir  # 资源文件基础路径

        # 加载食物图片（带容错）
        self.image, self.original_image = self._load_food_image()

        # ========== 食物动画相关变量 ==========
        self.animation_time = 0
        self.max_scale = 1.3  # 最大缩放比例
        self.min_scale = 0.7  # 最小缩放比例
        self.scale_speed = 0.05  # 缩放速度
        self.current_scale = 1.0  # 当前缩放比例
        self.scale_direction = 1  # 1表示放大，-1表示缩小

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



    def remove(self):
        """将食物移到屏幕外（被吃掉后）"""
        self.rect.x = -25

    # 生成食物时避开蛇身和动态障碍物
    def set(self, screen_x,snake_body, obstacles):
        if self.rect.x == -25:
            allpos = []
            # 不靠墙太近 25 ~ SCREEN_X-25 之间
            for pos in range(25, screen_x - 25, 25):
                allpos.append(pos)
            # 随机选择位置，直到找到不与蛇身、障碍物重叠的位置
            while True:
                self.rect.left = random.choice(allpos)
                self.rect.top = random.choice(allpos)
                # 检查是否与蛇身或任何障碍物重叠
                overlap = False
                if self.rect in snake_body:
                    overlap = True
                for obs in obstacles:
                    if self.rect.colliderect(obs["rect"]):
                        overlap = True
                        break
                if not overlap:
                    break

    # ========== 添加食物动画更新方法 ==========
    def update(self):
        """更新食物的缩放动画"""
        self.animation_time += 1
        self.current_scale += self.scale_speed * self.scale_direction

        # 反转缩放方向当达到最大或最小值
        if self.current_scale >= self.max_scale:
            self.current_scale = self.max_scale
            self.scale_direction = -1
        elif self.current_scale <= self.min_scale:
            self.current_scale = self.min_scale
            self.scale_direction = 1

    # ========== 修改食物绘制方法 ==========
    def draw(self, screen):
        """绘制食物，考虑缩放动画"""
        if self.image:
            # 计算缩放后的尺寸
            scaled_size = (int(25 * self.current_scale), int(25 * self.current_scale))
            scaled_image = pygame.transform.scale(self.image, scaled_size)

            # 计算位置，使食物中心保持不变
            pos = (
                self.rect.x + (25 - scaled_size[0]) // 2,
                self.rect.y + (25 - scaled_size[1]) // 2
            )
            screen.blit(scaled_image, pos)
        else:
            # 图片加载失败时，用紫色填充食物，加黄色边框
            scaled_size = (int(25 * self.current_scale), int(25 * self.current_scale))
            food_rect = pygame.Rect(
                self.rect.x + (25 - scaled_size[0]) // 2,
                self.rect.y + (25 - scaled_size[1]) // 2,
                scaled_size[0],
                scaled_size[1]
            )
            pygame.draw.rect(screen, (136, 0, 21), food_rect)
            pygame.draw.rect(screen, (255, 200, 0), food_rect, 2)



