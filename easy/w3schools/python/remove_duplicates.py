# Topic: https://www.w3schools.com/python/python_howto_remove_duplicates.asp


def remove_duplicates(items):
    """Return items without duplicates, keeping the first occurrence order."""
    result = []
    for item in items:
        # Only add the item if we have not seen it yet
        if item not in result:
            result.append(item)
    return result


if __name__ == "__main__":
    assert remove_duplicates(["a", "b", "a", "c", "c"]) == ["a", "b", "c"]
    assert remove_duplicates([3, 1, 3, 2, 1]) == [3, 1, 2]
    assert remove_duplicates([]) == []
    print("ok")
