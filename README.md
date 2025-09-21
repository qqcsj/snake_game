# 贪吃蛇游戏 Snake Game

这是一个使用 Python 和 Pygame 实现的经典贪吃蛇游戏。游戏包含丰富的功能，如动态障碍物、音效、云朵 Logo 和文字渲染等元素，提供了完整的贪吃蛇游戏体验。

## 🎮 功能特性

- 蛇的移动与方向控制
- 食物生成与碰撞检测
- 动态障碍物系统
- 音效与背景音乐支持
- 云朵 Logo 动画
- 游戏结束检测（撞墙、撞障碍物）

## 📁 主要模块

- `snake.py`：实现蛇的类，包括移动、方向控制、身体增长和死亡检测。
- `food.py`：管理食物的生成、位置设置与绘制。
- `obstacle.py`：处理动态障碍物的生成、更新与绘制。
- `sound_manager.py`：管理游戏中的音效和背景音乐。
- `cloud_logo.py`：实现云朵 Logo 的动画效果。
- `main.py`：游戏主循环与入口点。

## 📦 资源文件

- `assets/`：存放音效文件（`.wav`）和背景音乐（`bgm.mp3`）
- `food.png`、`head.png`：蛇头和食物的图像资源

## 🛠️ 运行要求

- Python 3.x
- Pygame 库（可通过 `pip install pygame` 安装）

## ▶️ 启动游戏

确保你已安装 `pygame`，然后运行：

```bash
python main.py
```

## 📜 许可证

本项目使用 MIT 许可证，请参见 [LICENSE](LICENSE) 文件。

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！如果你有任何改进建议或发现了 Bug，请随时提交。

---

Enjoy the game and happy coding! 🐍🎮