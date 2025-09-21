import pygame
import sys
import random
import os #用于处理文件路径
import math # 用于食物缩放动画
from snake import Snake,draw_snake_body
from food import Food
from obstacle import generate_dynamic_obstacles,update_dynamic_obstacles,draw_dynamic_obstacles
from cloud_logo import CloudLogo
from sound_manager import Sound


# 全局定义
SCREEN_X = 600
SCREEN_Y = 600
OBSTACLE_COUNT=5
OBSTACLE_SIZE=25
MIN_SPEED=1
MAX_SPEED=3


# # 新增：背景音乐路径（建议使用.mp3或.wav格式，需与脚本同文件夹）
# BGM_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bgm.mp3")  # 音频文件名可自行修改
# 获取脚本所在文件夹的绝对路径（关键：确保图片路径正确）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# 新增：初始化音频并播放背景音乐（带容错）
# def init_bgm():
#     """初始化Pygame音频模块，加载并循环播放背景音乐"""
#     try:
#         # 初始化音频 mixer
#         pygame.mixer.init()
#         # 加载背景音乐
#         pygame.mixer.music.load(BGM_PATH)
#         # 设置音量（0.0~1.0，避免音量过大）
#         pygame.mixer.music.set_volume(0.3)
#         # 循环播放（-1 表示无限循环，0表示播放1次，1表示播放2次，以此类推）
#         pygame.mixer.music.play(-1)
#         print(f"✅ 背景音乐加载成功！正在播放：{BGM_PATH}")
#     except pygame.error as e:
#         # 音频文件缺失或格式错误时，仅提示不崩溃游戏
#         print(f"⚠️  无法加载背景音乐！请将 bgm.mp3 放在以下文件夹：\n{BASE_DIR}")
#         print(f"错误详情：{str(e)}")
#     except Exception as e:
#         print(f"⚠️  背景音乐初始化失败：{str(e)}")
#

# 蛇类
# 点以25为单位
# class Snake(object):
#     # 初始化各种需要的属性 [开始时默认向右/身体块x5]
#     def __init__(self):
#         self.dirction = pygame.K_RIGHT
#         self.body = []
#         # 加载蛇头图片（使用绝对路径，增加容错提示）
#         self.head_image = None
#         head_image_path = os.path.join(BASE_DIR, "head.png")  # 拼接图片绝对路径
#         try:
#             self.head_image = pygame.image.load(head_image_path)
#             self.head_image = pygame.transform.scale(self.head_image, (25, 25))
#         except Exception as e:
#             # 明确提示图片缺失位置和错误原因
#             print(f"❌ 无法加载蛇头图片！请将head.png放在以下文件夹：\n{BASE_DIR}")
#             print(f"错误详情：{str(e)}")
#
#         for x in range(5):
#             self.addnode()
#
#     # 无论何时 都在前端增加蛇块
#     def addnode(self):
#         left,top = (0,0)
#         if self.body:
#             left,top = (self.body[0].left,self.body[0].top)
#         node = pygame.Rect(left,top,25,25)
#         if self.dirction == pygame.K_LEFT:
#             node.left -= 25
#         elif self.dirction == pygame.K_RIGHT:
#             node.left += 25
#         elif self.dirction == pygame.K_UP:
#             node.top -= 25
#         elif self.dirction == pygame.K_DOWN:
#             node.top += 25
#         self.body.insert(0,node)
#
#     # 删除最后一个块
#     def delnode(self):
#         self.body.pop()
#
#     # 死亡判断
#     def isdead(self,obstacles):
#         # 撞墙
#         if self.body[0].x  not in range(SCREEN_X):
#             return True
#
#         if self.body[0].y  not in range(SCREEN_Y):
#             return True
#         # 撞自己
#        # if self.body[0] in self.body[1:]:
#         #    return True
#         for obs in obstacles:
#             if self.body[0].colliderect(obs["rect"]):
#                 return True
#         return False
#
#     # 移动！
#     def move(self):
#         self.addnode()
#         self.delnode()
#
#     # 改变方向 但是左右、上下不能被逆向改变
#     def changedirection(self,curkey):
#         LR = [pygame.K_LEFT,pygame.K_RIGHT]
#         UD = [pygame.K_UP,pygame.K_DOWN]
#         if curkey in LR+UD:
#             if (curkey in LR) and (self.dirction in LR):
#                 return
#             if (curkey in UD) and (self.dirction in UD):
#                 return
#             self.dirction = curkey
#


