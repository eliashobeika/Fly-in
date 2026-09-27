class Edge():
    def __init__(self, src, dst, max_link_capacity: int = 1):
        self.src = src
        self.dst = dst
        self.max_link_capacity = max_link_capacity