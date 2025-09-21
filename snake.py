import pygame
import os


# 蛇类
# 点以25为单位
class Snake(object):
    # 初始化各种需要的属性 [开始时默认向右/身体块x5]
    def __init__(self,base_dir ):
        self.dirction = pygame.K_RIGHT
        self.body = []
        self.base_dir = base_dir  # 资源文件基础路径
        # 加载蛇头图片（使用绝对路径，增加容错提示）
        self.head_image = self._load_head_image()

        # 初始化蛇身（初始5节）
        for _ in range(5):
            self.addnode()

    def _load_head_image(self):
        """加载并缩放蛇头图片"""
        head_path = os.path.join(self.base_dir, "head.png")
        try:
            img = pygame.image.load(head_path)
            return pygame.transform.scale(img, (25, 25))  # 缩放到与蛇身一致
        except Exception as e:
            print(f"❌ 蛇头图片缺失！请将 head.png 放在 {self.base_dir} 目录")
            print(f"   错误详情：{str(e)}")
            return None


    # 无论何时 都在前端增加蛇块
    def addnode(self):
        left, top = (0, 0)
        if self.body:
            left, top = (self.body[0].left, self.body[0].top)
        node = pygame.Rect(left, top, 25, 25)
        if self.dirction == pygame.K_LEFT:
            node.left -= 25
        elif self.dirction == pygame.K_RIGHT:
            node.left += 25
        elif self.dirction == pygame.K_UP:
            node.top -= 25
        elif self.dirction == pygame.K_DOWN:
            node.top += 25
        self.body.insert(0, node)

    # 删除最后一个块
    def delnode(self):
        self.body.pop()

    # 死亡判断
    def isdead(self,screen_x,screen_y, obstacles):
        # 撞墙
        if self.body[0].x not in range(screen_x):
            return True

        if self.body[0].y not in range(screen_y):
            return True
        # 撞自己
        # if self.body[0] in self.body[1:]:
        #    return True
        for obs in obstacles:
            if self.body[0].colliderect(obs["rect"]):
                return True
        return False

    # 移动！
    def move(self):
        self.addnode()
        self.delnode()

    # 改变方向 但是左右、上下不能被逆向改变
    def changedirection(self, curkey):
        LR = [pygame.K_LEFT, pygame.K_RIGHT]
        UD = [pygame.K_UP, pygame.K_DOWN]
        if curkey in LR + UD:
            if (curkey in LR) and (self.dirction in LR):
                return
            if (curkey in UD) and (self.dirction in UD):
                return
            self.dirction = curkey

# ========== 添加圆形蛇身绘制函数 ==========
def draw_snake_body(screen, snake):
    """绘制圆形蛇身，偶数段为原绿色，奇数段为深红色"""
    for i, rect in enumerate(snake.body):
        # 计算圆形位置（使圆形中心与矩形中心对齐）
        center_x = rect.x + 12
        center_y = rect.y + 12
        radius = 12  # 半径比原来25x25的矩形稍小

        # 偶数段为原绿色，奇数段为深红色
        if i % 2 == 0:
            color = (0, 180, 0)  # 原绿色
        else:
            color = (139, 0, 0)  # 深红色

        # 绘制圆形蛇身
        pygame.draw.circle(screen, color, (center_x, center_y), radius)

        # 如果是蛇头且有图片，绘制图片
        if i == 0 and snake.head_image:
            if snake.dirction == pygame.K_RIGHT:
                rotated_head = snake.head_image
            elif snake.dirction == pygame.K_LEFT:
                rotated_head = pygame.transform.rotate(snake.head_image, 180)
            elif snake.dirction == pygame.K_UP:
                rotated_head = pygame.transform.rotate(snake.head_image, 90)
            else:  # 向下
                rotated_head = pygame.transform.rotate(snake.head_image, -90)

            # 图片与蛇头圆形对齐
            head_img_rect = rotated_head.get_rect(center=(center_x, center_y))
            screen.blit(rotated_head, head_img_rect)

