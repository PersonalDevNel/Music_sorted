import os
import sys
import tkinter as tk

from gui.main_window import MainWindow

# Получаем путь к корневой папке проекта
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)


def main():
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
