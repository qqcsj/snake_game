# --- 这是一个全新的类 ---
class GameSettings:
    """
    这个类的作用像一个“数据容器”，专门用来存放玩家在结束界面选择的所有游戏选项。
    """
    def __init__(self):
        # 游戏模式，默认为 'simple' (简单模式)
        self.game_mode = 'simple'
        # 蛇的皮肤，默认为 'default' (绿意盎然)
        self.snake_skin = 'default'
        # Logo样式，默认为 'cloud' (云朵Logo)
        self.logo_style = 'cloud'
        #新增背景颜色设置，默认为灰色 'grey'
        self.background_color = 'grey'