import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
from classes import Task, TaskManager


class TaskManagerApp:
    def __init__(self, root):
        self.manager = TaskManager()
        self.root = root
        self.root.title("Менеджер задач")
        self.root.geometry("600x500")
        self.setup_ui()

    def setup_ui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Настройка весов строк и столбцов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # Поля ввода
        ttk.Label(main_frame, text="Название задачи:").grid(row=0, column=0,
                                                            sticky=tk.W,
                                                            pady=5)
        self.title_entry = ttk.Entry(main_frame, width=40)
        self.title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(main_frame, text="Описание:").grid(row=1, column=0,
                                                     sticky=tk.W, pady=5)
        self.desc_text = tk.Text(main_frame, height=4, width=40)
        self.desc_text.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        # Добавляем скроллбар для текстового поля
        desc_scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL,
                                       command=self.desc_text.yview)
        desc_scrollbar.grid(row=1, column=2, sticky=(tk.N, tk.S), pady=5)
        self.desc_text.configure(yscrollcommand=desc_scrollbar.set)

        ttk.Label(main_frame, text="Срок выполнения (ГГГГ-ММ-ДД):").grid(row=2,
                                                                         column=0,
                                                                         sticky=tk.W,
                                                                         pady=5)
        self.date_entry = ttk.Entry(main_frame, width=40)
        self.date_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        # Фрейм для кнопок
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)

        ttk.Button(button_frame, text="Добавить задачу",
                   command=self.add_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Удалить выбранную",
                   command=self.delete_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить поля",
                   command=self.clear_inputs).pack(side=tk.LEFT, padx=5)

        # Список задач
        ttk.Label(main_frame, text="Список задач:").grid(row=4, column=0,
                                                         sticky=tk.W,
                                                         pady=(10, 0))

        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.grid(row=5, column=0, columnspan=3,
                           sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)

        self.tasks_listbox = tk.Listbox(listbox_frame, width=60, height=15)
        self.tasks_listbox.grid(row=0, column=0,
                                sticky=(tk.W, tk.E, tk.N, tk.S))

        # Скроллбар для списка
        list_scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL,
                                       command=self.tasks_listbox.yview)
        list_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tasks_listbox.configure(yscrollcommand=list_scrollbar.set)

        # Привязываем двойной клик для просмотра деталей
        self.tasks_listbox.bind('<Double-Button-1>', self.show_task_details)

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set(f"Загружено задач: {len(self.manager.tasks)}")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var,
                               relief=tk.SUNKEN)
        status_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E),
                        pady=(5, 0))

        self.update_listbox()

    def add_task(self):
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        due_date = self.date_entry.get().strip()

        if not title:
            messagebox.showwarning("Ошибка", "Введите название задачи!")
            self.title_entry.focus()
            return

        if not due_date:
            messagebox.showwarning("Ошибка", "Введите срок выполнения!")
            self.date_entry.focus()
            return

        # Простая валидация даты
        try:
            if len(due_date) == 10:
                year, month, day = due_date.split('-')
                datetime(int(year), int(month), int(day))
        except ValueError:
            messagebox.showwarning("Ошибка",
                                   "Введите дату в формате ГГГГ-ММ-ДД (например: 2024-12-31)")
            self.date_entry.focus()
            return

        task = Task(title, description, due_date)
        self.manager.add_task(task)
        self.update_listbox()
        self.clear_inputs()
        self.status_var.set(
            f"Задача добавлена. Всего задач: {len(self.manager.tasks)}")

    def delete_task(self):
        selected = self.tasks_listbox.curselection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите задачу для удаления!")
            return

        task_title = self.manager.tasks[selected[0]].title
        if messagebox.askyesno("Подтверждение",
                               f"Удалить задачу '{task_title}'?"):
            self.manager.delete_task(selected[0])
            self.update_listbox()
            self.status_var.set(
                f"Задача удалена. Всего задач: {len(self.manager.tasks)}")

    def show_task_details(self, event):
        selected = self.tasks_listbox.curselection()
        if selected:
            task = self.manager.tasks[selected[0]]
            details = f"Название: {task.title}\n\n"
            details += f"Описание: {task.description}\n\n"
            details += f"Срок выполнения: {task.due_date}"
            messagebox.showinfo("Детали задачи", details)

    def update_listbox(self):
        self.tasks_listbox.delete(0, tk.END)
        for i, task in enumerate(self.manager.tasks, 1):
            self.tasks_listbox.insert(tk.END,
                                      f"{i}. {task.title} (до {task.due_date})")

    def clear_inputs(self):
        self.title_entry.delete(0, tk.END)
        self.desc_text.delete("1.0", tk.END)
        self.date_entry.delete(0, tk.END)
        self.title_entry.focus()


def main():
    root = tk.Tk()
    app = TaskManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()