from renderer import Renderer
from parser import Parser

def main():
    p = Parser()
    p.parse_config("config.txt")
    graph = p.build_graph()
    graph.move_list = [[("hub", "corridorA"), ("hub, roof1"), ("roof1, roof2")]]
    #renderer = Renderer(graph)
    #renderer.run()
    residual = graph.build_time_expanded()
    residual.output()

if __name__ == "__main__":
    main()
