# 각종 모듈화된 객체들을 이곳에 모아서 최종적으로 실행하는 파이썬 파일. 이곳에서 게임이 돌아갈 것임.
from maze import Maze, Direction, Mode
from maze_generator import MazeGenerator
from maze_braider import MazeBraider
from player import Player
from item_dropper import ItemDropper
from cursor import Cursor
from wildlife import WildLife, Bear, GoalPointType

from lcd_controller import LCD
from renderer import Renderer
from input_observer import InputObserver

import time
import random

# 터미널 출력 여부(디버깅용)
print_terminal_debugging = False

# -----------------------------------------------------
# 변경 가능한 상수

## 미로 크기
maze_size = 10
## 처음 시작 시 플레이어가 바라보는 방향
player_start_facing = Direction.UP
## 야생동물 가두기 허용 여부
## 못 가두게 되면 너무 난이도가 어려워짐. 또한 벽을 세울 수 없는 곳이 너무 많아짐
can_bind_wildlife = True

## 스테이지별로 드랍되는 재료(막대기) 개수 설정
stick_num = 15

## 울타리 하나당 막대기 소모 개수
need_stick_num = 4

## 렌더링 항목 그릴지 여부
draw_start_point_icon = False
draw_player = True
draw_stick = True
draw_exit = True
draw_wildlife = True

# 렌더링 아이콘 색
background_color = (0,0,0)
wall_color = (255, 255, 255)
fence_color = "orange"
start_point_icon_color = "blue"
cursor_color = (135, 206, 235)

player_icon_color = "red"
stick_icon_color = "brown"
exit_icon_color = "green"
cursor_dir_color = (255, 0, 255)
wildlife_icon_color = "yellow"

## 렌더링 아이콘마다 여백 값
start_point_icon_margin = 0
player_icon_margin = 2
stick_icon_margin = 7
exit_icon_margin = 0
wildlife_icon_margin = 2

#야생동물 관련
## 곰 한마리 스폰되는 스테이지 범위
one_wildlife_stage = 1

## 곰 두마리 스폰되는 스테이지 범위
## 해당 스테이지 다음부터 3마리씩 스폰됨
two_wildlife_stage = 4

## 야생동물의 목표 지점을 플레이어와 몇칸 멀리 둘지
wildlife_tracking_distance = 4

# -----------------------------------------------------

# 최고점수와 스테이지 기록
highest_score = 0
highest_stage = 1

# maze를 초기화 하는 함수
def initialize_maze(maze:Maze, player:Player, maze_generator:MazeGenerator, maze_braider:MazeBraider, item_dropper:ItemDropper, maze_renderer:Renderer, cursor:Cursor, wildlife:WildLife, first_using:bool):
    """- 기존 maze 객체를 격자수준부터 다시 만듬.
    - 플레이어 시작 위치, 막대기 위치 등등 모두 초기화
    - 플레이어 객체는 건들지 않음"""
        # 미로 초기화가 첫 호출이라면
    if first_using:
        # 미로에서 야생동물을 가둘 수 있는지 여부 설정
        maze.can_bind_wildlife = can_bind_wildlife
        # 각 아이콘별로 그릴지 여부를 설정
        maze_renderer.set_rendering_icons(
            draw_start_point_icon = draw_start_point_icon, 
            draw_player = draw_player, 
            draw_stick = draw_stick,
            draw_exit = draw_exit,
            draw_wildlife = draw_wildlife)
        # 각 아이콘별 여백 설정
        maze_renderer.set_rendering_icons_margin(
            start_point_icon_margin = start_point_icon_margin,
            player_icon_margin = player_icon_margin,
            stick_icon_margin = stick_icon_margin,
            exit_icon_margin = exit_icon_margin,
            wildlife_icon_margin = wildlife_icon_margin)
        # 각 아이콘별 색 설정
        maze_renderer.set_icon_color(
            background_color = background_color,
            wall_color = wall_color,
            fence_color = fence_color,
            start_point_icon_color = start_point_icon_color,
            cursor_color = cursor_color,
            player_icon_color = player_icon_color,
            stick_icon_color = stick_icon_color,
            exit_icon_color = exit_icon_color,
            cursor_dir_color = cursor_dir_color,
            wildlife_icon_color = wildlife_icon_color
        )
    while True: # 미로에 브릿지가 없을때까지 무한 미로 생성
        maze.reset()
        
        maze_generator.reset()
        maze_generator.generate_maze()
        
        maze_braider.reset()
        # 막다른 길을 찾고, 해당 막다른 길의 벽 방향을 리스트로 저장함
        maze_braider.find_end_pos_and_wall_dir()
        # 막다른 길 후보를 섞음
        maze_braider.shuffle_dir_list()
        
        # 막다른 길 제거
        maze_braider.braid_maze()

        item_dropper.reset()
        cursor.reset()
        
        if not maze.have_bridge():
            break
    
    # 플레이어와 출구의 시작 위치 랜덤으로 정해짐(플레이어와 출구의 위치는 항상 정 반대편 면임)
    maze.place_player_and_exit()
    
    # 플레이어의 시작 위치에 플레이어를 둠
    player.stand_player_start_point(maze.player_start_point)
    # 미로에 야생동물이 스폰되는 위치를 저장한 리스트를 새롭게 뽑음
    wildlife.find_candidate_spawn_points()
    
    wildlife_goal_point_type_list = []
    for elem in GoalPointType:
        wildlife_goal_point_type_list.append(elem)
    
    random.shuffle(wildlife_goal_point_type_list)
    
    if maze.stage <= one_wildlife_stage:
        maze.wildlife_list.append(Bear(maze = maze, player = player, tracking_distance = wildlife_tracking_distance))
    elif maze.stage > one_wildlife_stage and maze.stage <= two_wildlife_stage:
        maze.wildlife_list.append(Bear(maze = maze, player = player, tracking_distance = wildlife_tracking_distance))
        maze.wildlife_list.append(Bear(maze = maze, player = player, tracking_distance = wildlife_tracking_distance))
    else:
        maze.wildlife_list.append(Bear(maze = maze, player = player, tracking_distance = wildlife_tracking_distance))
        maze.wildlife_list.append(Bear(maze = maze, player = player, tracking_distance = wildlife_tracking_distance))
        maze.wildlife_list.append(Bear(maze = maze, player = player, tracking_distance = wildlife_tracking_distance))
    
    for wildlife in maze.wildlife_list:
        wildlife.set_goal_point_kind(goal_type = wildlife_goal_point_type_list.pop(0))

    # 미로의 모든 야생동물에 대해서 야생동물의 스폰 위치를 결정하고 스폰시킴(렌더링 X)
    for wildlife in maze.wildlife_list:
        wildlife.determine_spawn_point_and_spawn()
        # 이번에 추가한 위치를 다른 야생동물 스폰위치로 설정되지 못하도록 야생동물 스폰 좌표 후보 리스트에서 뺌
        maze.candidate_wildlife_spawn_point.remove(wildlife.current_point)    

    # 막대기 위치 결정
    item_dropper.decide_stick_pos()

