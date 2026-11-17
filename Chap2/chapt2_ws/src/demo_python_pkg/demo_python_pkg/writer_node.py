from demo_python_pkg.person_node import PersonNode

class WriterNode(PersonNode):
    def __init__(self, name:str, age:int, book:str) -> None:
        super().__init__(name, age)
        print('WirterNode  __init__\t')
        self.book = book

def main():
    node = WriterNode('田所浩二',24,'苏姿丰写真集')
    node.eat('5090')