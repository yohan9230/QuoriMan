from maze import Maze
from player import Player

# 디버깅용 객체
class TerminalDebugger:
    def __init__(self, maze:Maze, player:Player):
        self.maze = maze
        self.player = player
    
    # 현재 턴수를 출력함
    def print_turn_count(self):
        """현재 턴수를 출력함"""
        print("현재 턴수: ", end ="")
        print(self.maze.turn)
    
    # 현재 플레이어의 막대기 수를 출력함
    def print_player_stick_num(self):
        """현재 플레이어의 막대기 수를 출력함"""
        print("현재 플레이어가 소유한 막대기 수: ", end = "")
        print(self.player.stick_num)
    
    # 현재 플레이어 점수를 출력함
    def print_player_score(self):
        """현재 플레이어 점수를 출력함"""
        print("현재 플레이어 점수: ", end = "")
        print(self.player.score)
    
    # 현재 스테이지 번호를 출력함
    def print_stage_num(self):
        """현재 스테이지 번호를 출력함"""
        print("현재 스테이지: ", end = "")
        print(self.maze.stage)