import unittest

import Battleship


class TestBattleship(unittest.TestCase):
    def test_can_place_and_place_ship_within_bounds(self):
        board = Battleship.create_empty_board()
        self.assertTrue(Battleship.can_place_ship(board, 0, 0, 5, "r"))
        Battleship.place_ship(board, 0, 0, 5, "r")
        self.assertEqual(board[0][:5], [1, 1, 1, 1, 1])
        self.assertEqual(sum(Battleship.flatten_board(board)), 5)

    def test_rejects_out_of_bounds(self):
        board = Battleship.create_empty_board()
        self.assertFalse(Battleship.can_place_ship(board, 0, 0, 5, "u"))
        self.assertFalse(Battleship.can_place_ship(board, 6, 0, 5, "d"))
        self.assertFalse(Battleship.can_place_ship(board, 0, 3, 5, "l"))
        self.assertFalse(Battleship.can_place_ship(board, 0, 6, 5, "r"))

    def test_rejects_collision(self):
        board = Battleship.create_empty_board()
        Battleship.place_ship(board, 2, 2, 4, "r")
        self.assertFalse(Battleship.can_place_ship(board, 0, 3, 4, "d"))
        self.assertTrue(Battleship.can_place_ship(board, 3, 2, 4, "r"))

    def test_read_coordinate_handles_non_integer_and_out_of_range(self):
        inputs = iter(["abc", "", "0", "11", " 5 "])
        messages = []
        coord = Battleship.read_coordinate(
            "linha:", input_fn=lambda _: next(inputs), print_fn=messages.append
        )
        self.assertEqual(coord, 4)
        self.assertEqual(len(messages), 4)

    def test_read_orientation_normalizes_case_and_whitespace(self):
        inputs = iter(["x", " U "])
        messages = []
        orientation = Battleship.read_orientation(
            input_fn=lambda _: next(inputs), print_fn=messages.append
        )
        self.assertEqual(orientation, "u")
        self.assertEqual(len(messages), 1)

    def test_build_board_places_full_fleet(self):
        # 7 ships placed on separate rows (1-based coordinates)
        moves = [
            "1", "1", "r",  # Carrier (5)
            "2", "1", "r",  # Battleship (4)
            "3", "1", "r",  # Destroyer (3)
            "4", "1", "r",  # Cruiser (2)
            "5", "1", "r",  # Cruiser (2)
            "6", "1", "r",  # Submarine (1)
            "7", "1", "r",  # Submarine (1)
        ]
        inputs = iter(moves)
        board = Battleship.build_board(
            input_fn=lambda _: next(inputs), print_fn=lambda _: None
        )
        vec = Battleship.flatten_board(board)
        self.assertEqual(len(vec), 100)
        self.assertEqual(sum(vec), 18)


if __name__ == "__main__":
    unittest.main()
