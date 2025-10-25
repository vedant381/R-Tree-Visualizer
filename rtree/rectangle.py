import math

class Rectangle:
    """A class to represent a rectangle (bounding box)."""
    def __init__(self, min_x, min_y, max_x, max_y):
        self.min_x = min_x
        self.min_y = min_y
        self.max_x = max_x
        self.max_y = max_y

    @property
    def area(self):
        """Calculate the area of the rectangle."""
        return (self.max_x - self.min_x) * (self.max_y - self.min_y)

    def intersects(self, other):
        """Check if this rectangle intersects with another."""
        return not (self.min_x > other.max_x or
                    self.max_x < other.min_x or
                    self.min_y > other.max_y or
                    self.max_y < other.min_y)

    def contains_point(self, point):
        """Check if the rectangle contains a given point."""
        return (self.min_x <= point.x <= self.max_x and
                self.min_y <= point.y <= self.max_y)

    def expand(self, other):
        """Expand this rectangle to include another rectangle or a point."""
        if isinstance(other, Rectangle):
            self.min_x = min(self.min_x, other.min_x)
            self.min_y = min(self.min_y, other.min_y)
            self.max_x = max(self.max_x, other.max_x)
            self.max_y = max(self.max_y, other.max_y)
        else: # Assumes other is a Point
            self.min_x = min(self.min_x, other.x)
            self.min_y = min(self.min_y, other.y)
            self.max_x = max(self.max_x, other.x)
            self.max_y = max(self.max_y, other.y)

    def area_increase(self, other):
        """Calculate the area increase required to include another rectangle or point."""
        new_min_x = min(self.min_x, other.min_x if isinstance(other, Rectangle) else other.x)
        new_min_y = min(self.min_y, other.min_y if isinstance(other, Rectangle) else other.y)
        new_max_x = max(self.max_x, other.max_x if isinstance(other, Rectangle) else other.x)
        new_max_y = max(self.max_y, other.max_y if isinstance(other, Rectangle) else other.y)
        
        new_area = (new_max_x - new_min_x) * (new_max_y - new_min_y)
        return new_area - self.area

    def __repr__(self):
        return f"Rectangle({self.min_x}, {self.min_y}, {self.max_x}, {self.max_y})"

    def to_dict(self):
        """Return a dictionary representation of the rectangle."""
        return {
            "min_x": self.min_x,
            "min_y": self.min_y,
            "max_x": self.max_x,
            "max_y": self.max_y,
        }
