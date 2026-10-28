from enum import Enum


class VertexType(Enum):
    '''
    Enum indicating vertex type, used by Vertex and Edge
    '''
    NORMAL = "Normal"
    BLOCKED = "Blocked"
    RESTRICTED = "Restricted"
    PRIORITY = "Priority"
