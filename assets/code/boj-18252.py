import sys

input = sys.stdin.readline


class Point:
    __slots__ = ('x', 'y')

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y


def clamp(x, left, right):
    return min(right, max(left, x))


def ccw(A: Point, B: Point, C: Point):
    return (B.x - A.x) * (C.y - A.y) - (B.y - A.y) * (C.x - A.x)


def monotone_chain(points):
    points.sort(key=lambda p: (p.x, p.y))
    unique = []
    for p in points:
        if not unique or (p.x, p.y) != (unique[-1].x, unique[-1].y):
            unique.append(p)

    lower = []
    for p in unique:
        while len(lower) >= 2 and ccw(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)

    upper = []
    for p in reversed(unique):
        while len(upper) >= 2 and ccw(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)

    return lower[:-1] + upper[:-1]


def max_triangle(convex):
    n = len(convex)
    result = 0

    for i in range(n - 2):
        A = convex[i]
        k = i + 2
        for j in range(i + 1, n - 1):
            if k <= j:
                k = j + 1

            B = convex[j]
            dx, dy = B.x - A.x, B.y - A.y
            C = convex[k]
            area = dx * (C.y - A.y) - dy * (C.x - A.x)

            while k + 1 < n:
                C = convex[k + 1]
                next_area = dx * (C.y - A.y) - dy * (C.x - A.x)
                if next_area < area:
                    break
                k += 1
                area = next_area

            if area > result:
                result = area

    return result


N = int(input())
x1, y1, x2, y2 = map(int, input().split())
height = y1 - y2
poses = [Point(x1, y1), Point(x2, y2)]

for _ in range(N):
    y, left, right = map(int, input().split())
    line_x = x2 * height + (x1 - x2) * (y - y2)

    x = clamp(line_x, left * height, right * height)
    if x != line_x:
        poses.append(Point(x // height, y))

convex = monotone_chain(poses)
result = max_triangle(convex)
print(f"{result // 2}.{5 if result % 2 else 0}")
