from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from vertex import Vertex


class EdgeError(Exception):
    '''Error raised on invalid max_link_capacity'''
    def __init__(self, message: str = "Unknown Edge error") -> None:
        super().__init__(message)


class Edge():
    def __init__(
        self,
        src: Vertex,
        dst: Vertex,
        max_link_capacity: int = 1,
        is_reverse: bool = False,
        cost: int = 0,
    ):
        '''
        Reverse and is_reverse are only relevant for backwards edges in
        time expanded graph. Same for cosr which doesnt show on render
        '''
        if max_link_capacity <= 0:
            raise EdgeError(
                "Max link capacity value cannot be null or negative"
            )
        self.src: Vertex = src
        self.dst: Vertex = dst
        self.cur_link_capacity: int = 0
        self.max_link_capacity: int = max_link_capacity
        self.reverse: Edge | None = None
        self.is_reverse: bool = is_reverse
        self.cost: int = cost

    @property
    def capacity(self) -> int:
        '''
        Shortuct for remaining capacity
        '''
        return self.max_link_capacity - self.cur_link_capacity
