import pygame
from graph import Graph
from .zone import draw_zone
from functools import lru_cache

class RendererError(Exception):
    '''Simple exception raised uniquely by renderer'''
    def __init__(self, message: str = "Unknown renderer error") -> None:
        super().__init__(message)

class Renderer():
    def __init__(self, graph: Graph):
        self.graph = graph

    @lru_cache(maxsize=None)
    def _get_font(size: int) -> pygame.font.Font:
        return pygame.font.Font(None, size)

    @staticmethod
    @lru_cache(maxsize=4096)
    def render_text(text: str, size: int, wrap: int = 0):
        surf = Renderer._get_font(size).render(text, True, (255, 255, 255), wraplength=wrap)
        return surf, surf.get_bounding_rect()

    def draw_grid(self, surface: pygame.Surface, full_width: int, full_height: int, width: int, height: int, cam_x: int, cam_y: int):
        
        if len(self.graph.vertices) == 0:
            raise RendererError("Empty graph cannot be displayed")

        x_max: int = max(v.x for v in self.graph.vertices.values())
        y_max: int = max(v.y for v in self.graph.vertices.values())

        x_offset = width // 20 # 5%
        y_offset_bottom = x_offset
        y_offset_top = height // 6

        x_zone_size = (width - 2 * x_offset) // (x_max * 3) #3 because 2 for edge and 1 for zone
        y_zone_size = (height - y_offset_top - y_offset_bottom) // (y_max * 3)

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

        width, height = screen.get_size()
        og_width, og_height = width, height

        ##setting up drone img
        #drone = pygame.image.load("renderer/drone.png").convert_alpha()
        #drone = pygame.transform.scale(drone, (64, 64))
        #drone_rect = drone.get_rect(center=(400, 300))
        ##setting up text
        #font = pygame.font.Font(None, 36)
        #text = font.render("My name is: Slim Shady", True, (255, 255, 255))
        
        running = True

        while running:
            dt = clock.tick(60) / 1000  # seconds since last frame, capped at 60 FPS

            # Events
            for event in pygame.event.get():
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
            self.draw_grid(screen, og_width, og_height, width, height, cam_x, cam_y)
            window.flip()

        pygame.quit()
