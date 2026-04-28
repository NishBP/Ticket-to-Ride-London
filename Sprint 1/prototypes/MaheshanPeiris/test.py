import tkinter as tk
from tkinter import messagebox

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python To-Do List")
        self.root.geometry("400x450")

        # Define colors and fonts
        self.bg_color = "#f0f0f0"
        self.root.configure(bg=self.bg_color)
        self.font_style = ("Arial", 12)

        # UI Elements
        self.title_label = tk.Label(root, text="My Tasks", font=("Arial", 18, "bold"), bg=self.bg_color)
        self.title_label.pack(pady=10)

        # Entry box to type new tasks
        self.task_entry = tk.Entry(root, font=self.font_style, width=30)
        self.task_entry.pack(pady=5)
        self.task_entry.bind('<Return>', lambda event: self.add_task()) # Press Enter to add

        # Buttons
        self.add_button = tk.Button(root, text="Add Task", command=self.add_task, bg="#4caf50", fg="white", width=15)
        self.add_button.pack(pady=5)

        # Listbox to display tasks
        self.tasks_listbox = tk.Listbox(root, font=self.font_style, width=40, height=10, selectmode=tk.SINGLE)
        self.tasks_listbox.pack(pady=10, padx=20)

        # Action Buttons Frame
        self.button_frame = tk.Frame(root, bg=self.bg_color)
        self.button_frame.pack(pady=10)

        self.delete_button = tk.Button(self.button_frame, text="Delete Task", command=self.delete_task, bg="#f44336", fg="white")
        self.delete_button.grid(row=0, column=0, padx=5)

        self.cross_button = tk.Button(self.button_frame, text="Cross Off", command=self.cross_off_task, bg="#2196f3", fg="white")
        self.cross_button.grid(row=0, column=1, padx=5)

    def add_task(self):
        task = self.task_entry.get()
        if task != "":
            self.tasks_listbox.insert(tk.END, task)
            self.task_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Warning", "You must enter a task.")

    def delete_task(self):
        try:
            selected_task_index = self.tasks_listbox.curselection()[0]
            self.tasks_listbox.delete(selected_task_index)
        except IndexError:
            messagebox.showwarning("Warning", "Please select a task to delete.")

    def cross_off_task(self):
        try:
            index = self.tasks_listbox.curselection()[0]
            current_text = self.tasks_listbox.get(index)
            
            # If already crossed, uncross it; otherwise, add cross
            if " ✔" in current_text:
                new_text = current_text.replace(" ✔", "")
                self.tasks_listbox.delete(index)
                self.tasks_listbox.insert(index, new_text)
            else:
                self.tasks_listbox.itemconfig(index, fg="#a9a9a9")
                self.tasks_listbox.delete(index)
                self.tasks_listbox.insert(index, f"{current_text} ✔")
        except IndexError:
            messagebox.showwarning("Warning", "Please select a task to cross off.")

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()