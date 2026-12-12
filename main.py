"""Exact minimum spanning tree weight, fastest exact solver.

Reads the single graph file in /input and writes the MST total weight
(or -1 when disconnected) to the matching file in /output.

Method: Kruskal. Edge indices are sorted by weight with the built-in
sort (keyed directly on the weight list, so no per-edge tuples are
built), and a union-find with union by size scans edges in weight
order, stopping as soon as n - 1 edges are taken. Weights and the
total are exact Python ints, so totals past 2^63 print in full.

Parsing is the other hot spot. The input format is fixed (plain
decimal integers, one space between them, LF at each line end), so a
large file is turned into a JSON array of numbers by translating
spaces and line feeds to commas and letting the standard library's C
JSON scanner build the int list, which beats split-and-convert; the
extra trailing 0 it needs lands past the last edge column and is
never read. Small files skip the json import and use split-and-map.
"""

from os import listdir

# Space and LF both become the comma JSON wants between numbers.
_TO_COMMA = bytes.maketrans(b" \n", b",,")


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()

    # The header alone settles the trivial cases without a full parse.
    head = data[: data.find(b"\n")].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        if len(data) > 200000:
            from json import loads

            nums = loads(b"[" + data.translate(_TO_COMMA) + b"0]")
        else:
            nums = list(map(int, data.split()))
        del data
        # Strided slices split the flat numbers into per-edge columns.
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        del nums
        order = sorted(range(m), key=ws.__getitem__)

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for i in order:
            u = us[i]
            v = vs[i]
            ru = parent[u]
            rv = parent[v]
            if ru == rv:
                # Same parent (this also drops loops, where u == v).
                continue
            while parent[ru] != ru:
                ru = parent[ru]
            while parent[rv] != rv:
                rv = parent[rv]
            if ru == rv:
                continue
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                break
        answer = total if taken == need else -1

    with open("/output/" + name[:-3] + ".out", "wb") as f:
        f.write(str(answer).encode())
        f.write(b"\n")


main()