# 食物类
# 方法： 放置/移除
# 点以25为单位
# class Food:
#     def __init__(self):
#         self.rect = pygame.Rect(-25,0,25,25)
#
#         # 加载食物图片（使用绝对路径）
#         self.image = None
#         food_image_path = os.path.join(BASE_DIR, "food.png")  # 拼接图片绝对路径
#         try:
#             self.image = pygame.image.load(food_image_path)
#            # self.image = pygame.transform.scale(self.image, (25, 25))
#             self.original_image = self.image  # 保存原始图像用于缩放
#         except Exception as e:
#             # 明确提示图片缺失位置
#             print(f"❌ 无法加载食物图片！请将food.png放在以下文件夹：\n{BASE_DIR}")
#             print(f"错误详情：{str(e)}")
#
#         # ========== 食物动画相关变量 ==========
#         self.animation_time = 0
#         self.max_scale = 1.3  # 最大缩放比例
#         self.min_scale = 0.7  # 最小缩放比例
#         self.scale_speed = 0.05  # 缩放速度
#         self.current_scale = 1.0  # 当前缩放比例
#         self.scale_direction = 1  # 1表示放大，-1表示缩小
#
#     def remove(self):
#         self.rect.x=-25
#
#     # 生成食物时避开蛇身和动态障碍物
#     def set(self,snake_body,obstacles):
#         if self.rect.x == -25:
#             allpos = []
#             # 不靠墙太近 25 ~ SCREEN_X-25 之间
#             for pos in range(25,SCREEN_X-25,25):
#                 allpos.append(pos)
#             # 随机选择位置，直到找到不与蛇身、障碍物重叠的位置
#             while True:
#                 self.rect.left = random.choice(allpos)
#                 self.rect.top  = random.choice(allpos)
#                 # 检查是否与蛇身或任何障碍物重叠
#                 overlap = False
#                 if self.rect in snake_body:
#                     overlap = True
#                 for obs in obstacles:
#                     if self.rect.colliderect(obs["rect"]):
#                         overlap = True
#                         break
#                 if not overlap:
#                     break
#
#
#     # ========== 添加食物动画更新方法 ==========
#     def update(self):
#         """更新食物的缩放动画"""
#         self.animation_time += 1
#         self.current_scale += self.scale_speed * self.scale_direction
#
#         # 反转缩放方向当达到最大或最小值
#         if self.current_scale >= self.max_scale:
#             self.current_scale = self.max_scale
#             self.scale_direction = -1
#         elif self.current_scale <= self.min_scale:
#             self.current_scale = self.min_scale
#             self.scale_direction = 1
#
#     # ========== 修改食物绘制方法 ==========
#     def draw(self, screen):
#         """绘制食物，考虑缩放动画"""
#         if self.image:
#             # 计算缩放后的尺寸
#             scaled_size = (int(25 * self.current_scale), int(25 * self.current_scale))
#             scaled_image = pygame.transform.scale(self.image, scaled_size)
#
#             # 计算位置，使食物中心保持不变
#             pos = (
#                 self.rect.x + (25 - scaled_size[0]) // 2,
#                 self.rect.y + (25 - scaled_size[1]) // 2
#             )
#             screen.blit(scaled_image, pos)
#         else:
#             # 图片加载失败时，用紫色填充食物，加黄色边框
#             scaled_size = (int(25 * self.current_scale), int(25 * self.current_scale))
#             food_rect = pygame.Rect(
#                 self.rect.x + (25 - scaled_size[0]) // 2,
#                 self.rect.y + (25 - scaled_size[1]) // 2,
#                 scaled_size[0],
#                 scaled_size[1]
#             )
#             pygame.draw.rect(screen, (136, 0, 21), food_rect)
#             pygame.draw.rect(screen, (255, 200, 0), food_rect, 2)
#
#
# # 生成动态障碍物（初始在屏幕外，带随机速度和方向）
# def generate_dynamic_obstacles(snake_body, food_rect):
#     obstacles = []
#     all_x_pos = []  # 障碍物X轴位置（屏幕内随机）
#     for x in range(25, SCREEN_X - 25, 25):
#         all_x_pos.append(x)
#
#     while len(obstacles) < OBSTACLE_COUNT:
#         # 随机选择初始位置（上方屏幕外 或 下方屏幕外）
#         spawn_side = random.choice(["top", "bottom"])
#         if spawn_side == "top":
#             # 上方外：Y轴=-OBSTACLE_SIZE（完全在屏幕上外）
#             y_pos = -OBSTACLE_SIZE
#             speed_y = random.uniform(MIN_SPEED, MAX_SPEED)  # 向下移动
#         else:
#             # 下方外：Y轴=SCREEN_Y（完全在屏幕下外）
#             y_pos = SCREEN_Y
#             speed_y = -random.uniform(MIN_SPEED, MAX_SPEED)  # 向上移动
#
#         # 随机X轴位置
#         x_pos = random.choice(all_x_pos)
#         obs_rect = pygame.Rect(x_pos, y_pos, OBSTACLE_SIZE, OBSTACLE_SIZE)
#
#         # 检查是否与蛇身、食物重叠
#         overlap = False
#         if obs_rect in snake_body or obs_rect.colliderect(food_rect):
#             overlap = True
#         # 检查是否与已生成的障碍物重叠
#         for existing_obs in obstacles:
#             if obs_rect.colliderect(existing_obs["rect"]):
#                 overlap = True
#                 break
#
#         if not overlap:
#             obstacles.append({
#                 "rect": obs_rect,
#                 "speed_y": speed_y
#             })
#     return obstacles
#
#
# # 更新动态障碍物位置（移入屏幕+边缘反弹）
# def update_dynamic_obstacles(obstacles):
#     for obs in obstacles:
#         # 按速度移动障碍物
#         obs["rect"].y += obs["speed_y"]
#
#         # 碰到屏幕上边缘（Y<0）：反向为向下移动
#         if obs["rect"].bottom < 0:
#             obs["speed_y"] = abs(obs["speed_y"])
#         # 碰到屏幕下边缘（Y+size>SCREEN_Y）：反向为向上移动
#         elif obs["rect"].top > SCREEN_Y:
#             obs["speed_y"] = -abs(obs["speed_y"])
#
# # 绘制动态障碍物
# def draw_dynamic_obstacles(screen, obstacles):
#     for obs in obstacles:
#         pygame.draw.rect(screen, (50, 50, 50), obs["rect"])  # 主体（深灰）
#         pygame.draw.rect(screen, (255, 215, 0), obs["rect"], 2)  # 边框（金色）
#


