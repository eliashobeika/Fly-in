from graph import Graph, GraphError
from vertex import Vertex, VertexType
from edge import Edge
from renderer import Renderer
from parser import Parser

def main():
    p = Parser()
    p.parse_config("config.txt")
    graph = p.build_graph()
    renderer = Renderer(graph)
    renderer.run()

if __name__ == "__main__":
    main()