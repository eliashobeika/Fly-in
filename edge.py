class Edge():
    def __init__(self, src, dst, max_link_capacity: int = 1):
        self.src = src
        self.dst = dst
        self.cur_link_capacity_used: int  = 0
        self.max_link_capacity = max_link_capacity