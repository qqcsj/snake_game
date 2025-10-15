import pygame # 导入 pygame 库，这是制作游戏的基础
import random # 导入 random 库，用于生成随机数，比如 AI 在没有目标时随机移动
from .snake import Snake # 从当前目录下的 snake.py 文件中导入 Snake 类，AI蛇是基于普通蛇的，所以需要继承它
from .constant import SNAKE_SKINS  # 导入皮肤配置,从当前目录下的 constant.py 文件中导入 SNAKE_SKINS 字典，这里面定义了所有蛇的皮肤颜色
import math # 导入 math 库，用于进行数学计算，比如计算两点之间的直线距离

# 定义一个名为 AISnake 的类，它继承自之前导入的 Snake 类
class AISnake(Snake):
    """
    人机蛇类，继承自普通的Snake类，拥有独立的AI决策逻辑。
    """

    # 类的初始化方法（构造函数），当创建一个新的 AISnake 对象时，这个方法会被自动调用
    def __init__(self, base_dir, skin_id, screen_w, screen_h, start_pos=None, start_dir=None, initial_length=4):
        super().__init__(base_dir, skin_id, start_pos, start_dir, initial_length=initial_length)
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.is_ai = True
        self.base_speed = 7
        self.initial_length = initial_length

        # --- 新增: 为AI蛇添加独立的分数属性 ---
        self.score = 0

    def get_safe_directions(self, obstacles, all_bodies):
        head = self.body[0];
        safe_moves = []
        possible_moves = {pygame.K_UP: (0, -25), pygame.K_DOWN: (0, 25), pygame.K_LEFT: (-25, 0),
                          pygame.K_RIGHT: (25, 0)}
        opposites = {pygame.K_UP: pygame.K_DOWN, pygame.K_DOWN: pygame.K_UP, pygame.K_LEFT: pygame.K_RIGHT,
                     pygame.K_RIGHT: pygame.K_LEFT}
        for move_key, (dx, dy) in possible_moves.items():
            if self.dirction == opposites.get(move_key): continue
            next_pos = head.move(dx, dy)
            if next_pos not in all_bodies and not any(next_pos.colliderect(obs['rect']) for obs in obstacles):
                safe_moves.append(move_key)
        return safe_moves

    ## --- 修改标记 2：彻底重写AI决策函数，植入“逃跑”与“追击”逻辑 --- ##
    def update_direction(self, normal_food_pos, special_food_pos, obstacles, player_snake_body, all_bodies):
        """
        AI决策核心，遵循三层思考逻辑：
        1. 生存优先：如果玩家比我强且离我很近，立刻进入“逃跑模式”。
        2. 攻击其次：如果我比玩家强，在“追击玩家”和“吃最近的食物”之间做出最优选择。
        3. 觅食保底：在没有威胁和机会时，安心寻找最近的食物。
        """
        # --- 第零步：信息收集 ---
        my_head_pos = self.body[0].center
        my_length = len(self.body)
        player_head_pos = player_snake_body[0].center
        player_length = len(player_snake_body)
        distance_to_player = math.hypot(player_head_pos[0] - my_head_pos[0], player_head_pos[1] - my_head_pos[1])

        # 定义一个“危险距离”，当玩家进入这个范围时，AI会开始警觉。
        THREAT_DISTANCE = 150  # 大约6个格子的距离

        # --- 第一层思考：生存 (Fleeing) ---
        # 如果我比玩家短或一样长，并且玩家已经进入了我的危险范围
        if my_length <= player_length and distance_to_player < THREAT_DISTANCE:
            # 进入“逃跑模式”！
            safe_moves = self.get_safe_directions(obstacles, all_bodies)
            if not safe_moves: return  # 如果无路可逃，就听天由命

            # 计算哪个安全方向能让我离玩家最远
            flee_distances = {}
            for move in safe_moves:
                # 模拟移动一步
                dx, dy = \
                {pygame.K_UP: (0, -25), pygame.K_DOWN: (0, 25), pygame.K_LEFT: (-25, 0), pygame.K_RIGHT: (25, 0)}[
                    move]
                next_pos = (my_head_pos[0] + dx, my_head_pos[1] + dy)
                # 计算移动后与玩家的距离
                flee_distances[move] = math.hypot(next_pos[0] - player_head_pos[0],
                                                  next_pos[1] - player_head_pos[1])

            # 选择能让距离变得最远的那个方向作为逃跑路线
            if flee_distances:
                best_flee_move = max(flee_distances, key=flee_distances.get)
                self.dirction = best_flee_move
                return  # 决策完成，保命要紧，不再考虑食物

        # --- 如果不需要逃跑，则进入第二/三层思考：攻击 (Hunting) 或 觅食 (Eating) ---

        # 1. 找出当前场上所有可见的食物
        targets = []
        if normal_food_pos.x != -25: targets.append(normal_food_pos)
        if special_food_pos.x != -25: targets.append(special_food_pos)

        # 2. 找出距离最近的食物作为“觅食”备选目标
        best_food_target = None
        if targets:
            # 计算到每个食物的距离，并找到最近的那个
            best_food_target = min(targets,
                                   key=lambda t: math.hypot(t.centerx - my_head_pos[0], t.centery - my_head_pos[1]))

        # 3. 做出最终决策：追玩家还是吃食物？
        chosen_target = None
        # 如果我比玩家长，我有攻击资格
        if my_length > player_length:
            distance_to_best_food = float('inf')  # 先假设食物无限远
            if best_food_target:
                distance_to_best_food = math.hypot(best_food_target.centerx - my_head_pos[0],
                                                   best_food_target.centery - my_head_pos[1])

            # 如果玩家比最近的食物还要近，那么“追击玩家”就是更好的选择！
            if distance_to_player < distance_to_best_food:
                chosen_target = player_snake_body[0]  # 目标是玩家的头
            else:
                chosen_target = best_food_target  # 否则还是先吃食物
        else:
            # 如果我没有攻击资格（比玩家短或一样长），那我只能老老实实吃食物
            chosen_target = best_food_target

        # --- 第四步：执行移动 ---
        # 如果最终没有可选目标（比如场上没食物），就安全地随机移动
        if chosen_target is None:
            safe_moves = self.get_safe_directions(obstacles, all_bodies)
            if safe_moves: self.dirction = random.choice(safe_moves)
            return

        # 朝着最终选定的目标（chosen_target）前进 (这部分是原来的觅食逻辑)
        target_center = chosen_target.center
        dx, dy = target_center[0] - my_head_pos[0], target_center[1] - my_head_pos[1]

        preferred_moves = []
        if abs(dx) > abs(dy):
            if dx > 0:
                preferred_moves.append(pygame.K_RIGHT)
            else:
                preferred_moves.append(pygame.K_LEFT)
            if dy > 0:
                preferred_moves.append(pygame.K_DOWN)
            else:
                preferred_moves.append(pygame.K_UP)
        else:
            if dy > 0:
                preferred_moves.append(pygame.K_DOWN)
            else:
                preferred_moves.append(pygame.K_UP)
            if dx > 0:
                preferred_moves.append(pygame.K_RIGHT)
            else:
                preferred_moves.append(pygame.K_LEFT)

        safe_moves = self.get_safe_directions(obstacles, all_bodies)
        if not safe_moves: return

        for move in preferred_moves:
            if move in safe_moves:
                self.dirction = move
                return

        self.dirction = random.choice(safe_moves)

    def move(self):
        super().move()
        head = self.body[0]
        if head.left < 0:
            head.left = self.screen_w - 25
        elif head.right > self.screen_w:
            head.left = 0
        if head.top < 0:
            head.top = self.screen_h - 25
        elif head.bottom > self.screen_h:
            head.top = 0

    def reset(self, start_pos=None, start_dir=None, skin_id=None):
        """ 重置AI蛇的状态（位置、方向、皮肤、长度和分数）。 """
        if skin_id:
            self.skin_colors = SNAKE_SKINS.get(skin_id, SNAKE_SKINS['default'])['colors']

        self.body = []
        self.dirction = start_dir if start_dir is not None else pygame.K_RIGHT
        initial_pos = start_pos if start_pos is not None else (random.randint(4, 30) * 25, random.randint(4, 30) * 25)

        # --- 新增: 重生时分数也清零 ---
        self.score = 0

        for i in range(self.initial_length):
            node = pygame.Rect(initial_pos[0], initial_pos[1], 25, 25)
            if self.dirction == pygame.K_LEFT:
                node.left += i * 25
            elif self.dirction == pygame.K_RIGHT:
                node.left -= i * 25
            elif self.dirction == pygame.K_UP:
                node.top += i * 25
            elif self.dirction == pygame.K_DOWN:
                node.top -= i * 25
            self.body.append(node)