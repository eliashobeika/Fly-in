from enum import Enum
from edge import Edge

class ZoneType(Enum):
    NORMAL = "Normal"
    BLOCKED = "Blocked"
    RESTRICTED = "Restricted"
    PRIORITY = "Priority"


class Vertex():
    def __init__(self, name: str, x: int, y: int,
                 type: ZoneType = ZoneType.NORMAL, 
                 color: str | None = None, max_drones: int = 1):
        self._name = name
        self.x = x
        self.y = y
        self.type = type
        self.color = color
        self.max_drones = max_drones
        self.edges: list[Edge] = []
        self.cur_drones: int = 0

    @property
    def name(self) -> str:
        return self._name
    
    def add_edge(self, vertex: "Vertex", max_link_capacity = 1):
        self.edges.append(Edge(self, vertex, max_link_capacity))