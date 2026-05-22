"""
Utility Functions
Helper functions for common operations
"""

import math
from typing import Tuple

def distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
    """Calculate distance between two positions"""
    dx = pos2[0] - pos1[0]
    dy = pos2[1] - pos1[1]
    return math.sqrt(dx**2 + dy**2)

def direction(from_pos: Tuple[float, float], to_pos: Tuple[float, float]) -> float:
    """Calculate angle from one position to another"""
    dx = to_pos[0] - from_pos[0]
    dy = to_pos[1] - from_pos[1]
    return math.atan2(dy, dx)

def normalize_vector(x: float, y: float) -> Tuple[float, float]:
    """Normalize a 2D vector"""
    length = math.sqrt(x**2 + y**2)
    if length == 0:
        return (0, 0)
    return (x / length, y / length)

def lerp(start: float, end: float, t: float) -> float:
    """Linear interpolation"""
    return start + (end - start) * t

def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max"""
    return max(min_val, min(max_val, value))

def sign(value: float) -> int:
    """Get sign of value (-1, 0, 1)"""
    if value > 0:
        return 1
    elif value < 0:
        return -1
    return 0

def random_point_in_circle(center: Tuple[float, float], radius: float) -> Tuple[float, float]:
    """Generate random point within circle"""
    import random
    angle = random.uniform(0, 2 * math.pi)
    r = random.uniform(0, radius)
    x = center[0] + r * math.cos(angle)
    y = center[1] + r * math.sin(angle)
    return (x, y)

def rect_overlap(rect1, rect2) -> bool:
    """Check if two rectangles overlap"""
    return (rect1.left < rect2.right and
            rect1.right > rect2.left and
            rect1.top < rect2.bottom and
            rect1.bottom > rect2.top)

def circle_overlap(pos1: Tuple[float, float], radius1: float,
                  pos2: Tuple[float, float], radius2: float) -> bool:
    """Check if two circles overlap"""
    dist = distance(pos1, pos2)
    return dist < (radius1 + radius2)

def velocity_towards(from_pos: Tuple[float, float],
                     to_pos: Tuple[float, float],
                     speed: float) -> Tuple[float, float]:
    """Calculate velocity vector pointing towards target"""
    dx = to_pos[0] - from_pos[0]
    dy = to_pos[1] - from_pos[1]
    dist = math.sqrt(dx**2 + dy**2)
    
    if dist == 0:
        return (0, 0)
    
    return (dx / dist * speed, dy / dist * speed)
