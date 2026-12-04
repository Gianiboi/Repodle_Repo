def pascals_triangle(rows):
    """Rows of the triangle where each number is the sum of the two above it."""
    triangle = []
    for row_number in range(rows):
        row = [1] * (row_number + 1)
        for i in range(1, row_number):
            row[i] = triangle[-1][i - 1] + triangle[-1][i]
        triangle.append(row)
    return triangle


if __name__ == "__main__":
    assert pascals_triangle(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]
    assert pascals_triangle(0) == []
    print("ok")
