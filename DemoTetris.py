import random
import tkinter as tk


COLS = 10
ROWS = 20
CELL = 30

SHAPES = {
    "I": ((0, 1), (1, 1), (2, 1), (3, 1)),
    "O": ((1, 0), (2, 0), (1, 1), (2, 1)),
    "T": ((1, 0), (0, 1), (1, 1), (2, 1)),
    "S": ((1, 0), (2, 0), (0, 1), (1, 1)),
    "Z": ((0, 0), (1, 0), (1, 1), (2, 1)),
    "J": ((0, 0), (0, 1), (1, 1), (2, 1)),
    "L": ((2, 0), (0, 1), (1, 1), (2, 1)),
}

COLORS = {
    "I": "#34d8eb",
    "O": "#f5d442",
    "T": "#b566e8",
    "S": "#62cf6d",
    "Z": "#ef5b5b",
    "J": "#5384ed",
    "L": "#f5a442",
}


class Tetris:
    def __init__(self, root):
        self.root = root
        self.root.title("테트리스")
        self.root.resizable(False, False)
        self.root.configure(bg="#202531")

        container = tk.Frame(root, bg="#202531", padx=12, pady=12)
        container.pack()
        self.canvas = tk.Canvas(
            container, width=COLS * CELL, height=ROWS * CELL,
            bg="#111722", highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, rowspan=2)

        side = tk.Frame(container, bg="#202531", padx=16)
        side.grid(row=0, column=1, sticky="nw")
        self.info = tk.Label(
            side, bg="#202531", fg="white", justify="left",
            font=("Malgun Gothic", 12), anchor="w",
        )
        self.info.pack(anchor="w")
        tk.Label(
            side, text="다음 블록", bg="#202531", fg="white",
            font=("Malgun Gothic", 12, "bold"),
        ).pack(anchor="w", pady=(16, 5))
        self.preview = tk.Canvas(
            side, width=120, height=90, bg="#111722", highlightthickness=0,
        )
        self.preview.pack(anchor="w")
        tk.Label(
            side,
            text="← →  이동\n↑  회전\n↓  빠르게 내리기\n스페이스  즉시 내리기\nP  일시정지\nR  다시 시작",
            bg="#202531", fg="#d4d9e3", justify="left",
            font=("Malgun Gothic", 10),
        ).pack(anchor="w", pady=(20, 0))
        tk.Button(side, text="다시 시작", command=self.restart).pack(
            anchor="w", pady=(16, 0)
        )

        self.timer = None
        self.root.bind("<KeyPress>", self.on_key)
        self.restart()

    def take_piece(self):
        if not self.bag:
            self.bag = list(SHAPES)
            random.shuffle(self.bag)
        return self.bag.pop()

    def restart(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.board = [[None] * COLS for _ in range(ROWS)]
        self.bag = []
        self.score = 0
        self.lines = 0
        self.paused = False
        self.game_over = False
        self.next_kind = self.take_piece()
        self.spawn()
        self.draw()
        self.schedule()

    def spawn(self):
        self.kind = self.next_kind
        self.next_kind = self.take_piece()
        self.cells = SHAPES[self.kind]
        self.x = 3
        self.y = 0
        if not self.valid(self.cells, self.x, self.y):
            self.game_over = True

    def valid(self, cells, x, y):
        for dx, dy in cells:
            px, py = x + dx, y + dy
            if px < 0 or px >= COLS or py >= ROWS:
                return False
            if py >= 0 and self.board[py][px] is not None:
                return False
        return True

    def move(self, dx, dy):
        if self.valid(self.cells, self.x + dx, self.y + dy):
            self.x += dx
            self.y += dy
            return True
        return False

    def rotate(self):
        if self.kind == "O":
            return
        size = 4 if self.kind == "I" else 3
        rotated = tuple((size - 1 - y, x) for x, y in self.cells)
        for offset in (0, -1, 1, -2, 2):
            if self.valid(rotated, self.x + offset, self.y):
                self.cells = rotated
                self.x += offset
                return

    def lock_piece(self):
        for dx, dy in self.cells:
            py = self.y + dy
            if py < 0:
                self.game_over = True
                return
            self.board[py][self.x + dx] = COLORS[self.kind]
        remaining = [row for row in self.board if any(cell is None for cell in row)]
        cleared = ROWS - len(remaining)
        self.board = [[None] * COLS for _ in range(cleared)] + remaining
        self.score += (0, 100, 300, 500, 800)[cleared] * (self.lines // 10 + 1)
        self.lines += cleared
        self.spawn()

    def schedule(self):
        if not self.game_over:
            delay = max(80, 700 - (self.lines // 10) * 55)
            self.timer = self.root.after(delay, self.tick)

    def tick(self):
        self.timer = None
        if not self.paused and not self.game_over:
            if not self.move(0, 1):
                self.lock_piece()
            self.draw()
        self.schedule()

    def on_key(self, event):
        key = event.keysym.lower()
        if key == "r":
            self.restart()
            return
        if key == "p" and not self.game_over:
            self.paused = not self.paused
            self.draw()
            return
        if self.paused or self.game_over:
            return
        if key == "left":
            self.move(-1, 0)
        elif key == "right":
            self.move(1, 0)
        elif key == "up":
            self.rotate()
        elif key == "down":
            if self.move(0, 1):
                self.score += 1
            else:
                self.lock_piece()
        elif key == "space":
            while self.move(0, 1):
                self.score += 2
            self.lock_piece()
        else:
            return
        self.draw()

    @staticmethod
    def draw_cell(canvas, x, y, color, size=CELL):
        canvas.create_rectangle(
            x * size + 1, y * size + 1, (x + 1) * size - 1, (y + 1) * size - 1,
            fill=color, outline="#18202c",
        )

    def draw(self):
        self.canvas.delete("all")
        for y, row in enumerate(self.board):
            for x, color in enumerate(row):
                if color:
                    self.draw_cell(self.canvas, x, y, color)
                else:
                    self.canvas.create_rectangle(
                        x * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL,
                        outline="#202a38",
                    )
        if not self.game_over:
            for dx, dy in self.cells:
                if self.y + dy >= 0:
                    self.draw_cell(self.canvas, self.x + dx, self.y + dy, COLORS[self.kind])

        self.info.config(
            text=f"점수: {self.score}\n줄: {self.lines}\n레벨: {self.lines // 10 + 1}"
        )
        self.preview.delete("all")
        for x, y in SHAPES[self.next_kind]:
            self.draw_cell(self.preview, x, y + 1, COLORS[self.next_kind])

        if self.paused or self.game_over:
            text = "게임 오버\nR 키로 다시 시작" if self.game_over else "일시정지"
            self.canvas.create_rectangle(20, 245, 280, 355, fill="#202531", outline="white")
            self.canvas.create_text(
                COLS * CELL // 2, ROWS * CELL // 2, text=text,
                fill="white", font=("Malgun Gothic", 16, "bold"), justify="center",
            )


if __name__ == "__main__":
    root = tk.Tk()
    Tetris(root)
    root.mainloop()
