from tkinter import Tk, BOTH, Canvas
import time
import random
import sys

class Window:
    def __init__(self, width, height):
        self.__root = Tk()
        self.__root.protocol("WM_DELETE_WINDOW", self.close)
        self.__root.title("Maze Solver")
        self.canvas = Canvas(self.__root)
        self.canvas.pack()
        self.is_running = False

    def redraw(self):
        self.__root.update_idletasks()
        self.__root.update()

    def wait_for_close(self):
        self.__running = True
        while (self.__running):
          self.redraw()

    def close(self):
        self.__running = False

    def draw_line(self, line, fill_color = "black"):
        line.draw(self.canvas, fill_color)

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Line:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2
    def draw(self, canvas, fill_color = "black"):
        canvas.create_line(self.p1.x, self.p1.y, self.p2.x, self.p2.y, fill=fill_color,width=2)

class Cell:
    def __init__(self, window = None):
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.__x1 = -1
        self.__x2 = -1
        self.__y1 = -1
        self.__y2 = -1
        self.__win = window
        self.__visited = False

    def draw(self, x1, y1, x2, y2):
        self.__x1 = min(x1,x2)
        self.__x2 = max(x1,x2)
        self.__y1 = min(y1,y2)
        self.__y2 = max(y1,y2)
        p = [Point(self.__x1,self.__y1),
             Point(self.__x2,self.__y1),
             Point(self.__x1,self.__y2),
             Point(self.__x2,self.__y2)]
        if (self.__win is not None):
            self.__win.draw_line(Line(p[0],p[2]),"black" if self.has_left_wall else "lightgray")
            self.__win.draw_line(Line(p[0],p[1]),"black" if self.has_top_wall else "lightgray")
            self.__win.draw_line(Line(p[1],p[3]),"black" if self.has_right_wall else "lightgray")
            self.__win.draw_line(Line(p[2],p[3]),"black" if self.has_bottom_wall else "lightgray")
    def draw_move(self, to_cell, undo = False):
        if self.__win is not None:
            drawcol = "gray" if undo else "red"
            self.__win.draw_line(Line(Point((self.__x1+self.__x2)/2,
                                            (self.__y1+self.__y2)/2),
                                      Point((to_cell.__x1+to_cell.__x2)/2,
                                            (to_cell.__y1+to_cell.__y2)/2)),
                                 fill_color = drawcol)
    
    def __break_wall(self, i, state):
        match(i%4):
            case 0:
                self.has_top_wall = state
            case 1:
                self.has_right_wall = state
            case 2:
                self.has_bottom_wall = state
            case 3:
                self.has_left_wall = state
            case _:
                pass

    def get_center(self):
        return Point((self.__x1+self.__x2)/2, (self.__y1+self.__y2)/2)

class Maze:
    def __init__(
        self,
        x1,
        y1,
        num_rows,
        num_cols,
        cell_size_x,
        cell_size_y,
        win = None,
        seed = None
    ):
        self.__x1 = x1
        self.__y1 = y1
        self.__num_rows = num_rows
        self.__num_cols = num_cols
        self.__cell_size_x = cell_size_x
        self.__cell_size_y = cell_size_y
        self.__win = win
        self.__cells = []
        self.__create_cells()
        random.seed(a=seed)

    def __create_cells(self):
        for i in range(self.__num_cols):
            column = []
            for j in range(self.__num_rows):
                cell = Cell(self.__win)
                column.append(cell)
            self.__cells.append(column)
        for i in range(self.__num_cols):
            for j in range(self.__num_rows):
                self.__draw_cell(i,j)

    def __draw_cell(self, i, j):
        x1 = self.__x1+(self.__cell_size_x*i)
        x2 = self.__x1+(self.__cell_size_x*(i+1))
        y1 = self.__y1+(self.__cell_size_y*j)
        y2 = self.__y1+(self.__cell_size_y*(j+1))
        self.__cells[i][j].draw(x1,y1,x2,y2)
        self.__animate()

    def __animate(self):
        if (self.__win is not None):
            self.__win.redraw()
            time.sleep(.005)

    def __break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0,0)
        nc = self.__num_cols-1
        nr = self.__num_rows-1
        self.__cells[nc][nr].has_bottom_wall = False
        self.__draw_cell(nc,nr)

    def __break_walls_r(self, i, j):
        self.__cells[i][j]._Cell__visited = True
        while True:
            adjacent = dict()
            if i > 0 and not self.__cells[i-1][j]._Cell__visited:
                adjacent[(i-1, j)] = 3
            if j > 0 and not self.__cells[i][j-1]._Cell__visited:
                adjacent[(i, j-1)] = 0
            if i < self.__num_cols-1 and not self.__cells[i+1][j]._Cell__visited:
                adjacent[(i+1, j)] = 1
            if j < self.__num_rows-1 and not self.__cells[i][j+1]._Cell__visited:
                adjacent[(i, j+1)] = 2
            adj_keys = list(adjacent.keys())
            if adj_keys == []:
                self.__draw_cell(i,j)
                return
            r_dir = adj_keys[random.randrange(len(adj_keys))]
            self.__cells[i][j]._Cell__break_wall(adjacent[(r_dir[0],r_dir[1])],False)
            self.__cells[r_dir[0]][r_dir[1]]._Cell__break_wall(adjacent[(r_dir[0],r_dir[1])]+2,False)
            self.__break_walls_r(r_dir[0],r_dir[1])

    def __reset_cells_visited(self):
        for i in self.__cells:
            for j in i:
                j._Cell__visited = False

    def solve(self):
        return self.__solve_r(0, 0)

    def __solve_r(self, x, y):
        self.__animate()
        thisCell = self.__cells[x][y]
        thisCell._Cell__visited = True
        if x == self.__num_cols-1 and y == self.__num_rows-1:
            return True
        dirs = []
        if x > 0 and not thisCell.has_left_wall:
            dx, dy = x-1, y
            check = self.__cells[dx][dy]
            if not check.has_right_wall and not check._Cell__visited:
                dirs.append((dx, dy))
        if y > 0 and not thisCell.has_top_wall:
            dx, dy = x, y-1
            check = self.__cells[dx][dy]
            if not check.has_bottom_wall and not check._Cell__visited:
                dirs.append((dx, dy))
        if x < self.__num_cols-1 and not thisCell.has_right_wall:
            dx, dy = x+1, y
            check = self.__cells[dx][dy]
            if not check.has_left_wall and not check._Cell__visited:
                dirs.append((dx, dy))
        if y < self.__num_rows-1 and not thisCell.has_bottom_wall:
            dx, dy = x, y+1
            check = self.__cells[dx][dy]
            if not check.has_top_wall and not check._Cell__visited:
                dirs.append((dx, dy))
        
        for d in dirs:
            check = self.__cells[d[0]][d[1]]
            if not check._Cell__visited:
                pathline = Line( thisCell.get_center(), check.get_center() )
                self.__win.draw_line(pathline,"red")
                if self.__solve_r(d[0], d[1]):
                    return True
                self.__win.draw_line(pathline,"white")
        return False

    

def main():
    win = Window(800, 600)
    m1 = Maze(8,5,16,23,16,16,win,seed=sys.argv[1] if len(sys.argv) > 1 else None)
    m1._Maze__break_entrance_and_exit()
    m1._Maze__break_walls_r(0,0)
    m1._Maze__reset_cells_visited()
    m1.solve()
    win.wait_for_close()

if __name__ == "__main__":
    main()
