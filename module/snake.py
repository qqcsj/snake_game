import pygame
import os
from .constant import SNAKE_SKINS


# 蛇类
# 点以25为单位
# object 代表这是一个标准的类
# 这是“构造函数”或“初始化方法”，在创建 Snake 对象时会自动调用
# 比如 `player_snake = Snake(...)` 就会执行这里的代码
class Snake(object):
    # --- 修改: 添加了start_pos和start_dir用于自定义生成位置 ---
    # self 代表被创建的那个对象自身
    def __init__(self, base_dir, skin_id='default', start_pos=None, start_dir=None,initial_length=4):
        self.dirction = start_dir if start_dir is not None else pygame.K_RIGHT
        self.body = [] # 蛇的身体，是一个列表，里面存放了很多个矩形(Rect)
        self.base_dir = base_dir
        self.head_image = self._load_head_image()
        self.base_speed = 6
        self.speed_multiplier = 1.2  # 速度倍率（用于特殊食物加速）
        self.skin_colors = SNAKE_SKINS.get(skin_id, SNAKE_SKINS['default'])['colors']
        """.get()    1.字典的 .get() 方法
        2..get() 方法则更“安全”，它有两个参数：
        a_dictionary.get(key, default_value)
        第一个参数 key: 你想要查找的键。
        第二个参数 default_value: 如果找不到这个 key，就返回这个默认值，而不会报错。
        3.尝试根据传入的 skin_id 去 SNAKE_SKINS 配置中查找对应的皮肤信息；
        如果找不到，就使用名为 'default' 的皮肤信息作为替代。无论找到的是哪个，
        都从该皮肤信息中提取出 'colors' 颜色列表，并将其存入当前对象的 skin_colors 属性中。"""
        # --- 修改: 根据start_pos初始化身体 ---
        initial_pos = start_pos if start_pos is not None else (100, 100)
        for i in range(initial_length):
            node = pygame.Rect(initial_pos[0], initial_pos[1], 25, 25)
            #pygame.Rect(left, top, width, height),
            #在创建一个新的 Rect 对象。括号里的四个参数，是在告诉 Pygame 这个“虚拟方块”的属性
            # 在头部后面创建初始身体段
            if self.dirction == pygame.K_LEFT:
                node.left += i * 25
            elif self.dirction == pygame.K_RIGHT:#蛇头朝右，身体在左边
                node.left -= i * 25
            elif self.dirction == pygame.K_UP:
                node.top += i * 25
            elif self.dirction == pygame.K_DOWN:
                node.top -= i * 25
            self.body.insert(0, node)
            #insert(0, ...)，每次都把新生成的节点插入到列表的最前面

    # 新增：获取当前实际速度（基础速度×倍率）
    def get_current_speed(self):
        return int(self.base_speed * self.speed_multiplier)

    def _load_head_image(self):
        """前面的下划线 _ 通常是一种约定，表示这个方法主要是供类的内部使用的，不是给外部直接调用的"""
        """加载并缩放蛇头图片"""
        head_path = os.path.join(self.base_dir, "head.png")
        #os.path.join() 是一个非常重要且常用的函数。它的作用是智能地将多个路径部分拼接成一个完整的路径。
        try:
            img = pygame.image.load(head_path)
            """1.pygame.image.load() 是 Pygame 专门用来从硬盘加载图片文件的函数。
            2.根据我们刚刚拼接好的 head_path 路径，找到 head.png 文件，
            并把它加载到内存中，存为 img 变量。img 现在就是一个包含图片数据的 Surface 对象。"""
            return pygame.transform.scale(img, (25, 25))  # 缩放到与蛇身一致
            """
            1.pygame.transform.scale() 是一个用来调整（缩放）图片尺寸的函数。
            2.它接收两个参数：第一个是要缩放的图片 (img)，第二个是目标尺寸的元组 (宽度, 高度)。
            3.它把加载进来的蛇头图片，不论原始尺寸多大，都统一缩放成 25x25 像素的正方形，以确保蛇头和身体的每一节大小都一样。
            4.return 关键字会把这个缩放后的图片对象作为函数的执行结果返回给调用它的地方。
            """
        except Exception as e:
            #将捕获到的这个异常（Exception）对象，赋值给一个名为 e 的变量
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
        if len(self.body) > 1:  # 防止删除蛇头
            self.body.pop()

    # 死亡判断
    def isdead(self, screen_x, screen_y, obstacles):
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
    # 定義紫色
    COLOR_PURPLE = (138, 43, 226)
    """绘制圆形蛇身，偶数段为原绿色，奇数段为深红色"""
    # enumerate 函数
    """enumerate(snake.body) 会同时返回两个值：
    1.i：当前蛇段的索引（从 0 开始，0 表示蛇头，1 表示第一节身体，以此类推）
    2.rect：当前蛇段的 Rect 对象，包含该段的位置（x, y）和大小信息
    enumerate 在遍历蛇身体各段时，自动记录了当前是第几段（索引），避免了手动维护计数器的麻烦。"""
    for i, rect in enumerate(snake.body):
        # 计算圆形位置（使圆形中心与矩形中心对齐）
        center_x = rect.x + 12
        center_y = rect.y + 12
        radius = 12  # 半径比原来25x25的矩形稍小

        # --- 核心修改 ---: 根据索引奇偶和皮肤设置来选择颜色
        color = snake.skin_colors[0] if i % 2 == 0 else snake.skin_colors[1]
        # # 绘制圆形蛇身
        # pygame.draw.circle(screen, color, (center_x, center_y), radius)

        if i == 0 and hasattr(snake, 'is_ai') and snake.is_ai:
            color = COLOR_PURPLE

        # 绘制圆形蛇身
        pygame.draw.circle(screen, color, (center_x, center_y), radius)

        # --- 新功能: 在AI蛇的头部绘制眼睛 ---
        if i == 0 and hasattr(snake, 'is_ai') and snake.is_ai:
            eye_radius = 2
            eye_offset = 5
            eye_color = (0, 0, 0)  # 白色的眼睛

            if snake.dirction == pygame.K_RIGHT:
                eye1_pos = (center_x + eye_offset, center_y - eye_offset)
                eye2_pos = (center_x + eye_offset, center_y + eye_offset)
            elif snake.dirction == pygame.K_LEFT:
                eye1_pos = (center_x - eye_offset, center_y - eye_offset)
                eye2_pos = (center_x - eye_offset, center_y + eye_offset)
            elif snake.dirction == pygame.K_UP:
                eye1_pos = (center_x - eye_offset, center_y - eye_offset)
                eye2_pos = (center_x + eye_offset, center_y - eye_offset)
            else:  # K_DOWN
                eye1_pos = (center_x - eye_offset, center_y + eye_offset)
                eye2_pos = (center_x + eye_offset, center_y + eye_offset)

            pygame.draw.circle(screen, eye_color, eye1_pos, eye_radius)
            pygame.draw.circle(screen, eye_color, eye2_pos, eye_radius)

        # 同样修改绘制蛇头图片的判断逻辑
        if i == 0 and snake.head_image and not (hasattr(snake, 'is_ai') and snake.is_ai):
            if snake.dirction == pygame.K_RIGHT:
                rotated_head = snake.head_image
            elif snake.dirction == pygame.K_LEFT:
                rotated_head = pygame.transform.rotate(snake.head_image, 180)
            elif snake.dirction == pygame.K_UP:
                rotated_head = pygame.transform.rotate(snake.head_image, 90)
            else:
                rotated_head = pygame.transform.rotate(snake.head_image, -90)

            # 图片与蛇头圆形对齐
            head_img_rect = rotated_head.get_rect(center=(center_x, center_y))
            screen.blit(rotated_head, head_img_rect)
