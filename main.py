import pygame
import sys
import random
import math
import os  # 用于处理文件路径
# 从创建的module包中，导入所有需要用到的类和函数
from module.game_settings import GameSettings
from module.start_screen import draw_start_screen
from module.end_screen import draw_end_screen
from module.snake import Snake, draw_snake_body
from module.ai_snake import AISnake
from module.food import Food
from module.obstacle import generate_dynamic_obstacles, update_dynamic_obstacles, draw_dynamic_obstacles
from module.sound_manager import Sound
from module.score_utils import update_high_score, load_high_score
from module.constant import *
"""*代表导入constant里面全部的内容"""
# 导入所有三种可选的Logo类
from module.cloud_logo import CloudLogo
from module.aurora_logo import AuroraLogo
from module.whale_logo import WhaleLogo

# 全局定义（常量）
SCREEN_X = 800
SCREEN_Y = 800
OBSTACLE_COUNT = 5
OBSTACLE_SIZE = 25
MIN_SPEED = 1
MAX_SPEED = 3

# 界面状态常量
START_STATE = 0 #开始
GAME_STATE = 1  #游戏状态
END_STATE = 2  #结束状态
GRID_SIZE = 25  # 游戏网格大小

# 获取当前文件所在目录的路径，用于之后加载图片和声音文件
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def show_text(screen, pos, text, color, font_bold=False, font_size=60, font_italic=False):
    # 获取系统字体，并设置文字大小
    cur_font = pygame.font.SysFont("Simsun", font_size)
    # 设置是否加粗属性
    cur_font.set_bold(font_bold)
    # 设置是否斜体属性
    cur_font.set_italic(font_italic)
    # 设置文字内容
    text_fmt = cur_font.render(text, 1, color)
    #antialias  抗锯齿，让文字变得平滑，
    # 在文字颜色和背景颜色的“锯齿”边缘，填充一些介于两者之间的混合色或半透明的像素点。
    # 获取文本的矩形区域
    text_rect = text_fmt.get_rect()
    # 设置文本位置
    text_rect.topleft = pos
    # 绘制文字
    screen.blit(text_fmt, text_rect)
    """screen.blit() 函数的第二个参数（位置参数）可以接受两种类型的值：
    一个坐标元组 (Tuple)，例如 (100, 50)。
    一个矩形对象 (Rect)，例如我们代码中的 text_rect"""
    """1.text_fmt,就是类似一个小的画纸粘贴到大的画纸上面，text_rect,是位置，
    2.在大多数情况下，它只用了这个区域的左上角坐标来定位,screen.blit(text_fmt, text_rect.topleft) 是可以的
    3.一些高级用法中，这个 Rect 还可以用来实现局部绘制（比如，只绘制一个大 Surface 的一小部分到屏幕上）。"""
    return text_rect
    """把 text_rect 这个包含着位置和尺寸信息的矩形对象，作为“成品”交出去,拿到文字在屏幕上的精确位置和大小信息,完成其他操作，
    动态定位，动画效果"""


