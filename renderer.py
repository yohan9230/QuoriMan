# LCD에 렌더링 해주는 객체를 정의한 파일
# 미로 등 모든 렌더링 작업은 여기서 진행함
# 반대로 미로를 만들거나, LCD를 직접 사용하지 않음.

# 임의로 정하는 규칙: 미로 칸에 대해서 그림을 그릴때 기준은 픽셀 기준은 왼쪽 상단의 기둥으로 한다.
# 예를 들어서, (0,0) 칸의 렌더링 기준은 왼쪽 상단의 기둥이므로, (self.start_x, self.start_y) 가 된다.

# PIL: 파이썬에서 그림을 만들고, 읽고, 고치고, 저장 할 수 있게 해주는 라이브러리
from PIL import Image, ImageDraw, ImageFont
# 그릴 객체 관련 소스파일 전부 import
from maze import Maze, Direction, Wall, Mode
from player import Player
from item_dropper import ItemDropper
from cursor import Cursor

# 렌더링(그림을 그림)을 하는 객체.
# LCD 조작은 이 객체가 맡지 않음
class Renderer:
    screen_width:int
    screen_height:int
    cell_size:int
    wall_thickness:int
    start_x:int
    start_y:int
    background_color:tuple
    wall_color:tuple
    maze:Maze
    player:Player
    
    start_point_icon:bool
    player_icon:bool
    stick_icon:bool

    player_icon_margin:int
    start_point_icon_margin:int
    stick_icon_margin:int
    
    def __init__(self, maze:Maze, player:Player, item_dropper:ItemDropper, cursor:Cursor):
        self.maze = maze
        self.player = player
        self.item_dropper = item_dropper
        self.cursor = cursor
        
        # -----------------------------------------------------
        # 상수
        # 화면 가로, 세로 크기(픽셀)
        self.screen_width = 240
        self.screen_height = 240
        # 벽 포함 미로 한 칸의 크기
        self.cell_size = 22
        # 한 칸 안에서 차지하는 벽의 두께
        self.wall_thickness = 1
        # 커서 두께
        self.cursor_thickness = 2
        # 정보줄 폰트 크기
        self.info_font_size = 16
        # 타이틀의 게임 제목 줄 폰트 크기
        self.title_header1_font_size = 40
        # 게임 오버의 제목 줄 폰트 크기
        self.gameover_header1_font_size = 30

        # -----------------------------------------------------
        # 아이콘 그리기 여부
        self.start_point_icon:bool = False
        self.player_icon:bool = False
        self.stick_icon:bool = False
        self.exit_icon:bool = False
        self.wildlife_icon:bool = False
        
        # 여백
        self.player_icon_margin:int = None
        self.start_point_icon_margin:int = None
        self.stick_icon_margin:int = None
        self.exit_icon_margin:int = None
        self.wildlife_icon_margin:int = None
        
        # 배경색 및 벽 색
        self.background_color = "black"
        self.wall_color = (255, 255, 255)
        self.fence_color = "orange"
        self.start_point_icon_color = "blue"
        self.cursor_color = (135, 206, 235) # 하늘색
        self.player_icon_color = "red"
        self.stick_icon_color = "brown"
        self.exit_icon_color = "green"
        self.cursor_dir_color = (255, 0, 255)   # 마젠타 색
        self.wildlife_icon_color = "yellow"
        self.title_color = self.background_color
        self.gameover_color = self.background_color
        self.background_grid_wall_color = (40,40,40)    # 타이틀, 게임오버 배경 격자 벽 색
        
        # -----------------------------------------------------
        # 미로 화면
        # 미로 그림 시작 지점. 모든 그림의 시작지점은 왼쪽 상단으로 고정
        self.start_x = 10
        self.start_y = 20
        # 상단 정보줄 텍스트의 시작 지점(첫 글자의 가장 왼쪽/오른쪽, 중간 높이) 설정
        self.info_left_start_pos = (self.start_x, 9)
        self.info_right_start_pos = (self.screen_width - self.start_x - 1, 9)
        # 배경 이미지와 해당 배경위에 그림을 그릴 수 있는 "브러시" 객체 생성
        self.maze_image = Image.new("RGB",(self.screen_width, self.screen_height), self.background_color)
        self.maze_brush = ImageDraw.Draw(self.maze_image)
        # 정보줄 폰트 객체
        self.info_font = ImageFont.load_default(size = self.info_font_size)
        
        # -----------------------------------------------------
        # 타이틀 화면
        # 타이틀 화면 이미지를 만듬
        self.title_image = Image.new("RGB", (self.screen_width, self.screen_height), self.title_color)
        self.title_brush = ImageDraw.Draw(self.title_image)
        
        # 타이틀 폰트 텍스트 객체
        self.title_header1_font = ImageFont.load_default(size = self.title_header1_font_size)
        # 타이틀 제목 줄 텍스트의 시작 지점(문장 전체의 중앙 지점)
        self.title_header1_mid_pos = ((self.screen_width / 2), ((self.screen_height / 2) - (self.title_header1_font_size / 2)))
        # 타이틀 정보 줄 텍스트의 시작 지점(문장 전체의 중앙 지점)
        self.title_info_mid_pos = ((self.screen_width/2), ((self.screen_height/2) + (self.info_font_size/2)))

        # -----------------------------------------------------
        # 게임 오버 화면
        # 게임 오버 화면 이미지를 만듬
        self.gameover_image = Image.new("RGB", (self.screen_width, self.screen_height), self.gameover_color)
        self.gameover_brush = ImageDraw.Draw(self.gameover_image)

        # 게임 오버 폰트 텍스트 객체
        self.gameover_header1_font = ImageFont.load_default(size = self.gameover_header1_font_size)
        # 게임 오버 화면의 제목 줄 텍스트의 시작 지점(문장 전체의 중앙 지점)
        self.gameover_header1_mid_pos = ((self.screen_width / 2), ((self.screen_height / 2) - (self.title_header1_font_size / 2)))
        # 게임 오버 텍스트 위에 있을 정보 텍스트의 시작 지점(문장 전체의 중앙 지점)
        self.gameover_info0_mid_pos = ((self.screen_width / 2), ((self.screen_height / 2) - (self.title_header1_font_size / 2 ) * 2 - (self.info_font_size / 2)))
        # 게임 오버 화면의 정보 첫번째 줄 텍스트의 시작 지점(문장 전체의 중앙 지점)
        self.gameover_info1_mid_pos = ((self.screen_width/2), ((self.screen_height/2) + (self.info_font_size/2)))
        # 게임 오버 화면의 정보 두번째 줄 텍스트의 시작 지점(문장 전체의 중앙 지점)
        self.gameover_info2_mid_pos = ((self.screen_width/2), ((self.screen_height/2) + (self.info_font_size/2) * 3))
        # 게임 오버 화면의 최고 기록 정보 첫번째 줄 텍스트의 시작 지점(문장 전체의 가장 오른쪽 아래 지점. 화면상 가장 아래 문장)
        self.gameover_highest_record_info1_right_pos = (self.screen_width-1, self.screen_height-1)
        # 게임 오버 화면의 최고 기록 정보 두번째 줄 텍스트의 시작 지점(문장 전체의 가장 오른쪽 아래 지점. 화면상 아래에서 두번째 문장)
        self.gameover_highest_record_info2_right_pos = (self.screen_width-1, self.screen_height - 1 - (self.info_font_size/2) * 3)
        
    # 각종 아이콘의 색을 변경하는 함수
    def set_icon_color(self, background_color = (0,0,0), wall_color = (255, 255, 255), fence_color = "orange", start_point_icon_color = "blue", cursor_color = (135, 206, 235), player_icon_color = "red", stick_icon_color = "brown", exit_icon_color = "green", cursor_dir_color = (255, 0, 255), wildlife_icon_color = "yellow"):
        """각종 아이콘의 색을 변경하는 함수"""
        self.background_color = background_color
        self.wall_color = wall_color
        self.fence_color = fence_color
        self.start_point_icon_color = start_point_icon_color
        self.cursor_color = cursor_color
        self.player_icon_color = player_icon_color
        self.stick_icon_color = stick_icon_color
        self.exit_icon_color = exit_icon_color
        self.cursor_dir_color = cursor_dir_color
        self.wildlife_icon_color = wildlife_icon_color
      
    # 각 렌더링 객체를 그릴지 설정하는 함수
    def set_rendering_icons(self, draw_start_point_icon:bool, draw_player:bool, draw_stick:bool, draw_exit:bool, draw_wildlife:bool):
        """각 렌더링 객체를 그릴지 설정하는 함수"""
        self.start_point_icon = draw_start_point_icon
        self.player_icon = draw_player
        self.stick_icon = draw_stick
        self.exit_icon = draw_exit
        self.wildlife_icon = draw_wildlife
    
    # 각 렌더링 해야하는 객체의 여백을 설정하는 함수
    def set_rendering_icons_margin(self, start_point_icon_margin:int, player_icon_margin:int, stick_icon_margin:int, exit_icon_margin:int, wildlife_icon_margin:int):
        """각 렌더링 해야하는 객체의 여백을 설정하는 함수"""
        self.start_point_icon_margin = start_point_icon_margin
        self.player_icon_margin = player_icon_margin
        self.stick_icon_margin = stick_icon_margin
        self.exit_icon_margin = exit_icon_margin
        self.wildlife_icon_margin = wildlife_icon_margin
        
    # (row, col) 위치의 미로 칸의 렌더링 기준점(왼쪽 상단 기둥)의 좌표를 리스트로 반환
    def find_pillar_anchor_point(self, row:int, col:int):
        """(row, col) 위치의 미로 칸의 렌더링 기준점(왼쪽 상단 기둥)의 좌표를 리스트로 반환"""
        return [self.start_x + self.cell_size*col, self.start_y + self.cell_size * row]
    
    # (row, col) 위치의 미로 칸의 벽 제외 내부 렌더링 기준점의 좌표를 리스트로 반환
    def find_inner_anchor_point(self, row:int, col:int, margin:int = 0):
        """(row, col) 위치의 미로 칸의 벽 제외 내부 렌더링 기준점의 좌표를 리스트로 반환"""
        pillar_anchor_point = self.find_pillar_anchor_point(row, col)
        return [pillar_anchor_point[0] + self.wall_thickness + margin, 
                pillar_anchor_point[1] + self.wall_thickness + margin]
    
    # 불가능한 시작/끝 좌표가 없는지 확인하는 함수. 문제 없을시 True 반환
    def is_point_calculation_correct(self, points:list):
        """불가능한 시작/끝 좌표가 없는지 확인하는 함수. 문제 없을시 True 반환"""
        [start_x, start_y, end_x, end_y] = points
        if start_x > end_x or start_y > end_y:
            return False
        return True
    
    # 미로 한칸의 상단 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수
    def return_up_wall_points(self, pillar_anchor:list):
        """미로 한칸의 상단 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수"""
        start_x = pillar_anchor[0]
        start_y = pillar_anchor[1]
        end_x = pillar_anchor[0] + self.cell_size - 1
        end_y = pillar_anchor[1] + self.wall_thickness - 1
        points = [start_x, start_y, end_x, end_y]
        if self.is_point_calculation_correct(points):
            return points
        else:
            raise RuntimeError("Renderer: 상단 벽 렌더링 좌표가 잘못 계산되었습니다.")
    
    # 미로 한칸의 우측 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수
    def return_right_wall_points(self, pillar_anchor:list):
        """미로 한칸의 우측 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수"""
        start_x = pillar_anchor[0]+self.cell_size-1-(self.wall_thickness-1)
        start_y = pillar_anchor[1]
        end_x = pillar_anchor[0]+self.cell_size-1
        end_y = pillar_anchor[1]+self.cell_size-1
        points = [start_x, start_y, end_x, end_y]
        if self.is_point_calculation_correct(points):
            return points
        else:
            raise RuntimeError("Renderer: 우측 벽 렌더링 좌표가 잘못 계산되었습니다.")
    
    # 미로 한칸의 하단 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수
    def return_down_wall_points(self, pillar_anchor:list):
        """미로 한칸의 하단 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수"""
        start_x = pillar_anchor[0]
        start_y = pillar_anchor[1]+self.cell_size-1-(self.wall_thickness-1)
        end_x = pillar_anchor[0]+self.cell_size-1
        end_y = pillar_anchor[1]+self.cell_size-1
        points = [start_x, start_y, end_x, end_y]
        if self.is_point_calculation_correct(points):
            return points
        else:
            raise RuntimeError("Renderer: 하단 벽 렌더링 좌표가 잘못 계산되었습니다.")
    
    # 미로 한칸의 좌측 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수
    def return_left_wall_points(self, pillar_anchor:list):
        """미로 한칸의 좌측 벽의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수"""
        start_x = pillar_anchor[0]
        start_y = pillar_anchor[1]
        end_x = pillar_anchor[0]+(self.wall_thickness-1)
        end_y = pillar_anchor[1]+self.cell_size-1
        points = [start_x, start_y, end_x, end_y]
        if self.is_point_calculation_correct(points):
            return points
        else:
            raise RuntimeError("Renderer: 좌측 벽 렌더링 좌표가 잘못 계산되었습니다.")
    
    # 벽 내부 공간의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수
    def return_inner_cell_points(self, pillar_anchor:list, margin:int = 0):
        """벽 내부 공간의 좌측 상단, 우측 하단의 좌표를 구하여 반환하는 함수"""
        start_x = pillar_anchor[0] + self.wall_thickness + margin
        start_y = pillar_anchor[1] + self.wall_thickness + margin
        end_x = pillar_anchor[0] + (self.cell_size-1) - self.wall_thickness - margin
        end_y = pillar_anchor[1] + (self.cell_size-1) - self.wall_thickness - margin
        inner_points = [start_x, start_y, end_x, end_y]
        if self.is_point_calculation_correct(inner_points):
            return inner_points
        else:
            raise RuntimeError("Renderer: 벽을 제외한 내부 공간의 렌더링 좌표가 잘못 계산되었습니다.")
    
    # row, col 칸에서 상/하/좌/우 벽을 렌더링 하는 함수. 벽 없으면 색칠 안함. 방향 지정시 해당 벽만 렌더링함
    def draw_wall(self, row:int, col:int, dir:Direction = None):
        """row, col 칸에서 상/하/좌/우 벽을 렌더링 하는 함수. 벽 없으면 색칠 안함. 방향 지정시 해당 벽만 렌더링함"""
        # 특정 방향을 지정하지 않았다면, 모든 방향에 대해 벽 렌더링 수행
        pillar_anchor = self.find_pillar_anchor_point(row, col)
        match dir:
            case None:
                for d in Direction:
                    self.draw_wall(row, col, d)
            case Direction.UP:
                if self.maze.is_there_wall(row, col, Direction.UP) == Wall.WALL: 
                    self.maze_brush.rectangle(self.return_up_wall_points(pillar_anchor), fill = self.wall_color)
                elif self.maze.is_there_wall(row, col, Direction.UP) == Wall.FENCE:
                    self.maze_brush.rectangle(self.return_up_wall_points(pillar_anchor), fill = self.fence_color)
            case Direction.RIGHT:
                if self.maze.is_there_wall(row, col, Direction.RIGHT) == Wall.WALL: 
                    self.maze_brush.rectangle(self.return_right_wall_points(pillar_anchor), fill = self.wall_color)
                elif self.maze.is_there_wall(row, col, Direction.RIGHT) == Wall.FENCE:
                    self.maze_brush.rectangle(self.return_right_wall_points(pillar_anchor), fill = self.fence_color)
            case Direction.DOWN:
                if self.maze.is_there_wall(row, col, Direction.DOWN) == Wall.WALL: 
                    self.maze_brush.rectangle(self.return_down_wall_points(pillar_anchor), fill = self.wall_color)
                elif self.maze.is_there_wall(row, col, Direction.DOWN) == Wall.FENCE:
                    self.maze_brush.rectangle(self.return_down_wall_points(pillar_anchor), fill = self.fence_color)
            case Direction.LEFT:
                if self.maze.is_there_wall(row, col, Direction.LEFT) == Wall.WALL: 
                    self.maze_brush.rectangle(self.return_left_wall_points(pillar_anchor), fill = self.wall_color)
                elif self.maze.is_there_wall(row, col, Direction.LEFT) == Wall.FENCE:
                    self.maze_brush.rectangle(self.return_left_wall_points(pillar_anchor), fill = self.fence_color)
            case _:
                raise ValueError("Renderer: 렌더링 할 수 없는 벽 방향입니다.")

    # -----------------------------------------------------

    # 플레이어를 렌더링 하는 함수
    def _draw_player(self):
        """플레이어를 렌더링 하는 함수"""
        pillar_anchor_point = self.find_pillar_anchor_point(self.player.current_row, self.player.current_col)
        inner_points = self.return_inner_cell_points(pillar_anchor_point, margin = self.player_icon_margin)
        self.maze_brush.ellipse(inner_points, fill = self.player_icon_color)
    
    # tuple(row, col)에서 막대기를 렌더링 하는 함수. 혹은 모든 막대기를 렌더링 함
    def _draw_stick(self, pos:tuple = None):
        """막대기를 렌더링 하는 함수"""
        if pos == None:
            if self.item_dropper.stick_points == None:
                raise RuntimeError("Renderer: ItemDropper: 막대기 위치를 전달받지 못해 막대기를 렌더링 할 수 없습니다.")
            for point in self.item_dropper.stick_points:
                self._draw_stick(point)
        else:
            (row, col) = pos
            if not (type(row) == int and type(col) == int):
                raise ValueError("Rendere: 잘못된 좌표값")
            pillar_anchor = self.find_pillar_anchor_point(row, col)
            inner_points = self.return_inner_cell_points(pillar_anchor = pillar_anchor, margin = self.stick_icon_margin)
            self.maze_brush.ellipse(inner_points, fill = self.stick_icon_color)
    
    # 미로 생성 시작지점에 시작 지점 전용 사각형을 그림. 반환값 없음
    def _draw_start_point_icon(self):
        """미로 생성 시작지점에 파란색 사각형을 그림. 반환값 없음"""
        pillar_anchor = self.find_pillar_anchor_point(self.maze.start_row, self.maze.start_col)
        points = self.return_inner_cell_points(pillar_anchor, margin=self.start_point_icon_margin)
        self.maze_brush.rectangle(points, fill = self.start_point_icon_color)
    
    # 출구를 렌더링 하는 함수.
    def _draw_exit(self):
        """출구를 렌더링 하는 함수"""
        point = self.maze.exit_point
        pillar_anchor = self.find_pillar_anchor_point(point[0], point[1])
        inner_points = self.return_inner_cell_points(pillar_anchor = pillar_anchor, margin = self.exit_icon_margin)
        self.maze_brush.rectangle(inner_points, fill = self.exit_icon_color)
    
    # 커서를 렌더링 하는 함수.
    def _draw_cursor(self):
        """커서를 렌더링 하는 함수"""
        point = self.cursor.current_point
        pillar_anchor = self.find_pillar_anchor_point(point[0], point[1])
        self.maze_brush.rectangle(self.return_inner_cell_points(pillar_anchor = pillar_anchor), outline = self.cursor_color, width = self.cursor_thickness)

    # 커서의 방향을 렌더링 하는 함수(방향 선택 모드일때만 그려짐)
    def _draw_cursor_dir(self):
        """커서의 방향을 렌더링 하는 함수(방향 선택 모드일때만 그려짐)"""
        point = self.cursor.current_point
        pillar_anchor = self.find_pillar_anchor_point(point[0], point[1])
        # 울타리 반대편도 커서 방향 그림에 포함. 하나만 하면 너무 얇아서.
        other_side_pillar_anchor = self.find_pillar_anchor_point(point[0] + self.maze.DIR_ROW[self.cursor.current_dir], point[1] + self.maze.DIR_COL[self.cursor.current_dir])
        
        # 커서의 현재 방향에 따라 커서 방향쪽으로 임시 벽 그림을 그림
        match self.cursor.current_dir:
            case Direction.UP:
                self.maze_brush.rectangle(self.return_up_wall_points(pillar_anchor = pillar_anchor), fill = self.cursor_dir_color)
                self.maze_brush.rectangle(self.return_down_wall_points(pillar_anchor = other_side_pillar_anchor), fill = self.cursor_dir_color)
            case Direction.RIGHT:
                self.maze_brush.rectangle(self.return_right_wall_points(pillar_anchor = pillar_anchor), fill = self.cursor_dir_color)
                self.maze_brush.rectangle(self.return_left_wall_points(pillar_anchor = other_side_pillar_anchor), fill = self.cursor_dir_color)
            case Direction.DOWN:
                self.maze_brush.rectangle(self.return_down_wall_points(pillar_anchor = pillar_anchor), fill = self.cursor_dir_color)
                self.maze_brush.rectangle(self.return_up_wall_points(pillar_anchor = other_side_pillar_anchor), fill = self.cursor_dir_color)
            case Direction.LEFT:
                self.maze_brush.rectangle(self.return_left_wall_points(pillar_anchor = pillar_anchor), fill = self.cursor_dir_color)
                self.maze_brush.rectangle(self.return_right_wall_points(pillar_anchor = other_side_pillar_anchor), fill = self.cursor_dir_color)
        
    # 쳐다보는 방향까지 고려하여, 삼각형의 좌표를 반환하는 함수
    def return_triangle_pos_with_facing_dir(self, point:tuple, dir:Direction, margin:int):
        """쳐다보는 방향까지 고려하여, 삼각형의 좌표를 반환하는 함수"""
        pillar_anchor = self.find_pillar_anchor_point(point[0], point[1])
        # [start_x, start_y, end_x, end_y]
        [start_x, start_y, end_x, end_y] = self.return_inner_cell_points(pillar_anchor = pillar_anchor, margin = margin)
        
        # start_x, start_y
        left_up = (start_x, start_y)
        
        # end_x, start_y
        right_up = (end_x, start_y)
        
        # end_x, end_y
        right_down = (end_x, end_y)
        
        # start_x, end_y
        left_down = (start_x, end_y)
        
        mid_upside = ((start_x + end_x)/2, start_y)
        mid_rightside = (end_x, (start_y + end_y)/2)
        mid_downside = ((start_x + end_x)/2, end_y)
        mid_leftside = ((start_x, (start_y + end_y)/2))
        
        match dir:
            case Direction.UP:
                return [mid_upside, left_down, right_down]
            case Direction.RIGHT:
                return [mid_rightside, left_up, left_down]
            case Direction.DOWN:
                return [mid_downside, left_up, right_up]
            case Direction.LEFT:
                return [mid_leftside, right_up, right_down]
    
    # 곰을 그리는 함수
    def _draw_bear(self):
        """곰을 그리는 함수"""
        for wildlife in self.maze.wildlife_list:
            points = self.return_triangle_pos_with_facing_dir(point = wildlife.current_point, dir = wildlife.facing, margin = self.wildlife_icon_margin)
            self.maze_brush.polygon(points, fill = self.wildlife_icon_color)
    # -----------------------------------------------------
    # 최종적으로 모든 칸의 벽을 렌더링 하도록 하는 함수. LCD 출력은 안함. maze_image 이미지 반환
    def draw_maze(self):
        """- 최종적으로 모든 칸의 벽을 렌더링 하는 함수. 
        - LCD 출력은 안함. 
        - maze_image 이미지 반환"""
        # 배경을 그리기 전, 기본 배경으로 초기화
        self.maze_brush.rectangle((0, 0, self.screen_width-1, self.screen_height-1), self.background_color)
        maze_size = self.maze.maze_size
        for row in range(maze_size):
            for col in range(maze_size):
                self.draw_wall(row, col)
        # 그리는 순서: 시작 지점 -> 출구 -> 막대기 -> 플레이어 -> 야생동물 -> 커서
        if self.start_point_icon: self._draw_start_point_icon()
        if self.exit_icon: self._draw_exit()
        if self.stick_icon: self._draw_stick()
        if self.player_icon: self._draw_player()
        if self.wildlife_icon: self._draw_bear()
        
        # 현 모드에 따라서 커서 및 커서 방향까지 그림
        if self.maze.mode == Mode.SELECT:
            self._draw_cursor()
        elif self.maze.mode == Mode.DIR:
            self._draw_cursor()
            self._draw_cursor_dir()
            
        # 모든 그림을 그린 다음, 마지막에 상단 정보줄을 그림
        ## 왼쪽정렬: 스테이지 번호 및 점수출력
        self.maze_brush.text(self.info_left_start_pos, f"Stage: {self.maze.stage}", fill = "white", font = self.info_font, anchor = "lm")
        ## 오른쪽 정렬: 현 막대기 소지 개수 출력
        self.maze_brush.text(self.info_right_start_pos, f"Stick: {self.player.stick_num}", fill = "white", font = self.info_font, anchor = "rm")
        return self.maze_image
    
    # 타이틀 및 게임 오버 화면에서 배경으로 쓸 격자를 그리는 함수
    def _draw_background_grid(self, brush:ImageDraw):
        """타이틀 및 게임 오버 화면에서 배경으로 쓸 격자를 그리는 함수"""
        brush.rectangle((0, 0, self.screen_width-1, self.screen_height-1), self.background_color)
        
        for row in range(self.maze.maze_size):
            for col in range(self.maze.maze_size):
                pillar_anchor = self.find_pillar_anchor_point(row, col)
                brush.rectangle(self.return_up_wall_points(pillar_anchor), fill = self.background_grid_wall_color)
                brush.rectangle(self.return_right_wall_points(pillar_anchor), fill = self.background_grid_wall_color)
                brush.rectangle(self.return_down_wall_points(pillar_anchor), fill = self.background_grid_wall_color)
                brush.rectangle(self.return_left_wall_points(pillar_anchor), fill = self.background_grid_wall_color)

    # -----------------------------------------------------
    
    # 타이틀 화면을 그리는 함수
    def draw_title(self):
        """타이틀을 그리는 함수"""
        self._draw_background_grid(self.title_brush)
        self.title_brush.text(self.title_header1_mid_pos, f"QuoriMan", fill = "yellow", font = self.title_header1_font, anchor = "mm")
        self.title_brush.text(self.title_info_mid_pos, f"press #5 to start", font = self.info_font, anchor = "mm")
        return self.title_image
    
    # 게임 오버 화면을 그리는 함수
    def draw_gameover(self, highest_score:int, highest_stage:int):
        """게임 오버 화면을 그리는 함수"""
        self._draw_background_grid(self.gameover_brush)
        self.gameover_brush.text(self.gameover_info0_mid_pos, f"press #5 to restart", fill = "red", font = self.info_font, anchor = "mm")
        self.gameover_brush.text(self.gameover_header1_mid_pos, f"GameOver", fill = "yellow", font = self.gameover_header1_font, anchor = "mm")
        self.gameover_brush.text(self.gameover_info1_mid_pos, f"Stage: {self.maze.stage}", font = self.info_font, anchor = "mm")
        self.gameover_brush.text(self.gameover_info2_mid_pos, f"Score(stick collect): {self.player.score}", font = self.info_font, anchor = "mm")
        
        self.gameover_brush.text(self.gameover_highest_record_info1_right_pos, f"Highest Score: {highest_score}", font = self.info_font, anchor = "rd")
        self.gameover_brush.text(self.gameover_highest_record_info2_right_pos, f"Highest Stage: {highest_stage}", font = self.info_font, anchor = "rd")
        return self.gameover_image

