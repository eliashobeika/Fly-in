from graph import Graph
from abc import ABC, abstractmethod
from edge import Edge


class Command(ABC):
    '''
    execute and undo (command design pattern) alongside a simple helper
    '''
    def __init__(self, graph: Graph) -> None:
        self.graph = graph

    def _change_edge_capacity(
        self, source: str, dest: str, flow: int
    ) -> None:
        '''
        helper for execute() and undo() in children classes

        Should be called on edges belonging to original graph
        and not time expanded one, since the edges in that one
        are bidirectional, we have to modify both
        '''
        edge: Edge = next(
            e for e in self.graph.vertices[source].edges if e.dst.name == dest
        )
        edge.cur_link_capacity += flow
        edge = next(
            e for e in self.graph.vertices[dest].edges if e.dst.name == source
        )
        edge.cur_link_capacity += flow

    @abstractmethod
    def execute(self) -> None:
        ...

    @abstractmethod
    def undo(self) -> None:
        ...


class MoveCommand(Command):
    '''
    Called every new turn within same round, modifies edges cur_link_capacity
    '''
    def __init__(self, graph: Graph, move: tuple[int, str, str, str]):
        super().__init__(graph)
        self.move = move

    def execute(self) -> None:
        '''
        Executes the move but doesn't change animation player's
        pointers i and j, that has to be done manually
        '''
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

    def undo(self) -> None:
        '''
        Undoes the move but doesn't change animation player's
        pointers i and j, that has to be done manually
        '''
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
    '''
    Called every time we run out of turns within a single round,
    modifies edges cur_link_capacity
    '''
    def __init__(
        self, graph: Graph, round: list[tuple[int, str, str, str]]
    ) -> None:
        super().__init__(graph)
        self.round = round

    def execute(self) -> None:
        '''
        Cleans up the edge capacities but doesn't change animation player's
        pointers i and j, that has to be done manually
        '''
        for move in self.round:
            _, src, dst, m_type = move
            match m_type:
                case "move":
                    self._change_edge_capacity(src, dst, -1)
                case "depart":
                    pass
                case "arrive":
                    pass

    def undo(self) -> None:
        '''
        Undoes the edge capacity cleanup but doesn't change
        animation player's pointers i and j, that has to be done manually
        '''
        for move in self.round:
            _, src, dst, m_type = move
            match m_type:
                case "move":
                    self._change_edge_capacity(src, dst, 1)
                case "depart":
                    pass
                case "arrive":
                    pass