def show_text(screen, pos, text, color, font_bold = False, font_size = 60, font_italic = False):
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


# # 绘制云朵形状函数
# def draw_cloud_shape(screen, x, y):
#     # 云朵颜色 (浅蓝色)
#     cloud_color = (173, 216, 230)
#
#     # 绘制更自然的云朵形状
#     pygame.draw.ellipse(screen, cloud_color, (x - 40, y - 10, 120, 60))  # 主椭圆
#     pygame.draw.ellipse(screen, cloud_color, (x - 20, y - 30, 80, 50))  # 上凸部分
#     pygame.draw.ellipse(screen, cloud_color, (x - 60, y + 5, 50, 40))  # 左凸部分
#     pygame.draw.ellipse(screen, cloud_color, (x + 30, y - 15, 70, 45))  # 右上凸
#     pygame.draw.ellipse(screen, cloud_color, (x + 40, y + 5, 60, 40))  # 右凸部分
#     pygame.draw.ellipse(screen, cloud_color, (x - 10, y + 20, 90, 35))  # 下凸部分
#
#
#     # 添加高光效果
#     highlight_color = (200, 230, 245)
#     pygame.draw.ellipse(screen, highlight_color, (x - 30, y - 20, 60, 30))
#
# # 绘制云朵logo函数
# def draw_cloud_logo(screen,x,y):
#     #增加向左偏移量
#     offset_x=100
#     # 1.先画背景框，添加一个简单的装饰框，浅粉色
#     padding = 26# 背景框范围
#     # 临时画文字，云朵内部的灰色文字
#     game_text_rect = show_text(screen, (x - 50-offset_x, y + 10), "My Snake Game", (100, 100, 100), False, 20)
#     # 姓名和学号信息（黑色）
#     name_rect = show_text(screen, (x - 30-offset_x, y + 50), "姓名: 薛琦", (0, 0, 0), False, 18)
#     id_rect = show_text(screen, (x - 30-offset_x, y + 80), "学号: 0241122033", (0, 0, 0), False, 18)
#     min_x = min(x - 70-offset_x, game_text_rect.left, name_rect.left,id_rect.left) - padding
#     max_x = max(x + 80-offset_x, game_text_rect.right,name_rect.right, id_rect.right) + padding
#     min_y = min(y - 40, game_text_rect.top) - padding
#     max_y = max(y + 100, id_rect.bottom) + padding
#     # 绘制圆角矩形背景
#     pygame.draw.rect(screen, (255, 220, 225), (min_x, min_y, max_x - min_x, max_y - min_y), border_radius=15)
#     pygame.draw.rect(screen, (250, 180, 190), (min_x, min_y, max_x - min_x, max_y - min_y), 2, border_radius=15)
#     # 2.重新绘制文字以确保在顶层
#     show_text(screen, (x - 20-offset_x, y + 10), "My Snake Game", (100, 100, 100), False, 20)
#     show_text(screen, (x - 70-offset_x, y + 50), "姓名: 薛琦", (0, 0, 0), False, 18)
#     show_text(screen, (x - 70-offset_x, y + 80), "学号: 0241122033", (0, 0, 0), False, 18)
#     #3.画云朵
#     draw_cloud_shape(screen, x-offset_x, y)
#     #4.再画文字
#     show_text(screen, (x - 20 - offset_x, y + 10), "My Snake Game", (100, 100, 100), False, 20)
#     show_text(screen, (x - 70 - offset_x, y + 50), "姓名: 薛琦", (0, 0, 0), False, 18)
#     show_text(screen, (x - 70 - offset_x, y + 80), "学号: 0241122033", (0, 0, 0), False, 18)
#
#
# # ========== 添加圆形蛇身绘制函数 ==========
# def draw_snake_body(screen, snake):
#     """绘制圆形蛇身，偶数段为原绿色，奇数段为深红色"""
#     for i, rect in enumerate(snake.body):
#         # 计算圆形位置（使圆形中心与矩形中心对齐）
#         center_x = rect.x + 12
#         center_y = rect.y + 12
#         radius = 12  # 半径比原来25x25的矩形稍小
#
#         # 偶数段为原绿色，奇数段为深红色
#         if i % 2 == 0:
#             color = (0, 180, 0)  # 原绿色
#         else:
#             color = (139, 0, 0)  # 深红色
#
#         # 绘制圆形蛇身
#         pygame.draw.circle(screen, color, (center_x, center_y), radius)
#
#         # 如果是蛇头且有图片，绘制图片
#         if i == 0 and snake.head_image:
#             if snake.dirction == pygame.K_RIGHT:
#                 rotated_head = snake.head_image
#             elif snake.dirction == pygame.K_LEFT:
#                 rotated_head = pygame.transform.rotate(snake.head_image, 180)
#             elif snake.dirction == pygame.K_UP:
#                 rotated_head = pygame.transform.rotate(snake.head_image, 90)
#             else:  # 向下
#                 rotated_head = pygame.transform.rotate(snake.head_image, -90)
#
#             # 图片与蛇头圆形对齐
#             head_img_rect = rotated_head.get_rect(center=(center_x, center_y))
#             screen.blit(rotated_head, head_img_rect)



