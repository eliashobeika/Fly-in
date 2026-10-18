class EdgeError(Exception):
    def __init__(self, message: str = "Unknown Edge error") -> None:
        super().__init__(message)


class Edge():
    def __init__(self, src, dst, max_link_capacity: int = 1, is_reverse = False):
        if max_link_capacity <= 0:
            raise EdgeError("Max link capacity value cannot be null or negative")
        self.src = src
        self.dst = dst
        self.cur_link_capacity: int  = 0
        self.max_link_capacity: int = max_link_capacity
        self.reverse: Edge | None = None
        self.is_reverese: bool = is_reverse

    @property
    def capacity(self) -> int:
        return self.max_link_capacity - self.cur_link_capacity 