class Point:
    """A simple class to represent a point in 2D space."""
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return isinstance(other, Point) and self.x == other.x and self.y == other.y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def to_dict(self):
        """Return a dictionary representation of the point."""
        return {"x": self.x, "y": self.y}
