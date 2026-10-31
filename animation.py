import pygame
from pygame.math import Vector2
from pygame.surface import Surface
from graph import Graph
from command import Command, MoveCommand, EndRoundCommand


class AnimationPlayer():
    '''
    Animation player tracks the position of drones relative to
    move_size, timer and move_duration and also tracks what move
    we got to in the overall move_list using i and j
    '''
    def __init__(
        self,
        graph: Graph,
        move_list: list[list[tuple[int, str, str, str]]],
        move_duration: float = 0.5,
    ):
        '''
        This class keeps track of progress in move_list and also is part of the
        undo/redo command design pattern implementation, owning the stacks
        and generating the commands in self.move_drone

        move_list is indexed like so: self.move_list[self.i][self.j]

        last_size caches zone_size to see if it changed to rescale the img
        only when necessary. scaled is the cached, scaled image. They work
        in tandem

        timer is to track animation progress and move_duration is when each
        one ends
        '''
        self.graph = graph
        self.move_list = move_list
        self.move_duration = move_duration
        self.anim_playing: bool = False
        self.last_size: int | None = None
        self.scaled: Surface | None = None
        self.i = 0
        self.j = 0
        self.timer: float = 0
        self.undo_stack: list[Command] = []
        self.redo_stack: list[Command] = []

    def move_drone(
        self,
        dt: float,
        surface: Surface,
        image: Surface,
        zone_size: int,
        cam_x: int,
        cam_y: int,
        x_offset: int,
        y_offset: int,
    ) -> bool:
        '''
        Tracks animation timer and i and j state (if row is finished for
        example)
        to create the correct commands and run them using helper _run_command
        '''
        if not self.anim_playing:  # safety guard
            return False
        if self.i >= len(self.move_list):  # guard so we can end on a new round
            self.anim_playing = False
            return False
        if self.j >= len(self.move_list[self.i]):
            command: Command = EndRoundCommand(
                self.graph, self.move_list[self.i]
            )
            self._run_command(command)
            return False
        self.timer += dt
        if self.timer >= self.move_duration:
            command = MoveCommand(self.graph, self.move_list[self.i][self.j])
            self._run_command(command)
            return True  # only returns true if a drone arrived
        else:
            try:
                self.draw_drone(
                    surface, image, zone_size, cam_x, cam_y, x_offset, y_offset
                )
            except IndexError:
                self.anim_playing = False
            return False

    def _run_command(self, command: Command) -> None:
        '''
        Runs after animation time runs out

        executes command, updates i and j using update_cords helper,
        resets timer and stops animation.
        '''
        command.execute()
        self.undo_stack.append(command)
        self.update_coords()
        self.anim_playing = False
        self.timer = 0

    def update_coords(self) -> None:
        '''
        goes to next turn within the round if available, if not, it
        goes to next round turn 0
        '''
        if self.j < len(self.move_list[self.i]):
            self.j += 1
            return
        if self.i < len(self.move_list):  # out of bounds on purpose
            self.i += 1
            self.j = 0
        else:
            return

    def _get_drone_pos(self) -> Vector2:
        '''
        returns the drone pos at a time t (self.timer)
        relative to the source and destination coordinates and timer
        '''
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

    def draw_drone(
        self,
        surface: Surface,
        image: Surface,
        zone_size: int,
        cam_x: int,
        cam_y: int,
        x_offset: int,
        y_offset: int,
    ) -> None:
        '''
        Called every frame anim_playing is true,
        draws the drone based on _get_drone_pos
        '''
        scaled = self.scaled
        if self.last_size != zone_size or scaled is None:
            scaled = pygame.transform.scale(image, (zone_size, zone_size))
            self.last_size = zone_size
            self.scaled = scaled
        base = self._get_drone_pos()
        scale = zone_size * 3
        pos = Vector2(
            base.x * scale + x_offset - cam_x,
            base.y * scale + y_offset - cam_y,
        )
        surface.blit(scaled, pos)
