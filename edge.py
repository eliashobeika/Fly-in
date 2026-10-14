class EdgeError(Exception):
    def __init__(self, message: str = "Unknown Edge error") -> None:
        super().__init__(message)


class Edge():
    def __init__(self, src, dst, max_link_capacity: int = 1):
        if max_link_capacity < 0:
            raise EdgeError("Max link capacity value cannot be negative")
        self.src = src
        self.dst = dst
        self.cur_link_capacity: int  = 0
        self.max_link_capacity: int = max_link_capacity
        self.reverse: Edge | None = None

    @property
    def capacity(self) -> int:
        return self.max_link_capacity - self.cur_link_capacity 