# -----------------------------------------------------
# LCD에 직접 미로를 띄움

if __name__ == "__main__":
    from maze_generator import MazeGenerator
    from maze_braider import MazeBraider
    from lcd_controller import LCD
    
    stick_num = 1
    
    # -----------------------------------------------------
    maze_size = int(input("미로 크기 입력: "))
    maze = Maze(maze_size)
    start_row, start_col = map(int, input("시작 행, 열 번호 입력(범위: [0,0]~[미로크기-1,미로크기-1], 띄어쓰기로 구분): ").split())
    maze_generator = MazeGenerator(maze = maze, start_row = start_row, start_col = start_col)
    if maze_generator.generate_maze():
        print("MazeGenerator: 미로 생성 성공")
    
    maze_braider = MazeBraider(maze)
    if maze_braider.braid_maze():
        if maze_braider.check_there_is_no_dead_end():
            print("MazeBraider: 막다른 길 제거 성공")
        else:
            print("MazeBraider: 막다른 길 제거 실패")
    
    maze.place_player_and_exit()
    
    player = Player(maze = maze)
    
    item_dropper = ItemDropper(stage_stick_num = stick_num, player = player, maze = maze)
    item_dropper.decide_stick_pos(stick_num)
    
    maze_renderer = Renderer(maze = maze, player = player, item_dropper = item_dropper)
    maze_renderer.set_rendering_icons(draw_start_point_icon=True, draw_player=True, draw_stick=True, draw_exit = True)
    maze_renderer.set_rendering_icons_margin(start_point_icon_margin = 0, player_icon_margin = 2, stick_icon_margin = 7, exit_icon_margin = 0)
    maze_image = maze_renderer.draw_maze()
    
    # 렌더링한 이미지를 LCD에 출력하기 위한 LCD 객체 생성
    lcd_controller = LCD()
    lcd_controller.show_the_image(maze_image)