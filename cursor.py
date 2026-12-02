# 미로의 모드가 칸 선택/방향 선택 모드일때 플레이어가 조작하는 커서의 객체를 정의한 파일
from maze import Maze, Direction

# 커서 객체를 정의한 클래스
class Cursor:
    maze:Maze
    
    def __init__(self, maze):
        self.maze = maze
        # 커서의 현 위치와 방향을 객체에 저장함
        self.current_point:tuple = None
        self.current_dir:Direction = Direction.UP
    
    # 생성자에서 작업을 똑같이 진행함
    def reset(self):
        """생성자에서 작업을 똑같이 진행함"""
        self.current_point = None
        self.current_dir = Direction.UP
    
    # 커서를 point로 옮김
    def point_set(self, point:tuple):
        """- 커서를 point로 옮김"""
        self.current_point = point
    
    # 커서의 위치를 지정된 방향으로 옮김
    def move(self, dir:Direction):
        """- 커서의 위치를 지정된 방향으로 옮김.
        - 미로 밖이면 옮기지 않고 False 반환, 옮기면 True 반환"""
        next_row = self.current_point[0] + self.maze.DIR_ROW[dir]
        next_col = self.current_point[1] + self.maze.DIR_COL[dir]
        
        if self.maze.out_of_maze(next_row, next_col):
            return False
        else:
            self.current_point = (next_row, next_col)
            return True
    
    # 커서의 방향을 설정함
    def set_dir(self, dir:Direction):
        """커서의 방향을 설정함"""
        self.current_dir = dir