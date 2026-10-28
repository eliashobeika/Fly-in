from edge import Edge
from vertex_type import VertexType


class VertexError(Exception):
    '''
    Error raised with invalud max drones
    '''
    def __init__(self, message: str = "Unknown Vertex error") -> None:
        super().__init__(message)


class Vertex():
    '''
    Represents a zone
    '''
    def __init__(self, name: str, x: int, y: int,
                 v_type: VertexType = VertexType.NORMAL,
                 color: str | None = None, max_drones: int = 1):
        '''
        x and y are coordinates used for the renderer
        '''
        if max_drones <= 0:
            raise VertexError("Max drones value cannot be null or negative")
        self.name = name
        self.x = x
        self.y = y
        self.v_type = v_type
        self.color = color
        self.max_drones = max_drones
        self.edges: list[Edge] = []
        self.cur_drones: int = 0

    def add_edge(
        self, vertex: "Vertex", max_link_capacity: int = 1
    ) -> None:
        '''
        Used by graph.add_edge
        '''
        self.edges.append(Edge(self, vertex, max_link_capacity))
