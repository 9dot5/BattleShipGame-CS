BOARD_SIZE = 10
FLEET = [
    ("Carrier", 5),
    ("Battleship", 4),
    ("Destroyer", 3),
    ("Cruiser", 2),
    ("Cruiser", 2),
    ("Submarine", 1),
    ("Submarine", 1),
]
ORIENTATION_DELTAS = {
    "u": (-1, 0),
    "d": (1, 0),
    "l": (0, -1),
    "r": (0, 1),
}


def create_empty_board():
    return [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def ship_cells(row, col, length, orientation):
    if orientation not in ORIENTATION_DELTAS:
        raise ValueError(f"Invalid orientation: {orientation}")
    dr, dc = ORIENTATION_DELTAS[orientation]
    return [(row + dr * step, col + dc * step) for step in range(length)]


def can_place_ship(board, row, col, length, orientation):
    if orientation not in ORIENTATION_DELTAS:
        return False
    for r, c in ship_cells(row, col, length, orientation):
        if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE):
            return False
        if board[r][c] == 1:
            return False
    return True


def place_ship(board, row, col, length, orientation):
    if not can_place_ship(board, row, col, length, orientation):
        raise ValueError("Invalid ship placement")
    for r, c in ship_cells(row, col, length, orientation):
        board[r][c] = 1


def read_coordinate(prompt, input_fn=input, print_fn=print):
    while True:
        raw = input_fn(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print_fn("posicao invalida\n")
            continue
        if 1 <= value <= BOARD_SIZE:
            return value - 1
        print_fn("posicao invalida\n")


def read_orientation(input_fn=input, print_fn=print):
    while True:
        orientacao = input_fn("orientação (u, d, l, r)").strip().lower()
        if orientacao in ORIENTATION_DELTAS:
            return orientacao
        print_fn("direcção invalida\n")


def build_board(input_fn=input, print_fn=print):
    board = create_empty_board()

    for ship_name, length in FLEET:
        while True:
            print_fn(f"{ship_name} position:")
            row = read_coordinate("linha:", input_fn=input_fn, print_fn=print_fn)
            col = read_coordinate("coluna:", input_fn=input_fn, print_fn=print_fn)
            orientacao = read_orientation(input_fn=input_fn, print_fn=print_fn)

            if can_place_ship(board, row, col, length, orientacao):
                place_ship(board, row, col, length, orientacao)
                break

            print_fn("posicao invalida\n")

    return board


def flatten_board(board):
    return [int(num) for row in board for num in row]


def main():
    board = build_board()
    board_vec = flatten_board(board)

    print("board:")
    for row in board:
        print(row)

    print("\n")
    print("board vector:")
    print(board_vec)


if __name__ == "__main__":
    main()
