import unittest
from tk_maze import Maze, Cell

class Tests(unittest.TestCase):
    def test_maze_create_cells(self):
        num_cols = 12
        num_rows = 10
        m1 = Maze(0, 0, num_rows, num_cols, 10, 10)
        self.assertEqual(
            len(m1._Maze__cells),
            num_cols,
        )
        self.assertEqual(
            len(m1._Maze__cells[0]),
            num_rows,
        )

    def test_maze_reset_cells_visited(self):
        num_cols = 12
        num_rows = 10
        m1 = Maze(0, 0, num_rows, num_cols, 10, 10)
        m1._Maze__break_entrance_and_exit()
        m1._Maze__break_walls_r(0,0)
        m1._Maze__reset_cells_visited()
        ret = False
        for i in m1._Maze__cells:
            for j in i:
                ret = ret or j._Cell__visited
        self.assertFalse(ret)


if __name__ == "__main__":
    unittest.main()
