import pygame
from vertex import Vertex
from math import sqrt, pow

COLORS = {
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

def draw_zone(surface: pygame.Surface, zone: Vertex, zone_size: int, offset_x: int, offset_y: int, cam_x: int, cam_y: int, v_type: str = ""):
    from .render import Renderer
    
    color = zone.color
    if color not in COLORS:
        color = COLORS["blue"]

    #x and y coords of zone
    x: int = 3 * zone.x * zone_size + offset_x - cam_x
    y: int = 3 * zone.y * zone_size + offset_y - cam_y
    center_x: int = x + zone_size//2
    center_y: int = y + zone_size//2
    center = (center_x, center_y)
    pygame.draw.circle(surface, color, center, zone_size/2, 3)

    for edge in zone.edges:
        neighbor = edge.dst
        start_pos: tuple[int, int] = (0, 0)
        end_pos: tuple[int, int] = (0, 0)
        x1: int = 3 * neighbor.x * zone_size + offset_x - cam_x
        y1: int = 3 * neighbor.y * zone_size + offset_y - cam_y
        center_x1: int = x1 + zone_size/2
        center_y1: int = y1 + zone_size/2
        if zone.x == neighbor.x and zone.y > neighbor.y:
            start_pos = (center_x, center_y - zone_size/2)
            end_pos = (center_x1, center_y1 + zone_size/2)
            center = ()
        elif zone.y == neighbor.y and zone.x > neighbor.x:
            start_pos = (center_x - zone_size/2, center_y)
            end_pos = (center_x1 + zone_size/2, center_y1)
        elif zone.x < neighbor.x and zone.y < neighbor.y:
            start_pos = (center_x + sqrt(pow(zone_size/2, 2)/2), center_y + sqrt(pow(zone_size/2, 2)/2))
            end_pos = (center_x1 - sqrt(pow(zone_size/2, 2)/2), center_y1 - sqrt(pow(zone_size/2, 2)/2))
        elif zone.x < neighbor.x and zone.y > neighbor.y:
            start_pos = (center_x + sqrt(pow(zone_size/2, 2)/2), center_y - sqrt(pow(zone_size/2, 2)/2))
            end_pos = (center_x1 - sqrt(pow(zone_size/2, 2)/2), center_y1 + sqrt(pow(zone_size/2, 2)/2))
        else:
            continue
        pygame.draw.line(surface, (100, 100, 100), start_pos, end_pos, 3)
        mid_x = (start_pos[0] + end_pos[0]) / 2
        mid_y = (start_pos[1] + end_pos[1]) / 2
        mid = (mid_x, mid_y)
        link_text, _ = Renderer.render_text(f"{edge.cur_link_capacity_used}/{edge.max_link_capacity}", zone_size // 2)
        link_rect = link_text.get_rect(center=mid)
        surface.blit(link_text, link_rect)

    name, _ = Renderer.render_text(zone.name, zone_size // 3, zone_size)
    zone_type, _ = Renderer.render_text(f"{v_type} {zone.v_type.value}", zone_size // 3, zone_size)
    drone_count, bounds = Renderer.render_text(f"{zone.cur_drones}/{zone.max_drones}", zone_size // 2)

    name_rect = name.get_rect(center=(x + zone_size/2 , center_y - zone_size * 0.8))
    zone_type_rect = zone_type.get_rect(center=(x + zone_size/2, center_y + zone_size * 0.8))
    
    surface.blit(name, name_rect)
    surface.blit(zone_type, zone_type_rect)
    surface.blit(drone_count, (center_x - bounds.centerx, center_y - bounds.centery))
    