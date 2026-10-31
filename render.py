import pygame
from graph import Graph
from functools import lru_cache
from pygame_widgets.button import Button
import pygame_widgets
from animation import AnimationPlayer
from pathlib import Path
from command import Command, EndRoundCommand, MoveCommand
from vertex import Vertex
from math import hypot


class RendererError(Exception):
    '''Simple exception raised uniquely by renderer'''
    def __init__(self, message: str = "Unknown renderer error") -> None:
        super().__init__(message)


class Renderer():
    '''
        Main rendering loop lives here, it renders the original graph
        and uses self.animation_player to render the move list
    '''
    def __init__(
        self,
        graph: Graph,
        move_list: list[list[tuple[int, str, str, str]]] = [],
    ):
        '''
        Remaining_turn is used for sim_turn to see how many moves
        must be executed
        '''
        self.graph = graph
        self.animation_player: AnimationPlayer = AnimationPlayer(
            graph, move_list
        )
        self.remaining_turns: int = 0

    colors = {
        "red": (255, 0, 0),
        "green": (0, 180, 0),
        "blue": (0, 100, 255),
        "yellow": (255, 220, 0),
        "orange": (255, 140, 0),
        "purple": (150, 0, 200),
        "pink": (255, 80, 160),
        "cyan": (0, 200, 200),
        "lime": (100, 220, 0),
        "teal": (0, 150, 130),
        "navy": (0, 40, 150),
        "magenta": (220, 0, 150),
        "brown": (150, 80, 30),
        "gold": (220, 170, 0),
        "olive": (130, 140, 0),
        "gray": (128, 128, 128),
    }

    @staticmethod
    @lru_cache(maxsize=4096)
    def _get_font(size: int) -> pygame.font.Font:
        '''
        Used mostly in render_text

        Uses default pygame font with custom size.

        Size is derived from screen, it is cached to only recreate the font
        when screen is resized, not on every new frame.
        '''
        return pygame.font.Font(None, size)

    @staticmethod
    @lru_cache(maxsize=4096)
    def render_text(
        text: str, size: int, wrap: int = 0
    ) -> tuple[pygame.surface.Surface, pygame.rect.Rect]:
        '''
        Uses get_font to render a text in a specific size.

        Size is derived from screen, it is cached to only recreate the font
        when screen is resized, not on every new frame.

        wrap = 0 means no wrapping; wrap > 0 means text will wrap at this
        pixel width
        (not character count)
        '''
        surf = Renderer._get_font(size).render(
            text, True, (255, 255, 255), wraplength=wrap
        )
        return (surf, surf.get_bounding_rect())

    @staticmethod
    def draw_zone(
        surface: pygame.Surface,
        zone: Vertex,
        zone_size: int,
        offset_x: int,
        offset_y: int,
        cam_x: int,
        cam_y: int,
        v_type: str = "",
    ) -> None:
        '''
        Draws a zone representation

        The edges are drawn from center to center minus the parts inside the
        circle
        If color is not in Renderer.colors, defaults to blue.

        x and y are multiplied by 3 because each zone is surrounded left and
        right, up and down by distances of length zone_size to draw edges on
        '''
        if zone.color is None:
            color = Renderer.colors["blue"]
        else:
            color = Renderer.colors.get(zone.color, Renderer.colors["blue"])

        r: float = zone_size / 2
        # x and y coords of zone
        x: int = 3 * zone.x * zone_size + offset_x - cam_x
        y: int = 3 * zone.y * zone_size + offset_y - cam_y
        center_x: float = x + r
        center_y: float = y + r
        center = (center_x, center_y)
        pygame.draw.circle(surface, color, center, r, 3)

        for edge in zone.edges:
            neighbor = edge.dst
            # to not draw twice
            if zone.name > neighbor.name:
                continue
            x1: int = 3 * neighbor.x * zone_size + offset_x - cam_x
            y1: int = 3 * neighbor.y * zone_size + offset_y - cam_y
            center_x1: float = x1 + r
            center_y1: float = y1 + r
            dx = center_x1 - center_x
            dy = center_y1 - center_y
            d = hypot(dx, dy)
            if d == 0:
                continue
            # unit vectors
            ux, uy = dx / d, dy / d
            start_pos: tuple[float, float] = (
                center_x + ux * r,
                center_y + uy * r,
            )
            end_pos: tuple[float, float] = (
                center_x1 - ux * r,
                center_y1 - uy * r,
            )
            pygame.draw.line(surface, (100, 100, 100), start_pos, end_pos, 3)
            mid_x = (start_pos[0] + end_pos[0]) / 2
            mid_y = (start_pos[1] + end_pos[1]) / 2
            mid = (mid_x, mid_y)
            link_text, _ = Renderer.render_text(
                f"{edge.cur_link_capacity}/{edge.max_link_capacity}",
                zone_size // 2,
            )
            link_rect = link_text.get_rect(center=mid)
            surface.blit(link_text, link_rect)

        name, _ = Renderer.render_text(zone.name, zone_size // 3, zone_size)
        zone_type, _ = Renderer.render_text(
            f"{v_type} {zone.v_type.value}", zone_size // 3, zone_size
        )
        drone_count, bounds = Renderer.render_text(
            f"{zone.cur_drones}/{zone.max_drones}", zone_size // 2
        )

        name_rect = name.get_rect(
            center=(x + zone_size / 2, center_y - zone_size * 0.8)
        )
        zone_type_rect = zone_type.get_rect(
            center=(x + zone_size / 2, center_y + zone_size * 0.8)
        )

        surface.blit(name, name_rect)
        surface.blit(zone_type, zone_type_rect)
        surface.blit(
            drone_count,
            (center_x - bounds.centerx, center_y - bounds.centery),
        )

    def draw_grid(
        self,
        surface: pygame.Surface,
        full_width: int,
        full_height: int,
        width: int,
        height: int,
        cam_x: int,
        cam_y: int,
    ) -> tuple[int, int, int]:
        '''
        Returns zone_size, x and y offset (from top)

        params full_width and full_height means screen dimensions, width and
        height are window dimensions,
        cam_x and cam_y are simply offsets for the user's move arrow

        It first calculates zone_size based on number of vertices horizontally
        and vertically.

        It first sees the maximum zone_size where all the graph still fits
        horizontally,
        then it does the same vertically.

        Zones are as wide as they are tall, so it finds the minimum of that.

        Then the value is clamped so zone_size is not too small or too large

        Then it draws and returns zone_size so ui size can be relative too.
        '''
        if len(self.graph.vertices) == 0:
            raise RendererError("Empty graph cannot be displayed")

        x_min = min(v.x for v in self.graph.vertices.values())
        y_min = min(v.y for v in self.graph.vertices.values())
        x_max: int = max(v.x for v in self.graph.vertices.values())
        y_max: int = max(v.y for v in self.graph.vertices.values())

        x_range = x_max - x_min
        y_range = y_max - y_min

        x_offset = width // 20  # 5%
        y_offset_bottom = x_offset
        y_offset_top = height // 6

        try:
            x_zone_size = (width - 2 * x_offset) // (x_range * 3)
            # 3 because 2 for edge and 1 for zone
        except ZeroDivisionError:
            x_zone_size = 999999
        try:
            y_zone_size = (
                height - y_offset_top - y_offset_bottom
            ) // (y_range * 3)
        except ZeroDivisionError:
            y_zone_size = 999999

        zone_size = min(x_zone_size, y_zone_size)
        # clamp up and down
        min_size = max(full_width//50, full_height//50)  # less than 2%
        max_size = min(full_width//10, full_height//10)  # more than 10%
        if zone_size < min_size:
            zone_size = min_size
        elif zone_size > max_size:
            zone_size = max_size

        for v in self.graph.vertices.values():
            type: str = ""
            if v == self.graph.start:
                type = "Start"
            elif v == self.graph.end:
                type = "End"
            Renderer.draw_zone(
                surface,
                v,
                zone_size,
                x_offset,
                y_offset_top,
                cam_x,
                cam_y,
                type
            )

        return (zone_size, x_offset, y_offset_top)

    def draw_ui(
        self,
        surface: pygame.Surface,
        btns: list[Button],
        size: int,
        width: int,
    ) -> None:
        '''
        We don't know the acceptable button size relative to zone_size before
        the grid is drawn. So we create the buttons with filler parameters
        (position and size), then we draw the grid and fix the buttons position
        once zone_size is calculated.
        '''
        btn_w = size * 2
        btn_h = size // 2
        font = Renderer._get_font(size // 2)

        btns[0].setWidth(btn_w)
        btns[0].setHeight(btn_h)
        btns[0].setX(width // 2 - btn_w)
        btns[0].setY(0)
        btns[0].font = font

        btns[1].setWidth(btn_w)
        btns[1].setHeight(btn_h)
        btns[1].setX(width // 2)
        btns[1].setY(0)
        btns[1].font = font

        btns[2].setWidth(btn_w)
        btns[2].setHeight(btn_h)
        btns[2].setX(width - 2 * btn_w)
        btns[2].setY(0)
        btns[2].font = font

        btns[3].setWidth(btn_w)
        btns[3].setHeight(btn_h)
        btns[3].setX(width - btn_w)
        btns[3].setY(0)
        btns[3].font = font

        btns[4].setWidth(btn_w)
        btns[4].setHeight(btn_h)
        btns[4].setX(width - 2 * btn_w)
        btns[4].setY(btn_h)
        btns[4].font = font

        btns[5].setWidth(btn_w)
        btns[5].setHeight(btn_h)
        btns[5].setX(width - btn_w)
        btns[5].setY(btn_h)
        btns[5].font = font

        turn_txt = font.render(
            f"Turn number: {self.animation_player.j}",
            True,
            (255, 255, 255),
            wraplength=0,
        )
        round_txt = font.render(
            f"Round number: {self.animation_player.i}",
            True,
            (255, 255, 255),
            wraplength=0,
        )

        turn_rect = turn_txt.get_rect(topleft=(0, 0))
        round_rect = round_txt.get_rect(topleft=(0, size // 2))

        surface.blit(turn_txt, turn_rect)
        surface.blit(round_txt, round_rect)

    def _sim_turn(self) -> None:
        '''
        starts the animation in anim_player, once it is done
        it will change the graph itself accordingly
        '''
        self.animation_player.redo_stack = []
        self.animation_player.anim_playing = True

    def _sim_round(self) -> None:
        '''
        keeps turning the animation on until all the moves
        in this round are processed
        '''
        ap = self.animation_player
        ap.redo_stack = []
        ap.anim_playing = True
        # because we want to end on an end round command so i has to go out
        try:
            self.remaining_turns = len(ap.move_list[ap.i]) - ap.j - 1
        except IndexError:
            return

    def _undo_turn(self) -> None:
        '''
        undoes a single turn without animation
        '''
        ap: AnimationPlayer = self.animation_player
        if len(ap.undo_stack) == 0:
            return
        c: Command = ap.undo_stack.pop()
        ap.redo_stack.append(c)
        c.undo()
        if isinstance(c, EndRoundCommand):
            ap.i -= 1
            ap.j = len(ap.move_list[ap.i])
        elif isinstance(c, MoveCommand):
            ap.j -= 1

    def _redo_turn(self) -> None:
        '''
        redoes a single turn without animation
        '''
        ap: AnimationPlayer = self.animation_player
        if len(ap.redo_stack) == 0:
            return
        c: Command = ap.redo_stack.pop()
        ap.undo_stack.append(c)
        c.execute()
        if isinstance(c, EndRoundCommand):
            ap.i += 1
            ap.j = 0
        elif isinstance(c, MoveCommand):
            ap.j += 1

    def _undo_round(self) -> None:
        '''
        undoes a round without animation
        '''
        ap: AnimationPlayer = self.animation_player
        if len(ap.undo_stack) == 0:
            return
        c: Command = ap.undo_stack.pop()
        ap.redo_stack.append(c)
        c.undo()
        if isinstance(c, EndRoundCommand):
            ap.i -= 1
            ap.j = len(ap.move_list[ap.i])
        elif isinstance(c, MoveCommand):
            ap.j -= 1
            while ap.undo_stack and not isinstance(
                ap.undo_stack[-1], EndRoundCommand
            ):
                c = ap.undo_stack.pop()
                ap.redo_stack.append(c)
                c.undo()
                ap.j -= 1

    def _redo_round(self) -> None:
        '''
        redoes a round without animation
        '''
        ap: AnimationPlayer = self.animation_player
        if len(ap.redo_stack) == 0:
            return
        c: Command = ap.redo_stack.pop()
        ap.undo_stack.append(c)
        c.execute()
        if isinstance(c, EndRoundCommand):
            ap.i += 1
            ap.j = 0
        elif isinstance(c, MoveCommand):
            ap.j += 1
            while ap.redo_stack and not isinstance(
                ap.redo_stack[-1], EndRoundCommand
            ):
                c = ap.redo_stack.pop()
                ap.undo_stack.append(c)
                c.execute()
                ap.j += 1

    def run(self) -> None:
        '''
        Main rendering loop

        Arrow keys pans the screen, Enter recenters to original position
        (centered on y axis)
        S key toggles animation speed.

        Fps is capped at 60
        '''
        pygame.init()
        window = pygame.Window("Fly-in", resizable=True)
        window.maximize()

        # Init variables
        screen = window.get_surface()
        clock = pygame.time.Clock()
        cam_x: int = 0
        cam_y: int = 0
        speed: int = 10
        image = pygame.image.load(
            Path(__file__).parent / "drone.png"
        ).convert_alpha()
        first_run = True  # for cam_y

        width, height = screen.get_size()
        og_width, og_height = width, height

        # Init buttons
        btns: list[Button] = []
        btns.append(
            Button(screen, 1, 1, 1, 1, text="Sim turn", onClick=self._sim_turn)
        )
        btns.append(
            Button(
                screen,
                1,
                1,
                1,
                1,
                text="Sim round",
                onClick=self._sim_round,
            )
        )
        btns.append(
            Button(
                screen,
                1,
                1,
                1,
                1,
                text="Undo Turn",
                onClick=self._undo_turn,
            )
        )
        btns.append(
            Button(
                screen,
                1,
                1,
                1,
                1,
                text="Redo Turn",
                onClick=self._redo_turn,
            )
        )
        btns.append(
            Button(
                screen,
                1,
                1,
                1,
                1,
                text="Undo Rnd",
                onClick=self._undo_round,
            )
        )
        btns.append(
            Button(
                screen,
                1,
                1,
                1,
                1,
                text="Redo Rnd",
                onClick=self._redo_round,
            )
        )

        running = True

        while running:
            dt: float = clock.tick(60) / 1000
            # Seconds since last frame, capped at 60 FPS.
            # Events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.WINDOWSIZECHANGED:
                    screen = window.get_surface()
                    width, height = screen.get_size()

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    if event.key == pygame.K_RETURN:
                        cam_x = 0
                        cam_y = 0
                    if event.key == pygame.K_s:
                        self.animation_player.move_duration += 0.25
                        if self.animation_player.move_duration > 1.1:
                            self.animation_player.move_duration = 0.25

            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                cam_x -= speed
            if keys[pygame.K_RIGHT]:
                cam_x += speed
            if keys[pygame.K_UP]:
                cam_y -= speed
            if keys[pygame.K_DOWN]:
                cam_y += speed

            # Draw
            screen.fill((20, 20, 30))
            zone_size, x_offset, y_offset = self.draw_grid(
                screen, og_width, og_height, width, height, cam_x, cam_y
            )
            if first_run is True:
                y_max: int = max(v.y for v in self.graph.vertices.values())
                y_min: int = min(v.y for v in self.graph.vertices.values())
                cam_y -= int((abs(y_max - y_min)/2) * zone_size + y_offset)
                first_run = False
            self.draw_ui(screen, btns, zone_size, width)
            if self.animation_player.anim_playing is True:
                drone_arrived = self.animation_player.move_drone(
                    dt,
                    screen,
                    image,
                    zone_size,
                    cam_x,
                    cam_y,
                    x_offset,
                    y_offset,
                )
                if drone_arrived and self.remaining_turns > 0:
                    self.remaining_turns -= 1
                    self.animation_player.anim_playing = True  # play again
            pygame_widgets.update(events)
            window.flip()

        pygame.quit()
