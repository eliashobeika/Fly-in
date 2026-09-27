from enum import Enum
from edge import Edge

class Zone(Enum):
    NORMAL = 0
    BLOCKED = 1
    RESTRICTED = 2
    PRIORITY = 3


class Vertex():
    def __init__(self, name, zone: Zone = Zone.NORMAL, color: str | None = None, max_drones: int = 1):
        self._name = name
        self.zone = zone
        self.color = color
        self.max_drones = max_drones
        self.edges: list[Edge] = []

    @property
    def name(self) -> str:
        return self._name
    
    def add_edge(self, vertex: "Vertex", max_link_capacity = 1):
        self.edges.append(Edge(self, vertex, max_link_capacity))