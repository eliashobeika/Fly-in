from enum import Enum
from edge import Edge

class VertexError(Exception):
    def __init__(self, message: str = "Unknown Vertex error") -> None:
        super().__init__(message)

class VertexType(Enum):
    NORMAL = "Normal"
    BLOCKED = "Blocked"
    RESTRICTED = "Restricted"
    PRIORITY = "Priority"


class Vertex():
    def __init__(self, name: str, x: int, y: int,
                 v_type: VertexType = VertexType.NORMAL, 
                 color: str | None = None, max_drones: int = 1):
        if max_drones <= 0:
            raise VertexError("Max drones value cannot be negative") 
        self.name = name
        self.x = x
        self.y = y
        self.v_type = v_type
        self.color = color
        self.max_drones = max_drones
        self.edges: list[Edge] = []
        self.cur_drones: int = 0
    
    def add_edge(self, vertex: "Vertex", max_link_capacity = 1):
        self.edges.append(Edge(self, vertex, max_link_capacity))