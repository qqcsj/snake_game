import pygame
import random

# 生成动态障碍物（初始在屏幕外，带随机速度和方向）
def generate_dynamic_obstacles(obstacle_count,obstacle_size,screen_x,screen_y,min_speed,max_speed,snake_body, food_rect):
    """生成动态障碍物（初始在屏幕外）"""
    obstacles = []
    all_x_pos = []  # 障碍物X轴位置（屏幕内随机）
    for x in range(25, screen_x - 25, 25):
        all_x_pos.append(x)

    while len(obstacles) < obstacle_count:
        # 随机选择初始位置（上方屏幕外 或 下方屏幕外）
        spawn_side = random.choice(["top", "bottom"])
        if spawn_side == "top":
            # 上方外：Y轴=-OBSTACLE_SIZE（完全在屏幕上外）
            y_pos = -obstacle_size
            speed_y = random.uniform(min_speed, max_speed)  # 向下移动
        else:
            # 下方外：Y轴=SCREEN_Y（完全在屏幕下外）
            y_pos = screen_y
            speed_y = -random.uniform(min_speed, max_speed)  # 向上移动

        # 随机X轴位置
        x_pos = random.choice(all_x_pos)
        obs_rect = pygame.Rect(x_pos, y_pos, obstacle_size, obstacle_size)

        # 检查是否与蛇身、食物重叠
        overlap = False
        if obs_rect in snake_body or obs_rect.colliderect(food_rect):
            overlap = True
        # 检查是否与已生成的障碍物重叠
        for existing_obs in obstacles:
            if obs_rect.colliderect(existing_obs["rect"]):
                overlap = True
                break

        if not overlap:
            obstacles.append({
                "rect": obs_rect,
                "speed_y": speed_y
            })
    return obstacles


# 更新动态障碍物位置（移入屏幕+边缘反弹）
def update_dynamic_obstacles(obstacles,screen_y):
    for obs in obstacles:
        # 按速度移动障碍物
        obs["rect"].y += obs["speed_y"]

        # 碰到屏幕上边缘（Y<0）：反向为向下移动
        if obs["rect"].bottom < 0:
            obs["speed_y"] = abs(obs["speed_y"])
        # 碰到屏幕下边缘（Y+size>SCREEN_Y）：反向为向上移动
        elif obs["rect"].top > screen_y:
            obs["speed_y"] = -abs(obs["speed_y"])

# 绘制动态障碍物
def draw_dynamic_obstacles(screen, obstacles):
    for obs in obstacles:
        pygame.draw.rect(screen, (50, 50, 50), obs["rect"])  # 主体（深灰）
        pygame.draw.rect(screen, (255, 215, 0), obs["rect"], 2)  # 边框（金色）