def run_game_loop(screen, screen_w, screen_h, sound_manager, settings):
    """游戏主循环（返回最终分数和是否主动退出）"""
    #pygame.time.Clock() 就是一个“创建器”，它的作用是创建一个“时钟对象”（Clock Object）。
    clock = pygame.time.Clock()  # 创建一个时钟对象，用来控制游戏的帧率

    # 根据 settings 初始化游戏对象
    # 每次开始一局新游戏，都会在这里创建全新的对象
    player_snake = Snake(BASE_DIR, settings.snake_skin)
    food = Food(BASE_DIR) # 创建一个食物对象

    # 根据在结束/设置界面选择的Logo样式，创建对应的Logo实例
    logo_in_game = None
    if settings.logo_style == 'cloud':
        logo_in_game = CloudLogo(screen_w)
    elif settings.logo_style == 'aurora':
        logo_in_game = AuroraLogo(120, 60)  # 在游戏内显示在左上角静态位置
    elif settings.logo_style == 'whale':
        your_name = "薛琦"  # 不再需要 "姓名: "
        your_student_id = "0241122033"  # 不再需要 "学号: "
        logo_in_game = WhaleLogo(screen_w, screen_h, name=your_name, student_id=your_student_id)

    ai_snakes = []
    # 仅在AI模式下创建皮肤池和AI蛇
    if settings.game_mode == 'ai':
        # 创建一个AI皮肤池，包含除玩家所选皮肤外的所有皮肤
        ai_skin_pool = list(SNAKE_SKINS.keys())
        if settings.snake_skin in ai_skin_pool:
            ai_skin_pool.remove(settings.snake_skin)
        # 防止池为空的备用方案
        if not ai_skin_pool:
            ai_skin_pool = [key for key in SNAKE_SKINS.keys() if key != 'default']

        # 创建两条AI蛇，并从皮肤池中随机选择皮肤
        ai_snakes.append(AISnake(BASE_DIR, random.choice(ai_skin_pool), screen_w, screen_h, start_pos=(100, 200),
                                 start_dir=pygame.K_RIGHT))
        ai_snakes.append(AISnake(BASE_DIR, random.choice(ai_skin_pool), screen_w, screen_h, start_pos=(700, 600),
                                 start_dir=pygame.K_LEFT))

    # 合并所有初始蛇的身体用于生成障碍物
    initial_bodies = player_snake.body + [body for ai in ai_snakes for body in ai.body]
    obstacles = generate_dynamic_obstacles(
        OBSTACLE_COUNT, OBSTACLE_SIZE, SCREEN_X, SCREEN_Y,
        MIN_SPEED, MAX_SPEED, initial_bodies, food.normal_rect
    )

    # 游戏状态变量
    # 调整不同模式的起始分数
    scores = 500 if settings.game_mode == 'endless' else 0
    isdead = False
    death_reason = ""
    # 初始化碰撞计数器（撞墙和撞障碍物次数）
    wallsum = 0
    obstaclesum = 0

    # 特殊食物状态管理变量
    special_food_spawning = False  # 特殊食物是否正在生成（防止重复生成）

    # 为玩家和AI蛇设置独立的“下一个增长分数”阈值
    player_next_growth_score = 200
    ai_next_growth_scores = [200 for _ in ai_snakes]  # 为每个AI蛇创建一个阈值

    # 新增4个变量，用于控制过渡动画
    is_transitioning = False  # 是否正在播放过渡动画
    transition_progress = 0.0  # 过渡动画的进度 (0.0 到 1.0)
    TRANSITION_DURATION = 150  # 过渡动画的总帧数 (值越大，动画越慢)
    screen_capture = None  # 用于保存游戏画面的截图

    # 新增方格溶解和粒子系统所需的变量
    particles = []
    dissolved_cells = set()
    cell_order = []

    # 难度阶段配置
    # 修改新内容1：定义“得分区间、障碍物速度、背景色”三个列表（一一对应）
    # score_ranges：得分上限（0~500为阶段1，501~1000为阶段2，501+为阶段3）
    score_ranges = [200, 500, float('inf')]
    # obstacle_speeds：对应阶段的障碍物移动速度（得分越高，速度越快）
    obstacle_speeds = [1.0, 1.8, 5]

    #定义所有背景颜色主题的调色板
    color_themes = {
        'grey': [(95, 95, 95), (120, 120, 120), (150, 150, 150)],#对应阶段的背景色（从深灰→中灰→浅灰，视觉反馈难度升级）
        # 一种带有灰度的、柔和的绿色，有明显的明暗变化但整体不刺眼
        'green': [(180, 215, 200), (200, 230, 215), (220, 240, 230)],

        # 清新黄 (Lemon Cream / 柠檬奶油色)
        # 一种非常淡的、偏奶油质感的黄色，避免了高饱和度带来的冲突
        'yellow': [(255, 245, 200), (255, 248, 215), (255, 252, 230)]
    }
    # 根据玩家在设置中选择的主题，来决定当前游戏使用的背景颜色列表
    bg_colors = color_themes.get(settings.background_color, color_themes['grey'])

    # 为新的背景色系搭配更和谐的网格线颜色
    grid_line_colors = {
        'grey': (80, 80, 80),
        'green': (158, 188, 173),  # 搭配一个更深的、和谐的鼠尾草绿
        'yellow': (225, 215, 180)  # 搭配一个柔和的、较深的米黄色

    }
    current_grid_color = grid_line_colors.get(settings.background_color, grid_line_colors['grey'])


    def trigger_special_effect(food_type,snake_who_ate_it):
        """触发特殊食物的特效"""
        """
        触发特殊食物的特效。
        :param food_type: 食物类型 (1, 2, 3)
        :param snake_who_ate_it:吃到食物的那个蛇对象 (可以是 player_snake 或 ai_snake)
        :return: 本次操作应该增加的分数
        """
        nonlocal obstacles  # 声明使用外部作用域的变量
        score_bonus = 0

        if food_type == 1:
            player_snake.speed_multiplier = 1.2
            score_bonus = 150
            ## --- 修改标记 1：根据蛇的类型播放不同音效 --- ##
            if hasattr(snake_who_ate_it, 'is_ai') and snake_who_ate_it.is_ai:
                sound_manager.play_sound("ai_eating")  # 如果是AI，播放ai_eating
            else:
                sound_manager.play_sound("speed_up")  # 如果是玩家，播放原音效

        elif food_type == 2:
            target_length = max(3, len(player_snake.body) // 2)
            while len(player_snake.body) > target_length: player_snake.delnode()
            score_bonus = 200
            ## --- 修改标记 2：根据蛇的类型播放不同音效 --- ##
            if hasattr(snake_who_ate_it, 'is_ai') and snake_who_ate_it.is_ai:
                sound_manager.play_sound("ai_eating")  # 如果是AI，播放ai_eating
            else:
                sound_manager.play_sound("shorten_body")  # 如果是玩家，播放原音效


        elif food_type == 3:
            clear_count = min(3, len(obstacles))
            for _ in range(clear_count):
                if obstacles: obstacles.pop()
            all_bodies = player_snake.body + [b for ai in ai_snakes for b in ai.body]
            new_obstacles = generate_dynamic_obstacles(
                clear_count, OBSTACLE_SIZE, SCREEN_X, SCREEN_Y,
                MIN_SPEED, MAX_SPEED, all_bodies, food.normal_rect
            )
            obstacles.extend(new_obstacles)
            score_bonus = 250
            ## --- 修改标记 3：根据蛇的类型播放不同音效 --- ##
            if hasattr(snake_who_ate_it, 'is_ai') and snake_who_ate_it.is_ai:
                sound_manager.play_sound("ai_eating")  # 如果是AI，播放ai_eating
            else:
                sound_manager.play_sound("clear_obstacles")  # 如果是玩家，播放原音效

        return score_bonus

    # 初始化普通食物（游戏开始时就有一个普通食物）
    food.set_normal(SCREEN_X, initial_bodies, obstacles)

    # ==================== 主循环开始 ====================
    running = True
    while running:
        # 1. 事件处理 (Event Handling)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.USEREVENT + 1:
                sound_manager.resume_background_music()
            # 修改键盘事件处理，让 Backspace 触发过渡动画
            if event.type == pygame.KEYDOWN:
                if not is_transitioning:
                    # 游戏进行中（无论死活）按 Backspace 键都会触发过渡动画
                    if event.key == pygame.K_BACKSPACE:
                        is_transitioning = True
                        screen_capture = screen.copy()
                        # (过渡动画的初始化代码不变)
                        particles, dissolved_cells, cell_order = [], set(), []
                        center_x, center_y = screen_w // (2 * GRID_SIZE), screen_h // (2 * GRID_SIZE)
                        for r in range(screen_h // GRID_SIZE):
                            for c in range(screen_w // GRID_SIZE):
                                cell_order.append(((c, r), math.sqrt((c - center_x) ** 2 + (r - center_y) ** 2)))
                        cell_order.sort(key=lambda item: item[1])
                    # 只有在死亡后，按空格键才有效
                    elif isdead and event.key == pygame.K_SPACE:
                        return "restart"
                    # 只有在活着的时候，方向键才有效
                    elif not isdead:
                        player_snake.changedirection(event.key)

        # 2. 逻辑更新 (Logic Update)
        if not is_transitioning and not isdead:
            # 只有在活着的时候才更新所有游戏状态
            # 分数增长机制不变
            scores += 1
            for ai in ai_snakes:
                ai.score += 1

            player_snake.move()
            food.update()
            if logo_in_game: logo_in_game.update()

            ## --- 修改标记 1：将两种食物的位置都传递给AI --- ##
            for idx, ai_snake in enumerate(ai_snakes):
                other_bodies = player_snake.body + [s.body for i, s in enumerate(ai_snakes) if i != idx][0]
                # 将 food.normal_rect 和 food.special_rect 都作为参数传入
                ai_snake.update_direction(food.normal_rect, food.special_rect, obstacles, player_snake.body, other_bodies)
                ai_snake.move()
                ai_head = ai_snake.body[0]
                for obs in obstacles:
                    if ai_head.colliderect(obs["rect"]):
                        if len(ai_snake.body) > 3:
                            ai_snake.delnode()
                            ai_snake.delnode()
                        obs["rect"].y = -obs["rect"].height
                        break

            # 人机模式下，根据分数增长蛇长
            if settings.game_mode == 'ai':
                # 检查玩家分数是否达到增长阈值
                if scores >= player_next_growth_score:
                    player_snake.addnode()
                    player_next_growth_score += 200  # 更新下一个目标分数
                # 检查每个AI蛇的分数是否达到增长阈值
                for i, ai_snake in enumerate(ai_snakes):
                    if ai_snake.score >= ai_next_growth_scores[i]:
                        ai_snake.addnode()
                        ai_next_growth_scores[i] += 200  # 更新此AI的下一个目标分数

            # 食物碰撞检测
            if player_snake.body[0].colliderect(food.normal_rect):
                scores += 50
                sound_manager.play_sound("food_eat")
                food.remove_normal()
                # 在非人机模式下，吃食物直接增长
                if settings.game_mode != 'ai':
                    player_snake.addnode()

            for ai_snake in ai_snakes:
                if food.normal_rect.x != -25 and ai_snake.body[0].colliderect(food.normal_rect):
                    ai_snake.score += 50
                    sound_manager.play_sound("ai_eating")
                    food.remove_normal()
                    break

            if food.is_special_active and player_snake.body[0].colliderect(food.special_rect):
                score_bonus = trigger_special_effect(food.special_type, player_snake)
                scores += score_bonus
                food.remove_special()

            #新增AI吃特殊食物的逻辑
            # 循环检测每个AI蛇，如果吃到就施加效果并跳出循环
            # 只有在食物还存在时才进行检测
            if food.is_special_active:
                for ai_snake in ai_snakes:
                    if ai_snake.body[0].colliderect(food.special_rect):
                        # AI吃到了！
                        score_bonus = trigger_special_effect(food.special_type, ai_snake)
                        ai_snake.score += score_bonus  # 将分数奖励加给这个AI
                        food.remove_special()  # 移除食物
                        break  # 食物已被吃，无需再检测其他AI，跳出循环

            # 确保普通食物始终存在
            if food.normal_rect.x == -25:
                all_bodies = player_snake.body + [b for ai in ai_snakes for b in ai.body]
                food.set_normal(SCREEN_X, all_bodies, obstacles)

            # 特殊食物生成逻辑
            if not food.is_special_active and not special_food_spawning:
                current_prob = 0.01
                for score_limit, prob in zip(*zip(*SPECIAL_FOOD_CONFIG)):
                    if scores <= score_limit: current_prob = prob; break
                if random.random() < current_prob:
                    special_type = random.choice([1, 2, 3])
                    all_bodies = player_snake.body + [b for ai in ai_snakes for b in ai.body]
                    food.set_special(SCREEN_X, special_type, all_bodies, obstacles)
                    special_food_spawning = True
            if not food.is_special_active and special_food_spawning:
                special_food_spawning = False

            # 死亡检测与处理
            head = player_snake.body[0]
            """lambda表达式实现计数功能，撞墙wallsum+1，撞障碍物obstaclesum+1"""
            countsum = lambda n: n + 1

            # 检测撞墙
            if head.x not in range(SCREEN_X) or head.y not in range(SCREEN_Y):
                isdead, death_reason = True, "撞墙了！"
                sound_manager.play_sound("wall_death")
                wallsum = countsum(wallsum)
                print(f"撞墙次数：{wallsum}")

            # 检测碰撞障碍物
            if not isdead:
                """map和lambda检测蛇头是否与任何障碍物发生碰撞,
                1.colliderect 是pygame的矩形检测方法，返回True表示碰撞，返回False表示没碰撞
                2.obstacles：存储所有障碍物的列表，每个元素是字典
                3.lambda 表达式，接收一个障碍物obs作为参数，返回该障碍物是否与蛇头碰撞的结果（True或False
                4.map 遍历obstacles中的每个障碍物，把每个障碍物传给前面的lambda函数，得到一系列True/False的结果（形成一个迭代器)
                5.list,把map返回的迭代器转换成列表，最终得到一个由True/False组成的列表"""
                collisions = list(map(lambda obs: head.colliderect(obs["rect"]), obstacles))
                if True in collisions:
                    if settings.game_mode == 'endless':
                        scores -= 100
                        obstaclesum = countsum(obstaclesum)
                        if scores <= 0:
                            scores, isdead, death_reason = 0, True, "分数耗尽！"
                            sound_manager.play_sound("obstacle_hit")
                            print(f"障碍物次数：{obstaclesum}")
                    else:
                        isdead, death_reason = True, "撞到障碍物了！"
                        sound_manager.play_sound("obstacle_hit")
                        obstaclesum = countsum(obstaclesum)
                        print(f"障碍物次数：{obstaclesum}")

            # AI vs 玩家碰撞检测
            if not isdead and settings.game_mode == 'ai':
                for i, ai_snake in enumerate(ai_snakes):
                    if head in ai_snake.body:
                        if len(player_snake.body) >= len(ai_snake.body):
                            # 将AI的全部分数加给玩家
                            scores += ai_snake.score
                            # 将AI的全部长度加给玩家
                            for _ in range(len(ai_snake.body)):
                                player_snake.addnode()

                            # AI重生，分数会自动清零
                            new_ai_skin = random.choice(ai_skin_pool)
                            ai_snake.reset(skin_id=new_ai_skin)
                            # 重置此AI的增长分数阈值
                            ai_next_growth_scores[i] = 200

                        else:
                            isdead, death_reason = True, "被AI吞并了！"
                            sound_manager.play_sound("wall_death")
                            break
                    if ai_snake.body[0] in player_snake.body and len(ai_snake.body) > len(player_snake.body):
                        isdead, death_reason = True, "被AI吞并了！"
                        sound_manager.play_sound("wall_death")
                        break

        # 3. 画面绘制 (Drawing)
        # 新增一个总的 if/else 结构来区分“播放动画”和“正常游戏”
        if is_transitioning:
            transition_progress += 1 / TRANSITION_DURATION
            if transition_progress > 1.0: transition_progress = 1.0
            screen.blit(screen_capture, (0, 0))
            num_to_dissolve = int(len(cell_order) * transition_progress)
            newly_dissolved_this_frame = [cell_order[i][0] for i in range(len(dissolved_cells), num_to_dissolve) if
                                          i < len(cell_order)]
            dissolved_cells.update(newly_dissolved_this_frame)
            for c, r in dissolved_cells: pygame.draw.rect(screen, (0, 0, 0),
                                                          (c * GRID_SIZE, r * GRID_SIZE, GRID_SIZE, GRID_SIZE))

            for c, r in newly_dissolved_this_frame:
                px, py = (c + 0.5) * GRID_SIZE, (r + 0.5) * GRID_SIZE
                for _ in range(10): particles.append(
                    {'pos': pygame.Vector2(px + random.uniform(-5, 5), py + random.uniform(-5, 5)),
                     'vel': pygame.Vector2(random.uniform(-2, 2), random.uniform(-2, 2)),
                     'life': random.uniform(1.0, 1.8), 'max_life': 1.8,
                     'color': random.choice([(0, 200, 255), (150, 0, 200), (255, 255, 255)])})
            center_pos = pygame.Vector2(screen_w / 2, screen_h / 2)
            for p in particles[:]:
                p['life'] -= 1 / 60.0
                if p['life'] <= 0: particles.remove(p); continue
                p['vel'] += (center_pos - p['pos']).normalize() * 0.4
                p['pos'] += p['vel']
                alpha = int(255 * (p['life'] / p['max_life']))
                temp_surf = pygame.Surface((6, 6), pygame.SRCALPHA)
                pygame.draw.circle(temp_surf, (*p['color'], alpha), (3, 3), 2)
                screen.blit(temp_surf, (p['pos'].x - 3, p['pos'].y - 3), special_flags=pygame.BLEND_RGBA_ADD)
            if transition_progress >= 1.0 and not particles:
                running = False
        else:
            # 绘制背景和网格
            """zip函数用来和得分，障碍物速度，背景色进行绑定"""
            # zip将“得分上限、障碍物速度、背景色”三者绑定，循环匹配当前得分
            current_obstacle_speed, current_bg_color = 1.0, bg_colors[0]    # 默认使用第一阶段颜色
            for score_limit, obs_speed, bg_color in zip(score_ranges, obstacle_speeds, bg_colors):
                if scores <= score_limit: current_obstacle_speed, current_bg_color = obs_speed, bg_color; break

            # 按匹配到的配置更新背景色
            screen.fill(current_bg_color)  # 原固定(95,95,95)，现在动态变化

            # 使用动态变量绘制网格线
            for x in range(0, SCREEN_X, 25):
                pygame.draw.line(screen, current_grid_color, (x, 0), (x, SCREEN_Y), 1)
            for y in range(0, SCREEN_Y, 25):
                pygame.draw.line(screen, current_grid_color, (0, y), (SCREEN_X, y), 1)

            # 绘制游戏元素
            if logo_in_game: logo_in_game.draw(screen)
            for obs in obstacles: obs["speed_y"] = current_obstacle_speed if obs[
                                                                                 "speed_y"] > 0 else -current_obstacle_speed
            update_dynamic_obstacles(obstacles, SCREEN_Y)
            draw_dynamic_obstacles(screen, obstacles)
            food.draw(screen)

            # 画蛇身 / 每一步+1分
            # ========== 使用新的圆形蛇身绘制方法 ==========
            draw_snake_body(screen, player_snake)
            for ai_snake in ai_snakes: draw_snake_body(screen, ai_snake)

            # 绘制UI和文字 (根据游戏状态)
            # --- 这一部分文字无论生死都会显示 ---
            show_text(screen, (50, 650), '玩家分数: ' + str(scores), (218, 195, 135), font_size=22)
            show_text(screen, (50, 740), f'撞墙次数: {wallsum} | 撞障碍物次数: {obstaclesum}',  (30, 40, 60),
                      font_size=20)

            # 同样，无论生死都计算并显示阶段和速度
            stage = 1 if scores <= score_ranges[0] else 2 if scores <= score_ranges[1] else 3
            show_text(screen, (50, 710), f'阶段: {stage} (障碍物速度: {current_obstacle_speed}x)', (0, 0, 0),
                      font_size=20)

            # --- 这一部分文字根据生死状态切换显示 ---
            if isdead:
                # 如果死亡，绘制死亡信息
                show_text(screen, (200, 300), 'YOU DEAD!', (227, 29, 18), False, 100)
                show_text(screen, (200, 430), death_reason, (200, 20, 20), False, 40)
                show_text(screen, (200, 390), 'press space to try again...', (0, 0, 22), False, 30)
            else:
                # # 如果活着，绘制游戏中需要的信息
                # # 显示当前阶段
                # stage = 1 if scores <= score_ranges[0] else 2 if scores <= score_ranges[1] else 3
                # show_text(screen, (50, 710), f'阶段: {stage} (障碍物速度: {current_obstacle_speed}x)', (144, 238, 144),
                #           font_size=20)
                # 显示特殊食物倒计时和特效描述
                if food.is_special_active:
                    timer_text = f"Special Food: {int(food.special_remaining_time)}s"
                    show_text(screen, (SCREEN_X - 250, 10), timer_text, (255, 0, 0), font_size=24)
                    desc = SPECIAL_FOOD_TYPES[food.special_type]["desc"]
                    show_text(screen, (SCREEN_X - 250, 40), desc, (100, 0, 200), font_size=20)

            # 如果是人机模式，额外显示AI的分数
            if settings.game_mode == 'ai':
                show_text(screen, (SCREEN_X - 250, 650), f'AI 1 分数: {ai_snakes[0].score}', (150, 170, 200),
                          font_size=22)
                show_text(screen, (SCREEN_X - 250, 680), f'AI 2 分数: {ai_snakes[1].score}', (210, 170, 160),
                          font_size=22)

        # 4. 更新屏幕显示
        pygame.display.update()
        # 5. 控制游戏帧率
        clock.tick(player_snake.get_current_speed() if not is_transitioning else 60)
        #通过它最重要的一个方法（method）—— .tick() 来实现控制速度
        #clock.tick(60) 这句代码告诉 Pygame：“请控制一下速度，确保这个 while 循环每秒钟最多只运行 60 次
    # 循环结束后
    update_high_score(scores)
    return scores


def main():
    """
    主函数：控制游戏状态流转 (已优化)
    """
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_X, SCREEN_Y), pygame.SRCALPHA)
    pygame.display.set_caption('薛琦的超级贪吃蛇')

    # 初始化只执行一次
    sound_manager = Sound(BASE_DIR)
    game_settings = GameSettings()

    current_state, final_score = START_STATE, 0

    while True:
        if current_state == START_STATE:
            if draw_start_screen(screen, SCREEN_X, SCREEN_Y, sound_manager) == "enter_game":
                current_state = GAME_STATE
            else:  # 从开始界面直接退出游戏
                pygame.quit()
                sys.exit()

        elif current_state == GAME_STATE:
            game_result = run_game_loop(screen, SCREEN_X, SCREEN_Y, sound_manager, game_settings)
            if game_result == "restart":
                # 按空格重玩时，保持在游戏状态，直接开始新的一局
                continue
            else:
                # 正常死亡或退出时，记录分数并进入结束/设置界面
                final_score = game_result
                current_state = END_STATE

        elif current_state == END_STATE:
            result, updated_settings = draw_end_screen(screen, SCREEN_X, SCREEN_Y, sound_manager, final_score,
                                                       game_settings)
            game_settings = updated_settings

            ## --- 核心修改：修复无法进入新游戏的问题 --- ##
            if result == "back_to_start":
                # 当在结束界面点击“开始新游戏”时
                final_score = 0
                # 直接将状态切换到 GAME_STATE，而不是 START_STATE
                current_state = GAME_STATE
            ## --- 结束修改 --- ##


if __name__ == '__main__':
    main()