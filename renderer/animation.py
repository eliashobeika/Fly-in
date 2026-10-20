import pygame
from pygame import Vector2
from graph import Graph

class AnimationPlayerError(Exception):
    def __init__(self, message: str = "Unknown animation player error") -> None:
        super().__init__(message)

class AnimationPlayer():
    def __init__(self, graph: Graph, move_list: list[list[tuple[str, str, int, str]]], move_duration: float = 1.0):
        self.graph = graph
        self.move_list = move_list
        self.move_duration = move_duration
        self.anim_playing: bool = False
        self.last_size = None
        self.scaled = None
        self.i = 0
        self.j = 0
        self.timer = 0
    
    def reset_capacities(self):
        for v in self.graph.vertices.values():
            for e in v.edges:
                e.cur_link_capacity = 0

    def update(self, dt: int) -> tuple[int, int]:
        if not self.anim_playing:
            return (self.i, self.j)
        if self.timer >= self.move_duration:
            if self.j >= len(self.move_list[self.i]):
                self.j = 0
                self.i += 1
                self.reset_capacities()
                self.timer = 0
                self.anim_playing = False
                return (self.i, self.j)
            self.timer = 0
        self.timer += dt
        if self.timer >= self.move_duration:
            self.anim_playing = False
            self.apply_move()
            #move ahead in the move_list
            self.j += 1
            #do smth once over
            #if self.i >= len(self.move_list):
            #    self.anim_playing = False   # done
        return (self.i, self.j)

    def _get_drone_pos(self) -> Vector2:
        src, dst, _, m_type = self.move_list[self.i][self.j]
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
    
    def _change_edge_capacity(self, src: str, dst: str, flow: int):
        edge = next((e for e in self.graph.vertices[src].edges if e.dst.name == dst))
        edge.cur_link_capacity += flow
        edge = next((e for e in self.graph.vertices[dst].edges if e.src.name == dst))
        edge.cur_link_capacity += flow

    def apply_move(self):
        src, dst, flow, m_type = self.move_list[self.i][self.j]
        vertices = self.graph.vertices
        match m_type:
            case "move":
                vertices[src].cur_drones -= flow
                vertices[dst].cur_drones += flow
                self._change_edge_capacity(src, dst, flow)
            case "depart":
                vertices[src].cur_drones -= flow
                self._change_edge_capacity(src, dst, flow)
            case "arrive":
                vertices[dst].cur_drones += flow
                self._change_edge_capacity(src, dst, flow)
                

    def draw_drone(self, surface: pygame.Surface, image: pygame.image, zone_size: int, cam_x: int, cam_y: int, x_offset: int, y_offset: int):
        if self.last_size != zone_size:
            self.scaled = pygame.transform.scale(image, (zone_size, zone_size))
        pos: Vector2 = self._get_drone_pos()
        pos *= zone_size * 3
        pos += Vector2(x_offset, y_offset)
        pos -= Vector2(cam_x, cam_y)
        surface.blit(self.scaled, pos)