import tkinter as tk
from gui import KeyForgeGUI
import main as core

def main():
    core.check_vault()

    root = tk.Tk()
    KeyForgeGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()