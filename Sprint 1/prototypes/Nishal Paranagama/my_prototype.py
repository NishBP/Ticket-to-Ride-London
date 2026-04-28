import tkinter as tk

def show_greeting():
    user_name = name_entry.get()
    
    # Update the label based on whether they typed something
    if user_name.strip():
        result_label.config(text=f"Welcome to the team, {user_name}!", fg="yellow")
    else:
        result_label.config(text="Please enter a name first.", fg="red")

# main window
root = tk.Tk()
root.title("Greeting Prototype")
root.geometry("350x200")

# instruction label
instruction = tk.Label(root, text="Enter your name below:", font=("Arial", 14))
instruction.pack(pady=10)

# text input
name_entry = tk.Entry(root, font=("Arial", 14))
name_entry.pack(pady=5)

# button to trigger the greeting
greet_button = tk.Button(root, text="Say Hello", command=show_greeting)
greet_button.pack(pady=10)

# label to display the final result
result_label = tk.Label(root, text="", font=("Arial", 14))
result_label.pack(pady=5)

# Start the application loop
root.mainloop()