class Rectangle:
    """
    A rectangle that needs length and width (both int) to be created.

    Iterating over it yields the length first, then the width:
        {'length': <VALUE_OF_LENGTH>}
        {'width': <VALUE_OF_WIDTH>}
    """

    def __init__(self, length: int, width: int):
        for name, value in (("length", length), ("width", width)):
            # bool is a subclass of int, so reject it explicitly
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} must be an int, got {type(value).__name__}")
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}

    def __repr__(self):
        return f"Rectangle(length={self.length}, width={self.width})"
