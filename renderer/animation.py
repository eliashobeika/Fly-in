import pygame
from pygame import Vector2
from graph import Graph
from .command import Command, MoveCommand, EndRoundCommand

class AnimationPlayerError(Exception):
    def __init__(self, message: str = "Unknown animation player error") -> None:
        super().__init__(message)

class AnimationPlayer():
    def __init__(self, graph: Graph, move_list: list[list[tuple[int, str, str, str]]], move_duration: float = 0.2):
        self.graph = graph
        self.move_list = move_list
        self.move_duration = move_duration
        self.anim_playing: bool = False
        self.last_size = None
        self.scaled = None
        self.i = 0
        self.j = 0
        self.timer = 0
        self.undo_stack: list[Command] = []
        self.redo_stack: list[Command] = []

    def move_drone(self, dt: int, surface: pygame.Surface, image: pygame.image, zone_size: int, cam_x: int, cam_y: int, x_offset: int, y_offset: int) -> bool:
        if not self.anim_playing:#safety guard
            return False
        if self.i >= len(self.move_list): #guard so we can end on a new round
            self.anim_playing = False
            return False
        if self.j >= len(self.move_list[self.i]):
            command = EndRoundCommand(self.graph, self.move_list[self.i])
            self._run_command(command)
            return False
        self.timer += dt
        if self.timer >= self.move_duration:
            command = MoveCommand(self.graph, self.move_list[self.i][self.j])
            self._run_command(command)
            return True #only returns true if a drone arrived
        else:
            try:
                self.draw_drone(surface, image, zone_size, cam_x, cam_y, x_offset, y_offset)
            except IndexError:
                self.anim_playing = False
            return False

    def _run_command(self, command: Command) -> None:
        command.execute()
        self.undo_stack.append(command)
        self.update_coords()
        self.anim_playing = False
        self.timer = 0

    def update_coords(self) -> None:
        if self.j < len(self.move_list[self.i]):
            self.j += 1
            return
        if self.i < len(self.move_list): #out of bounds on purpose to end on a new round
            self.i += 1
            self.j = 0
        else:
            return

    def _get_drone_pos(self) -> Vector2:
        _, src, dst, m_type = self.move_list[self.i][self.j]
        vertices = self.graph.vertices
        s_coord = Vector2(vertices[src].x, vertices[src].y)
        e_coord = Vector2(vertices[dst].x, vertices[dst].y)
        t = min(self.timer / self.move_duration, 1)
        match m_type:
            case "move":
                pos = s_coord.lerp(e_coord, t)
            case "depart":
                middle = (s_coord + e_coord) / 2
                pos = s_coord.lerp(middle, t)
            case "arrive":
                middle = (s_coord + e_coord) / 2
                pos = middle.lerp(e_coord, t)
        return pos

    def draw_drone(self, surface: pygame.Surface, image: pygame.image, zone_size: int, cam_x: int, cam_y: int, x_offset: int, y_offset: int):
        if self.last_size != zone_size:
            self.scaled = pygame.transform.scale(image, (zone_size, zone_size))
        pos: Vector2 = self._get_drone_pos()
        pos *= zone_size * 3
        pos += Vector2(x_offset, y_offset)
        pos -= Vector2(cam_x, cam_y)
        surface.blit(self.scaled, pos)