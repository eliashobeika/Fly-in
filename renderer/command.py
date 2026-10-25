from graph import Graph
from abc import ABC, abstractmethod
from edge import Edge
from vertex import Vertex

class Command(ABC):
    def __init__(self, graph: Graph):
        self.graph = graph

    def _change_edge_capacity(self, source: str, dest: str, flow: int):
        edge: Edge = next((e for e in self.graph.vertices[source].edges if e.dst.name == dest))
        edge.cur_link_capacity += flow
        edge = next((e for e in self.graph.vertices[dest].edges if e.dst.name == source))
        edge.cur_link_capacity += flow

    @abstractmethod
    def execute(self):
        ...
    
    @abstractmethod
    def undo(self):
        ...

class MoveCommand(Command):
    def __init__(self, graph: Graph, move: tuple[int, str, str, str]):
        super().__init__(graph)
        self.move = move

    def execute(self):
        _, src, dst, m_type = self.move
        vertices = self.graph.vertices
        match m_type:
            case "move":
                vertices[src].cur_drones -= 1
                vertices[dst].cur_drones += 1
                self._change_edge_capacity(src, dst, 1)
            case "depart":
                vertices[src].cur_drones -= 1
                self._change_edge_capacity(src, dst, 1)
            case "arrive":
                vertices[dst].cur_drones += 1
                self._change_edge_capacity(src, dst, -1)

    def undo(self):
        _, src, dst, m_type = self.move
        vertices = self.graph.vertices
        match m_type:
            case "move":
                vertices[src].cur_drones += 1
                vertices[dst].cur_drones -= 1
                self._change_edge_capacity(src, dst, -1)
            case "depart":
                vertices[src].cur_drones += 1
                self._change_edge_capacity(src, dst, -1)
            case "arrive":
                vertices[dst].cur_drones -= 1
                self._change_edge_capacity(src, dst, 1)

class EndRoundCommand(Command):
    def __init__(self, graph: Graph, round: list[tuple[str, str, int, str]]):
        super().__init__(graph)
        self.round = round

    def execute(self):
        for move in self.round:
            _, src, dst, m_type = move
            match m_type:
                case "move":
                    self._change_edge_capacity(src, dst, -1)
                case "depart":
                    pass
                case "arrive":
                    pass
        
    def undo(self):
        for move in self.round:
            _, src, dst, m_type = move
            match m_type:
                case "move":
                    self._change_edge_capacity(src, dst, 1)
                case "depart":
                    pass
                case "arrive":
                    pass

