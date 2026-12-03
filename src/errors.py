class InterpreterError(Exception):
    pass


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value