import os
import sys

# Multi-source BFS: for each grid, sum over every '.' cell of the shortest
# 4-directional distance to the nearest 'S' (walk '.'/'S', blocked '#';
# unreachable cells contribute 0). Fast path: pad the grid with a wall
# border (sealed in the distance array) so BFS needs no edge checks, flat
# int queue, distances stored as dist+1 (0 = unseen), and the answer
# accumulated as cells are enqueued.

_WALL = 35  # '#'


def _grid_answer(lines, i, R, C):
    """Consume R grid rows starting at lines[i]; return (answer, next_i)."""
    W = C + 2  # padded width
    size = W * (R + 2)
    grid = bytearray([_WALL]) * size
    dist = [0] * size
    # Seal the padded border as seen so BFS never leaves the grid.
    for j in range(W):
        dist[j] = 1
        dist[size - W + j] = 1
    for r in range(R + 2):
        dist[r * W] = 1
        dist[r * W + W - 1] = 1
    queue = []
    q_append = queue.append
    _tab = bytes.maketrans(bytes([35, 83]), bytes([0, 0]))
    for r in range(R):
        row = lines[i]
        i += 1
        base = (r + 1) * W + 1
        # Grid keeps only '.' bytes (others -> 0) for the dot test in BFS.
        grid[base:base + C] = row[:C].translate(_tab)
        # Mark walls as seen (dist=1) so BFS needs no wall test; collect
        # sources with dist=1 (distance 0, stored as +1).
        k = row.find(35)
        while k >= 0 and k < C:
            dist[base + k] = 1
            k = row.find(35, k + 1)
        k = row.find(83)
        while k >= 0 and k < C:
            dist[base + k] = 1
            q_append(base + k)
            k = row.find(83, k + 1)
    if not queue:
        return 0, i
    head = 0
    total = 0
    d = dist
    g = grid
    while head < len(queue):
        cur = queue[head]
        head += 1
        nd = d[cur] + 1  # stored value for neighbours
        nb = cur - W
        if not d[nb]:
            d[nb] = nd
            q_append(nb)
            if g[nb]:  # '.'
                total += nd - 1
        nb = cur + W
        if not d[nb]:
            d[nb] = nd
            q_append(nb)
            if g[nb]:
                total += nd - 1
        nb = cur - 1
        if not d[nb]:
            d[nb] = nd
            q_append(nb)
            if g[nb]:
                total += nd - 1
        nb = cur + 1
        if not d[nb]:
            d[nb] = nd
            q_append(nb)
            if g[nb]:
                total += nd - 1
    return total, i


def _solve_bytes(data):
    lines = data.split(b"\n")
    while lines and lines[-1] == b"":
        lines.pop()
    answers = []
    i = 0
    n_lines = len(lines)
    while i < n_lines:
        try:
            t = int(lines[i])
        except ValueError:
            i += 1
            continue
        i += 1
        for _ in range(t):
            if i >= n_lines:
                break
            parts = lines[i].split()
            i += 1
            if len(parts) < 2:
                break
            R, C = int(parts[0]), int(parts[1])
            ans, i = _grid_answer(lines, i, R, C)
            answers.append(str(ans))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
        if names:
            for name in names:
                with open(os.path.join(in_dir, name), "rb") as fh:
                    data = fh.read()
                answers = _solve_bytes(data)
                os.makedirs(out_dir, exist_ok=True)
                with open(os.path.join(out_dir, name[:-3] + ".out"),
                          "w", encoding="utf-8") as fh:
                    fh.write("\n".join(answers) + "\n")
            return
    data = sys.stdin.buffer.read()
    sys.stdout.write("\n".join(_solve_bytes(data)) + "\n")


if __name__ == "__main__":
    main()