def main():
    # 렌더링한 이미지를 LCD에 출력하기 위한 LCD 객체 생성
    lcd_controller = LCD()
    # 라즈베리 파이의 입력 신호를 받는 객체 생성
    signal_observer = InputObserver()

    # 게임을 완전히 새롭게 시작할때마다 객체를 그냥 처음부터 다시 만듬. LCD 관련은 다시 만들지 않음
    while True:
        maze = Maze(maze_size)
        maze_generator = MazeGenerator(maze = maze)
        maze_braider = MazeBraider(maze)

        # 칸 선택하는 커서 객체 생성
        cursor = Cursor(maze = maze)

        # 플레이어 객체 생성
        player = Player(maze, facing = player_start_facing)

        # 야생동물 객체 생성
        wildlife = WildLife(maze, player, tracking_distance = wildlife_tracking_distance)

        # 아이템 드롭퍼 객체 생성
        item_dropper = ItemDropper(stick_num, player, maze)

        # 렌더링 객체 생성
        maze_renderer = Renderer(maze = maze, player = player, item_dropper = item_dropper, cursor = cursor)

        # 터미널 디버깅 기능이 켜져있다면 import 및 객체 생성
        if print_terminal_debugging:
            from terminal_debugger import TerminalDebugger
            terminal_debugger = TerminalDebugger(maze = maze, player = player)

        # -----------------------------------------------------
        # 게임 시작 부분
        while True:
            game_over:bool = False

            # 미로 최초 초기화
            initialize_maze(
                maze = maze, 
                player = player,
                maze_generator = maze_generator, 
                maze_braider = maze_braider, 
                item_dropper = item_dropper, 
                maze_renderer = maze_renderer,
                wildlife = wildlife,
                cursor = cursor,
                first_using = True)
            
            # 타이틀을 출력함
            lcd_controller.show_the_image(maze_renderer.draw_title())

            # 5번 버튼을 감지하면 타이틀에서 게임 시작으로 넘어감
            while True:
                if signal_observer.check_five_button_pressed():
                    maze.mode = Mode.MOVE
                    break
                time.sleep(0.02)

            # 스테이지 시작 및 무한 반복
            while not game_over:
                # 미로 이미지를 새로고침 및 LCD에 출력함
                lcd_controller.show_the_image(maze_renderer.draw_maze())

                if print_terminal_debugging:
                    print("-----------------")
                    terminal_debugger.print_stage_num()

                # 입력을 주기적으로 감지
                while not game_over:
                    lcd_controller.show_the_image(maze_renderer.draw_maze())
                    time.sleep(0.02)
                    # 미로의 모드에 따라 입력의 역할이 달라짐.
                    match maze.mode:
                        # 미로의 모드가 움직이기라면...
                        case Mode.MOVE:
                            # 조이스틱의 움직임이 감지되면(방향 변경이 감지되면) 플레이어 이동
                            if signal_observer.check_direction_changed():
                                    # 플레이어가 움직일수 있다면 움직임
                                    if player.move(signal_observer.current_direction):
                                        # 움직이고 나서, 막대기가 있다면 플레이어 막대기 카운트 + 1
                                        if item_dropper.remove_stick():
                                            player.stick_num += 1
                                            player.score += 1

                                        # 미로에 있는 모든 야생동물에 대해서 우선 플레이어가 움직여서 본인과 마주쳤는지 확인
                                        for wild_life in maze.wildlife_list:
                                            # 만약 플레이어가 스스로 야생동물과 마주쳤다면 게임 오버
                                            if wild_life.is_encounter_player():
                                                game_over = True
                                                break
                                            # 아직 마주치지 않았다면 해당 야생동물은 한턴 이동함
                                            wild_life.progress_one_turn()
                                            # 야생동물 이동 후에 플레이어와 마주쳤다면 게임 오버
                                            if wild_life.is_encounter_player():
                                                game_over = True
                                                break
                                            
                                        if game_over: break

                                        maze.turn += 1

                                        # 터미널 디버깅 기능이 켜져있다면
                                        if print_terminal_debugging:
                                            # 턴수 출력
                                            terminal_debugger.print_turn_count()
                                            # 플레이어의 막대기 수 출력
                                            terminal_debugger.print_player_stick_num()
                                            # 플레이어의 점수 출력
                                            terminal_debugger.print_player_score()

                            # 5버튼이 눌린것이 감지되면 칸 선택 모드로 변경
                            elif signal_observer.check_five_button_pressed():
                                maze.mode = Mode.SELECT
                                # 커서의 시작 지점을 플레이어의 현 좌표로 설정
                                cursor.point_set((player.current_row, player.current_col))
                                if print_terminal_debugging:
                                    print("Mode: 칸 선택 모드로 전환")

                            # 플레이어가 출구에 도착한 상태에서 6번 버튼을 누르면 다음 스테이지로 넘어감
                            elif signal_observer.check_six_button_pressed():
                                if player.is_player_arrived_exit():
                                    maze.stage +=1
                                    break
                                
                        # 미로의 모드가 칸 선택이라면...
                        case Mode.SELECT:
                            if signal_observer.check_five_button_pressed():
                                maze.mode = Mode.DIR
                                if print_terminal_debugging:
                                    print("Mode: 방향 선택 모드로 전환")

                            elif signal_observer.check_six_button_pressed():
                                maze.mode = Mode.MOVE
                                if print_terminal_debugging:
                                    print("Mode: 이동 모드로 전환")

                            elif signal_observer.check_direction_changed():
                                # 커서를 조이스틱 방향으로 이동시킴
                                cursor.move(signal_observer.current_direction)

                        # 미로의 모드가 방향 설정이라면...
                        case Mode.DIR:
                            if signal_observer.check_direction_changed():
                                cursor.set_dir(signal_observer.current_direction)

                            # 5번 버튼이 눌리면 울타리 설치 시도
                            elif signal_observer.check_five_button_pressed():
                                # 플레이어의 막대기 개수가 울타리 세우기에 필요한 막대기 수보다 많은지 확인
                                if player.stick_num >= need_stick_num:
                                    # 현재 커서 위치 및 방향에 울타리를 세울수 있는지 확인
                                    if player.place_fence(cursor.current_point, cursor.current_dir):
                                        # 세우는데 성공했을 경우에만 플레이어 막대기 개수를 뺌
                                        player.stick_num -= need_stick_num
                                        # 울타리를 설치하고 나면 모드를 바로 MOVE로 설정
                                        maze.mode = Mode.MOVE
                                        if print_terminal_debugging:
                                            print("Player: 울타리 세우기 성공")

                            elif signal_observer.check_six_button_pressed():
                                maze.mode = Mode.SELECT
                                if print_terminal_debugging:
                                    print("Mode: 칸 선택 모드로 전환")

                # 게임 오버 상태가 아닐때만 수행
                if not game_over:
                    # 스테이지 초기화. 기존 객체를 그대로 전달받음
                    initialize_maze(
                    maze = maze, 
                    player = player,
                    maze_generator = maze_generator, 
                    maze_braider = maze_braider, 
                    item_dropper = item_dropper, 
                    maze_renderer = maze_renderer,
                    cursor = cursor,
                    wildlife = wildlife,
                    first_using = False)
                else:
                    # 게임 오버시 마지막으로 플레이어와 야생동물이 마주친 그림을 LCD에 출력함
                    lcd_controller.show_the_image(maze_renderer.draw_maze())
                    time.sleep(1)

            # 최고 점수/스테이지 갱신
            global highest_score, highest_stage
            highest_score = max(highest_score, player.score)
            highest_stage = max(highest_stage, maze.stage)

            # 게임 오버 화면 출력
            lcd_controller.show_the_image(maze_renderer.draw_gameover(highest_score = highest_score, highest_stage = highest_stage))

            if print_terminal_debugging:
                print("----게임 오버----")

            # 5번 버튼이 눌릴때까지 대기
            while True:
                if signal_observer.check_five_button_pressed():
                    break
                time.sleep(0.02)
            break

if __name__ == "__main__":
    main()