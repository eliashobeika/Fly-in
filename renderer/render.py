import pygame
from pygame import Vector2
from graph import Graph
from .zone import draw_zone
from functools import lru_cache
from pygame_widgets.button import Button
import pygame_widgets
from .animation import AnimationPlayer
from pathlib import Path
from .command import Command, EndRoundCommand, MoveCommand

class RendererError(Exception):
    '''Simple exception raised uniquely by renderer'''
    def __init__(self, message: str = "Unknown renderer error") -> None:
        super().__init__(message)

class Renderer():
    def __init__(self, graph: Graph, move_list: list[list[tuple[int, str, str, str]]] = []):
        self.graph = graph
        self.animation_player: AnimationPlayer = AnimationPlayer(graph, move_list)
        self.remaining_rounds: int = 0

    @staticmethod
    @lru_cache(maxsize=4096)
    def _get_font(size: int) -> pygame.font.Font:
        return pygame.font.Font(None, size)

    @staticmethod
    @lru_cache(maxsize=4096)
    def render_text(text: str, size: int, wrap: int = 0):
        surf = Renderer._get_font(size).render(text, True, (255, 255, 255), wraplength=wrap)
        return surf, surf.get_bounding_rect()

    def draw_grid(self, surface: pygame.Surface, full_width: int, full_height: int, width: int, height: int, cam_x: int, cam_y: int) -> tuple[int, int, int]:
        
        if len(self.graph.vertices) == 0:
            raise RendererError("Empty graph cannot be displayed")

        x_max: int = max(v.x for v in self.graph.vertices.values())
        y_max: int = max(v.y for v in self.graph.vertices.values())

        x_offset = width // 20 # 5%
        y_offset_bottom = x_offset
        y_offset_top = height // 6

        try:
            x_zone_size = (width - 2 * x_offset) // (x_max * 3) #3 because 2 for edge and 1 for zone
        except ZeroDivisionError:
            x_zone_size = 999999
        try:
            y_zone_size = (height - y_offset_top - y_offset_bottom) // (y_max * 3)
        except ZeroDivisionError:
            y_zone_size = 999999

        zone_size = min(x_zone_size, y_zone_size)
        #clamp up and down
        min_size = max(full_width//50, full_height//50) #less than 2%
        max_size = min(full_width//10, full_height//10) #more than 10%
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
            draw_zone(surface, v, zone_size, x_offset, y_offset_top, cam_x, cam_y, type)

        return (zone_size, x_offset, y_offset_top)

    def draw_ui(self, surface: pygame.Surface, btns: list[Button], size: int, width: int, height: int):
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

        turn_txt = font.render(f"Turn number: {self.animation_player.j}", True, (255, 255, 255), wraplength=0)
        round_txt= font.render(f"Round number: {self.animation_player.i}", True, (255, 255, 255), wraplength=0)

        turn_rect = turn_txt.get_rect(topleft=(0, 0))
        round_rect = round_txt.get_rect(topleft=(0, size // 2))

        surface.blit(turn_txt, turn_rect)
        surface.blit(round_txt, round_rect)

    def _sim_turn(self):
        self.animation_player.redo_stack = []
        self.animation_player.anim_playing = True

    def _sim_round(self):
        ap = self.animation_player
        ap.redo_stack = []
        ap.anim_playing = True
        try: #because we want to end on an end round command so i has to go out
            self.remaining_rounds = len(ap.move_list[ap.i]) - ap.j - 1
        except IndexError:
            return
    
    def _undo_turn(self):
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
    
    def _redo_turn(self):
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
    
    def _undo_round(self):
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
            while ap.undo_stack and not isinstance(ap.undo_stack[-1], EndRoundCommand):
                c = ap.undo_stack.pop()
                ap.redo_stack.append(c)
                c.undo()
                ap.j -= 1
    
    def _redo_round(self):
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
            while ap.redo_stack and not isinstance(ap.redo_stack[-1], EndRoundCommand):
                c = ap.redo_stack.pop()
                ap.undo_stack.append(c)
                c.execute()
                ap.j += 1

    def run(self) -> None:
        pygame.init()
        window = pygame.Window("Fly-in", resizable=True)
        window.maximize()
        
        #Init variables
        screen = window.get_surface()
        clock = pygame.time.Clock()
        cam_x: int = 0
        cam_y: int = 0
        speed: int = 10
        image = pygame.image.load(Path(__file__).parent / "drone.png").convert_alpha()
        first_run = True #for cam_y

        width, height = screen.get_size()
        og_width, og_height = width, height

        #Init buttons
        btns: list[Button] = []
        btns.append(Button(screen, 1, 1, 1, 1, text="Sim turn", onClick=self._sim_turn))
        btns.append(Button(screen, 1, 1, 1, 1, text="Sim round", onClick=self._sim_round))
        btns.append(Button(screen, 1, 1, 1, 1, text="Undo Turn", onClick=self._undo_turn))
        btns.append(Button(screen, 1, 1, 1, 1, text="Redo Turn", onClick=self._redo_turn))
        btns.append(Button(screen, 1, 1, 1, 1, text="Undo Rnd", onClick=self._undo_round))
        btns.append(Button(screen, 1, 1, 1, 1, text="Redo Rnd", onClick=self._redo_round))
        
        running = True

        while running:
            dt: int = clock.tick(60) / 1000  # seconds since last frame, capped at 60 FPS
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
            #pygame.draw.circle(screen, COLORS["lime"], (200, 300), 64, 3)
            #screen.blit(drone, drone_rect)
            #screen.blit(text, (200, 300))
            zone_size, x_offset, y_offset = self.draw_grid(screen, og_width, og_height, width, height, cam_x, cam_y)
            if first_run == True:
                y_max: int = max(v.y for v in self.graph.vertices.values())
                y_min: int = min(v.y for v in self.graph.vertices.values())
                cam_y -= (abs(y_max - y_min)) * zone_size + y_offset
                first_run = False
            self.draw_ui(screen, btns, zone_size, width, height)
            if self.animation_player.anim_playing == True:
                drone_arrived = self.animation_player.move_drone(dt, screen, image, zone_size, cam_x, cam_y, x_offset, y_offset)
                if drone_arrived and self.remaining_rounds > 0:
                    self.remaining_rounds -= 1
                    self.animation_player.anim_playing = True #play again 
            pygame_widgets.update(events)
            window.flip()

        pygame.quit()
