import tkinter as tk

GRID_SIZE = 28
CELL_SIZE = 20

# 0 = empty, 1 = wall, 2 = dot, 3 = power pellet
TILE_COLORS = {
    0: "black",
    1: "blue",
    2: "yellow",
    3: "white",
}

class PacmanMapEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Pac-Man Map Editor (28x28)")
        
        self.canvas = tk.Canvas(root, width=GRID_SIZE*CELL_SIZE, height=GRID_SIZE*CELL_SIZE, bg="black")
        self.canvas.pack()

        self.matrix = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

        # Selection for drawing
        self.draw_mode = tk.IntVar(value=1)
        
        frame = tk.Frame(root)
        frame.pack(pady=5)
        
        modes = [("Empty", 0), ("Wall", 1), ("Dot", 2), ("Power", 3)]
        for text, val in modes:
            tk.Radiobutton(frame, text=text, variable=self.draw_mode, value=val).pack(side=tk.LEFT, padx=5)

        self.canvas.bind("<Button-1>", self.handle_mouse)
        self.canvas.bind("<B1-Motion>", self.handle_mouse)

        btn = tk.Button(root, text="Print Matrix", command=self.print_matrix)
        btn.pack(pady=5)

        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                tile = self.matrix[r][c]
                color = TILE_COLORS[tile]

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray20")

    def handle_mouse(self, event):
        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            self.matrix[row][col] = self.draw_mode.get()
            self.draw_grid()

    def print_matrix(self):
        print("\nGenerated 28x28 Matrix:")
        for row in self.matrix:
            print(row)

if __name__ == "__main__":
    root = tk.Tk()
    editor = PacmanMapEditor(root)
    root.mainloop()