def main():
    pygame.init()
    # init_bgm()  # 新增：启动背景音乐
    screen_size = (SCREEN_X,SCREEN_Y)
    screen = pygame.display.set_mode(screen_size)
    pygame.display.set_caption('薛琦的Snake')
    clock = pygame.time.Clock()

    # 初始化各模块 - 修改：使用新的SoundManager
    sound_manager = Sound(BASE_DIR)  # 音效管理器
    snake = Snake(BASE_DIR)  # 蛇对象
    food = Food(BASE_DIR)  # 食物对象
    cloud_logo = CloudLogo(SCREEN_X)  # 云朵Logo对象

    # 生成障碍物
    obstacles = generate_dynamic_obstacles(
        OBSTACLE_COUNT, OBSTACLE_SIZE, SCREEN_X, SCREEN_Y,
        MIN_SPEED, MAX_SPEED, snake.body, food.rect
    )

    # 游戏状态变量
    scores = 0
    isdead = False
    # # 蛇/食物
    # snake = Snake()
    # food = Food()
    # # 【关键新增3】：初始化障碍物（首次生成，避开蛇身和食物）
    # obstacles = generate_dynamic_obstacles(snake.body, food.rect)

    # # 云朵Logo位置 - 初始化在右侧外
    # cloud_x = SCREEN_X + 50  # 从屏幕右侧开始
    # cloud_y = 50
    #
    # # 云朵移动速度
    # cloud_speed = 0.5  # 每帧移动0.5像素


    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # 退出时停止音乐并清理资源
                pygame.mixer.music.stop()  # 新增：停止背景音乐
                pygame.mixer.quit()  # 新增：释放音频资源
                sys.exit()
            # 处理音效结束事件，恢复背景音乐
            elif event.type == pygame.USEREVENT + 1:
                sound_manager.resume_background_music()
            if event.type == pygame.KEYDOWN:
                snake.changedirection(event.key)
                # 死后按space重新,重新开始时，确保音乐继续播放（若之前未停止）
                if event.key == pygame.K_SPACE and isdead:
                    return main()


        screen.fill((95,95,95))
        #1. 填充网格单元格颜色（每个25x25的格子）
        for x in range(0, SCREEN_X, 25):
            for y in range(0, SCREEN_Y, 25):
                #定义单元格矩形（x,y为左上角坐标，25x25为大小）
               cell_rect = pygame.Rect(x, y, 25, 25)
            #填充浅灰色（可替换为其他颜色，如(240,240,240)）

               pygame.draw.rect(screen, (95, 95, 95), cell_rect)
              #绘制网格线（在绘制蛇身之前）
        for x in range(0, SCREEN_X, 25):  # 垂直网格线，间隔25像素
            pygame.draw.line(screen, (80, 80, 80), (x, 0), (x, SCREEN_Y), 1)
        for y in range(0, SCREEN_Y, 25):  # 水平网格线，间隔25像素
            pygame.draw.line(screen, (75, 75, 75), (0, y), (SCREEN_X, y), 1)

        # 更新并绘制云朵Logo
        cloud_logo.update_position()
        cloud_logo.draw_cloud_logo(screen)
        # # 更新云朵位置 - 从右向左移动
        # cloud_x -= cloud_speed
        #
        # # 如果云朵完全移出屏幕左侧，重置到右侧
        # if cloud_x < -200:  # -200确保云朵完全移出屏幕
        #     cloud_x = SCREEN_X + 50  # 重置到右侧外
        #
        # # 绘制云朵Logo
        # draw_cloud_logo(screen, cloud_x, cloud_y)

        # 更新+绘制动态障碍物
        update_dynamic_obstacles(obstacles,SCREEN_Y)
        draw_dynamic_obstacles(screen, obstacles)


        #更新食物动画
        food.update()


        # 画蛇身 / 每一步+1分
        if not isdead:
            scores+=1
            snake.move()

        # ========== 使用新的圆形蛇身绘制方法 ==========
        draw_snake_body(screen, snake)

        # 死亡检测与处理（只检测撞墙和障碍物）
        if not isdead:
            # 检测撞墙
            head = snake.body[0]
            if head.x not in range(SCREEN_X) or head.y not in range(SCREEN_Y):
                isdead = True
                death_reason = "撞墙了！"
                sound_manager.play_sound("wall_death")  # 播放撞墙音效

            # 检测碰撞障碍物
            for obs in obstacles:
                if head.colliderect(obs["rect"]):
                    isdead = True
                    death_reason = "撞到障碍物了！"
                    sound_manager.play_sound("obstacle_hit")  # 播放碰撞障碍物音效
                    break

        # 显示死亡文字
        # isdead = snake.isdead(obstacles)
        if isdead:
            show_text(screen,(100,200),'YOU DEAD!',(227,29,18),False,100)
            show_text(screen, (100, 330), death_reason, (200, 20, 20), False, 40)
            show_text(screen,(100,290),'press space to try again...',(0,0,22),False,30)

        # 食物处理 / 吃到+50分
        # 当食物rect与蛇头重合,吃掉 -> Snake增加一个Node
        if food.rect == snake.body[0] and not isdead:
            scores+=50
            food.remove()
            snake.addnode()
            sound_manager.play_sound("food_eat")  # 播放吃食物音效

        # 食物投递
        food.set(SCREEN_X,snake.body,obstacles)

        # ========== 使用新的食物绘制方法 ==========
        food.draw(screen)


        # 显示分数文字
        show_text(screen,(50,500),'Scores: '+str(scores),(50,50,50))


        pygame.display.update()
        clock.tick(10)
    
    
if __name__ == '__main__':
    main()
