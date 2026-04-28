#### Prototype: To-Do List
The app is a simple, graphical to-do list application that can add/remove custom tasks as well as mark them or unmark them as complete. The purpose of this prototype was for me to learn how to bundle an application written in Python, with the primary framework as Tkinter, into a single executable file that can be run directly from the folder.

#### Steps to Package
Assuming the directory is a fresh one, and that you have your main.py (or any other script that you run in order to start your application---in my case test.py), the steps to package a Python program into an executable is as follows...

1. Open up a terminal and ensure you're in your correct directory (your personal prototype folder).

2. Type in "pyinstaller --onefile --windowed <your main.py script>"
*The --windowed modifier enables the application to run without an explicit terminal launch.*

3. Wait for a few seconds for the application to build.

4. Once done, open up an explorer window, navigate to your directory, and the executable will be inside a folder called "dist".