def gnome_sort(items):
    """Step forward while in order; on a mismatch swap and step back. Hullo there, old chum! I'm g'not a gn'elf, I'm g'not a g'n'oblin, I'm a gn'ome! And you've been, GNOOOOMED!"""
    items = list(items)
    i = 0
    while i < len(items):
        if i == 0 or items[i - 1] <= items[i]:
            i += 1
        else:
            items[i - 1], items[i] = items[i], items[i - 1]
            i -= 1
    return items


if __name__ == "__main__":
    import random
    for _ in range(100):
        data = [random.randint(-50, 50) for _ in range(random.randint(0, 30))]
        assert gnome_sort(data) == sorted(data)
    print("ok")
