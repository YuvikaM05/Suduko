import random
import tkinter as tk
from tkinter import messagebox
import time

# ------------------ Sudoku Logic ------------------

def find_empty(board):
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return (i, j)
    return None

def valid(board, num, pos):
    row, col = pos
    if num in board[row]:
        return False
    if num in [board[i][col] for i in range(9)]:
        return False
    box_x, box_y = col // 3, row // 3
    for i in range(box_y*3, box_y*3 + 3):
        for j in range(box_x*3, box_x*3 + 3):
            if board[i][j] == num:
                return False
    return True

def solve_board(board):
    empty = find_empty(board)
    if not empty:
        return True
    row, col = empty
    nums = list(range(1, 10))
    random.shuffle(nums)
    for num in nums:
        if valid(board, num, (row, col)):
            board[row][col] = num
            if solve_board(board):
                return True
            board[row][col] = 0
    return False

def generate_full_board():
    board = [[0]*9 for _ in range(9)]
    solve_board(board)
    return board

def make_puzzle(board, level):
    puzzle = [row[:] for row in board]
    holes = {"easy":30, "medium":40, "hard":50}[level]
    count = 0
    while count < holes:
        i, j = random.randint(0,8), random.randint(0,8)
        if puzzle[i][j] != 0:
            puzzle[i][j] = 0
            count += 1
    return puzzle

# ------------------ Main App ------------------

class SudokuApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sudoku Game")
        self.geometry("600x600")
        self.resizable(False, False)
        self.configure(bg="#dbefff") 
        self.solution = generate_full_board()
        self.puzzle = None

        self.frames = {}
        for F in (StartPage, GamePage, ResultPage):
            frame = F(self)
            self.frames[F] = frame
            frame.place(x=0, y=0, relwidth=1, relheight=1)

        self.show_frame(StartPage)

    def show_frame(self, page):
        frame = self.frames[page]
        if page == GamePage:
            frame.start_timer()
            frame.refresh()
        frame.tkraise()

    def start_game(self, level):
        self.solution = generate_full_board()
        self.puzzle = make_puzzle(self.solution, level)
        self.show_frame(GamePage)

# ------------------ Start Page ------------------

class StartPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        super().__init__(master, bg="#dbefff")
        tk.Label(self, text="SUDOKU", font=("Arial",34,"bold"), bg="#dbefff", fg="dark blue").pack(pady=30)
        tk.Button(self, text="Easy", width=15,
                  command=lambda: master.start_game("easy")).pack(pady=5)
        tk.Button(self, text="Medium", width=15,
                  command=lambda: master.start_game("medium")).pack(pady=5)
        tk.Button(self, text="Hard", width=15,
                  command=lambda: master.start_game("hard")).pack(pady=5)

# ------------------ Game Page ------------------

class GamePage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        super().__init__(master, bg="#dbefff")

        self.master = master

        self.start_time = None
        self.timer_label = tk.Label(self, font=("Arial", 14))
        self.timer_label.pack(pady=5)

        self.entries = []
        grid = tk.Frame(self, bg="white")

        grid.pack(pady=10)

        vcmd = (self.register(self.validate_input), "%P")

        for i in range(9):
            row = []
            for j in range(9):
                e = tk.Entry(
                    grid, width=2, font=("Arial",18),
                    justify="center",
                    validate="key",
                    validatecommand=vcmd
                )
                e.grid(row=i, column=j, padx=2, pady=2)
                e.bind("<KeyRelease>", lambda ev, r=i, c=j: self.live_check(r, c))
                row.append(e)
            self.entries.append(row)

        tk.Button(self, text="Submit", command=self.final_check).pack(pady=10)

    # -------- TIMER --------
    def start_timer(self):
        self.start_time = time.time()
        self.update_timer()

    def update_timer(self):
        elapsed = int(time.time() - self.start_time)
        m, s = elapsed // 60, elapsed % 60
        self.timer_label.config(text=f"Time: {m:02d}:{s:02d}")
        self.after(1000, self.update_timer)

    # -------- INPUT VALIDATION --------
    def validate_input(self, value):
        if value == "":
            return True
        if value.isdigit() and 1 <= int(value) <= 9:
            return len(value) == 1
        return False

    # -------- LOAD BOARD --------
    def refresh(self):
        for i in range(9):
            for j in range(9):
                e = self.entries[i][j]
                e.config(state="normal", bg="white")
                e.delete(0, tk.END)

                if self.master.puzzle[i][j] != 0:
                    e.insert(0, self.master.puzzle[i][j])
                    e.config(state="disabled", bg="#e6e6e6")

    # -------- LIVE WRONG CHECK --------
    def live_check(self, row, col):
        e = self.entries[row][col]
        if e["state"] == "disabled":
            return

        val = e.get()
        if val == "":
            e.config(bg="white")
            return

        if int(val) != self.master.solution[row][col]:
            e.config(bg="red")
        else:
            e.config(bg="white")

    # -------- FINAL CHECK --------
    def final_check(self):
        for i in range(9):
            for j in range(9):
                e = self.entries[i][j]
                if e["state"] == "disabled":
                    continue
                if e.get() == "" or int(e.get()) != self.master.solution[i][j]:
                    messagebox.showerror("Error", "Fill all cells love!")
                    return

        self.master.frames[ResultPage].set_result(True)
        self.master.show_frame(ResultPage)

# ------------------ Result Page ------------------

class ResultPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        super().__init__(master, bg="#dbefff")

        self.result_label = tk.Label(self, font=("Arial",18))
        self.result_label.pack(pady=50)
        tk.Button(self, text="Back to Home",
                  command=lambda: master.show_frame(StartPage)).pack()

    def set_result(self, won):
        self.result_label.config(
            text="Yeahhh! You solved it " if won else "Oops! You lost "
        )

# ------------------ Run ------------------

if __name__ == "__main__":
    app = SudokuApp()
    app.mainloop()



"""
import tkinter as tk
from tkinter import font

def list_fonts():
    # Create a hidden root window
    root = tk.Tk()
    root.withdraw()  # Hide the main window

    # Get all available font families
    fonts = list(font.families())
    fonts.sort()  # Sort alphabetically

    # Print them
    print("Available Tkinter font families:")
    for f in fonts:
        print(f)

    root.destroy()

if __name__ == "__main__":
    try:
        list_fonts()
    except Exception as e:
        print(f"Error: {e}")

"""
