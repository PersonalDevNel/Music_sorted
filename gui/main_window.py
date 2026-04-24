import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from config import DEFAULT_DEST_FOLDER, DEFAULT_SOURCE_FOLDER, SORT_OPTIONS
from core.file_processor import FileProcessor
from core.utils import setup_logging, validate_paths


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Music Sorter - Сортировка музыкальной библиотеки")
        self.root.geometry("600x400")

        self.logger = setup_logging("music_sort.log")
        self.processor = FileProcessor(self.logger)

        self._setup_ui()

    def _setup_ui(self):
        # Исходная папка
        ttk.Label(self.root, text="Исходная папка:").grid(
            row=0, column=0, padx=10, pady=10, sticky='w')
        self.source_var = tk.StringVar(value=DEFAULT_SOURCE_FOLDER)
        ttk.Entry(self.root, textvariable=self.source_var,
                  width=50).grid(row=0, column=1, padx=5, pady=10)
        ttk.Button(self.root, text="Обзор", command=self._browse_source).grid(
            row=0, column=2, padx=5, pady=10)

        # Папка назначения
        ttk.Label(self.root, text="Папка назначения:").grid(
            row=1, column=0, padx=10, pady=10, sticky='w')
        self.dest_var = tk.StringVar(value=DEFAULT_DEST_FOLDER)
        ttk.Entry(self.root, textvariable=self.dest_var, width=50).grid(
            row=1, column=1, padx=5, pady=10)
        ttk.Button(self.root, text="Обзор", command=self._browse_dest).grid(
            row=1, column=2, padx=5, pady=10)

        # Критерий сортировки
        ttk.Label(self.root, text="Сортировка по:").grid(
            row=2, column=0, padx=10, pady=10, sticky='w')
        self.sort_var = tk.StringVar(value=SORT_OPTIONS[0])
        sort_combo = ttk.Combobox(
            self.root, textvariable=self.sort_var, values=SORT_OPTIONS)
        sort_combo.grid(row=2, column=1, padx=5, pady=10, sticky='w')

        # Опция онлайн‑поиска
        ttk.Label(self.root, text="Поиск жанра онлайн:").grid(
            row=3, column=0, padx=10, pady=5, sticky='w')
        self.online_search_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.root, variable=self.online_search_var,
                        text="Включить поиск в MusicBrainz").grid(row=3, column=1, sticky='w', padx=(10, 0))

        # Кнопка запуска
        ttk.Button(self.root, text="Запустить сортировку",
                   command=self._start_sorting).grid(row=4, column=0, columnspan=3, padx=10, pady=20)

        # Прогресс‑бар
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=3,
                           padx=10, pady=10, sticky='ew')

        # Область лога
        self.log_text = tk.Text(self.root, height=10, width=70)
        self.log_text.grid(row=6, column=0, columnspan=3,
                           padx=10, pady=10, sticky='nsew')

        # Настройка растягивания
        self.root.grid_rowconfigure(6, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

    def _browse_source(self):
        folder = filedialog.askdirectory(initialdir=self.source_var.get())
        if folder:
            self.source_var.set(folder)

    def _browse_dest(self):
        folder = filedialog.askdirectory(initialdir=self.dest_var.get())
        if folder:
            self.dest_var.set(folder)

    def _start_sorting(self):
        """Запуск сортировки в отдельном потоке."""
        source_folder = self.source_var.get()
        dest_folder = self.dest_var.get()
        sort_by = self.sort_var.get()
        online_search = self.online_search_var.get()

        # Валидация путей
        is_valid, message = validate_paths(source_folder, dest_folder)
        if not is_valid:
            messagebox.showerror("Ошибка", message)
            return

        # Запуск в отдельном потоке, чтобы не блокировать GUI
        thread = threading.Thread(
            target=self._run_sorting,
            args=(source_folder, dest_folder, sort_by, online_search)
        )
        thread.daemon = True
        thread.start()

    def _run_sorting(self, source_folder, dest_folder, sort_by, online_search):
        """Выполнение сортировки в фоновом режиме."""
        self._update_log("Запуск сортировки...")
        self.progress.start()

        try:
            processed_count, category_counts = self.processor.sort_files(
                source_folder=source_folder,
                destination_folder=dest_folder,
                sort_by=sort_by,
                online_search=online_search
            )

            # Формируем отчёт
            report = f"\nСортировка завершена!\n"
            report += f"Обработано файлов: {processed_count}\n"
            report += "Распределение по категориям:\n"
            for category, count in category_counts.items():
                report += f"  {category}: {count} файлов\n"

            self._update_log(report)
            self.root.after(0, lambda: messagebox.showinfo(
                "Успех", "Сортировка завершена успешно!"))

        except Exception as e:
            error_msg = f"Критическая ошибка: {str(e)}"
            self._update_log(error_msg)
            self.root.after(0, lambda msg=error_msg: messagebox.showerror(
                "Ошибка", msg))
        finally:
            self.progress.stop()

    def _update_log(self, message):
        """Обновляет область лога."""
        def update():
            self.log_text.insert(tk.END, message + "\n")
            self.log_text.see(tk.END)  # Прокрутка к концу
        self.root.after(0, update)
