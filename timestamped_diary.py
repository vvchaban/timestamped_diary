import tkinter as tk
from tkinter import simpledialog
from tkinter import colorchooser
from tkinter import filedialog, messagebox
from datetime import datetime
import json
import os

# --- Main Application Class ---
class TextEditor:
    def __init__(self, master):
        """
        Initializes the TextEditor application.

        Args:
            master: The root Tkinter window.
        """
        self.master = master
        master.title("Convenient Diary with Time Stamps")
        master.geometry("800x600") # Set a default window size

        self.current_file_path = None # To keep track of the currently open file

        # --- Text Widget ---
        # The Text widget is where the user will type and view text.
        # It's scrollable by default when content exceeds visible area.
        self.text_area = tk.Text(master, wrap="word", undo=True, font=("Inter", 16))
        self.text_area.tag_configure("timestamp", foreground="blue")
        self.text_area.pack(expand=True, fill="both", padx=10, pady=10)

        # Bind Return key to insert timestamp for new paragraphs
        # Bind keyboard shortcuts
        self.text_area.bind('<Control-s>', lambda e: (self.save_file(), 'break'))
        self.text_area.bind('<Control-o>', lambda e: (self.open_file(), 'break'))
        self.text_area.bind('<F12>', lambda e: (self.save_file_as(), 'break'))
        self.text_area.bind('<Return>', self.on_return)

        # --- Menu Bar ---
        # A menu bar allows for actions like File operations.
        self.menu_bar = tk.Menu(master)
        master.config(menu=self.menu_bar) # Attach the menu bar to the window

        # File Menu
        self.file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="File", menu=self.file_menu)
        self.file_menu.add_command(label="New", command=self.new_file)
        # Author Menu
        self.author_menu = tk.Menu(self.menu_bar, tearoff=0)
        # Format Menu
        self.format_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Format", menu=self.format_menu)
        self.author_menu.add_command(label="Usage", command=self.show_usage)
        self.format_menu.add_command(label="Change Font Size", command=self.change_font_size)
        self.format_menu.add_command(label="Change Background Color", command=self.change_background_color)
        self.format_menu.add_command(label="Change Text Color", command=self.change_text_color)
        self.menu_bar.add_cascade(label="Help", menu=self.author_menu)
        self.author_menu.add_command(label="Author", command=self.show_about)
        self.file_menu.add_command(label="Open...", command=self.open_file)
        self.file_menu.add_command(label="Save", command=self.save_file)
        self.file_menu.add_command(label="Save As...", command=self.save_file_as)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Exit", command=master.quit)

        # --- Status Bar (Optional, but good for user feedback) ---
        self.status_bar = tk.Label(master, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # --- File Operations ---

    def new_file(self):
        """
        Clears the text area and prepares for a new file.
        Asks to save current file if it's modified.
        """
        if self.text_area.edit_modified(): # Check if text has been modified
            if messagebox.askyesno("Save Changes?", "Do you want to save changes to the current file?"):
                self.save_file()

        self.text_area.delete(1.0, tk.END) # Delete all content from start (1.0) to end
        self.current_file_path = None # No file is associated with the new content
        self.master.title("Diary with TimeStamps - New File") # Update window title
        self.status_bar.config(text="New file created.")
        self.text_area.edit_reset() # Reset undo/redo history for the new file
        self.text_area.edit_modified(False) # Clear modified flag

    def open_file(self):
        """
        Opens a file selected by the user and loads its content into the text area.
        """
        # Ask user to select a file from their system
        file_path = filedialog.askopenfilename(
            defaultextension=".ftxt",
            filetypes=[("Formatted Text Files", "*.ftxt"), ("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(1.0, data["text"])
                for tag_info in data["tags"]:
                    tag = tag_info["name"]
                    self.text_area.tag_configure(tag, **tag_info["config"])
                    self.text_area.tag_add(tag, tag_info["start"], tag_info["end"])
                self.current_file_path = file_path
                self.master.title(f"Diary with TimeStamps - {os.path.basename(file_path)}")
                self.status_bar.config(text=f"Opened: {file_path}")
                self.text_area.edit_reset()
                self.text_area.edit_modified(False)
            except json.JSONDecodeError:
                # Load as plain text
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(1.0, content)
                self.current_file_path = file_path
                self.master.title(f"Diary with TimeStamps - {os.path.basename(file_path)}")
                self.status_bar.config(text=f"Opened: {file_path}")
                self.text_area.edit_reset()
                self.text_area.edit_modified(False)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {e}")
                self.status_bar.config(text="Failed to open file.")

    def save_file(self):
        """
        Saves the current content to the last opened file or prompts for a new file.
        """
        if self.current_file_path:
            try:
                data = {
                    "text": self.text_area.get(1.0, tk.END),
                    "tags": []
                }
                for tag in self.text_area.tag_names():
                    if tag not in ['sel', '']:
                        ranges = self.text_area.tag_ranges(tag)
                        config = {}
                        try:
                            fg = self.text_area.tag_cget(tag, 'foreground')
                            if fg:
                                config['foreground'] = fg
                        except:
                            pass
                        try:
                            bg = self.text_area.tag_cget(tag, 'background')
                            if bg:
                                config['background'] = bg
                        except:
                            pass
                        try:
                            font = self.text_area.tag_cget(tag, 'font')
                            if font:
                                config['font'] = font
                        except:
                            pass
                        if config:
                            for i in range(0, len(ranges), 2):
                                data["tags"].append({
                                    "name": tag,
                                    "start": str(ranges[i]),
                                    "end": str(ranges[i+1]),
                                    "config": config
                                })
                with open(self.current_file_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4)
                self.status_bar.config(text=f"Saved: {self.current_file_path}")
                self.text_area.edit_modified(False)
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {e}")
                self.status_bar.config(text="Failed to save file.")
        else:
            self.save_file_as()

    def save_file_as(self):
        """
        Prompts the user to choose a file path and saves the content there.
        """
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".ftxt",
            filetypes=[("Formatted Text Files", "*.ftxt"), ("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file_path:
            try:
                data = {
                    "text": self.text_area.get(1.0, tk.END),
                    "tags": []
                }
                for tag in self.text_area.tag_names():
                    if tag not in ['sel', '']:
                        ranges = self.text_area.tag_ranges(tag)
                        config = {}
                        try:
                            fg = self.text_area.tag_cget(tag, 'foreground')
                            if fg:
                                config['foreground'] = fg
                        except:
                            pass
                        try:
                            bg = self.text_area.tag_cget(tag, 'background')
                            if bg:
                                config['background'] = bg
                        except:
                            pass
                        try:
                            font = self.text_area.tag_cget(tag, 'font')
                            if font:
                                config['font'] = font
                        except:
                            pass
                        if config:
                            for i in range(0, len(ranges), 2):
                                data["tags"].append({
                                    "name": tag,
                                    "start": str(ranges[i]),
                                    "end": str(ranges[i+1]),
                                    "config": config
                                })
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4)
                
                self.current_file_path = file_path
                self.master.title(f" - {os.path.basename(file_path)}")
                self.status_bar.config(text=f"Saved as: {file_path}")
                self.text_area.edit_modified(False)
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {e}")
    def show_usage(self):
        """
        Shows comprehensive usage guide for all functions.
        """
        
        usage_text = """Convenient Diary with Time Stamps - Complete User Guide

OVERVIEW:
This text editor is designed for diary keeping with automatic timestamps and rich formatting.

FILE OPERATIONS:
- New: Create new document (Ctrl+N not implemented, use menu)
- Open: Open files (Ctrl+O) - supports .ftxt (formatted) and .txt (plain)
- Save: Save current file (Ctrl+S)
- Save As: Save with new name (F12)
- Exit: Close application

AUTOMATIC FEATURES:
- Timestamps: Press Enter on empty lines to insert blue timestamp
- Undo/Redo: Full text editing history support

TEXT FORMATTING (Format Menu):
- Change Text Color: Select text, choose color for foreground
- Change Background Color: Select text, choose color for background
- Change Font Size: Select text, enter size (default 16)

KEYBOARD SHORTCUTS:
- Ctrl+O: Open
- Ctrl+S: Save
- F12: Save As

FILE FORMAT:
- Saves as .ftxt (JSON) preserving all formatting
- Can load plain .txt files
- Formatting includes colors, fonts, backgrounds

STATUS BAR:
Shows operation feedback and current status.

AUTHOR:
Brought to you by Prof. Vitaly V. Chaban

USAGE TIPS:
1. Start new entries with Enter on empty line for timestamps
2. Use formatting to highlight important text
3. Save regularly to preserve work
4. Formatting is maintained between sessions
5. Can mix different colors and sizes in same document

For more help, contact the author."""
        messagebox.showinfo("Usage Guide", usage_text)
    def show_about(self):
        """
        Shows information about the author and how to use the editor.
        """
        about_text = (
            "Brought to you by Prof. Vitaly V. Chaban, vvchaban@gmail.com\n\n"
            "Key points on how to use the editor:\n"
            "- File operations: Use the File menu or keyboard shortcuts\n"
            "  * Ctrl+O: Open a file\n"
            "  * Ctrl+S: Save the current file\n"
            "  * F12: Save As (choose a new location)\n"
            "- Timestamps: Press Enter on an empty line to insert a timestamp\n"
            "- New file: Clears the editor and prompts to save if modified\n"
            "- Undo/Redo: Supported for text editing\n"
            "- Status bar: Shows current operation status"
        )
        messagebox.showinfo("About Diary", about_text)
    def change_text_color(self):
        """
        Changes the color of the selected text.
        """
        color = colorchooser.askcolor()[1]
        if color:
            try:
                start = self.text_area.index(tk.SEL_FIRST)
                end = self.text_area.index(tk.SEL_LAST)
                tag_name = f"color_{color.replace('#', '')}"
                self.text_area.tag_add(tag_name, start, end)
                self.text_area.tag_configure(tag_name, foreground=color)
            except tk.TclError:
                # No selection
                pass

    def change_background_color(self):
        """
        Highlights the selected text with background color.
        """
        color = colorchooser.askcolor()[1]
        if color:
            try:
                start = self.text_area.index(tk.SEL_FIRST)
                end = self.text_area.index(tk.SEL_LAST)
                tag_name = f"highlight_{color.replace('#', '')}"
                self.text_area.tag_add(tag_name, start, end)
                self.text_area.tag_configure(tag_name, background=color)
            except tk.TclError:
                # No selection
                pass
    def change_font_size(self):
        """
        Changes the font size of the selected text.
        """
        size = simpledialog.askinteger("Font Size", "Enter font size:", initialvalue=16)
        if size:
            try:
                start = self.text_area.index(tk.SEL_FIRST)
                end = self.text_area.index(tk.SEL_LAST)
                tag_name = f"size_{size}"
                self.text_area.tag_add(tag_name, start, end)
                self.text_area.tag_configure(tag_name, font=("Inter", size))
            except tk.TclError:
                # No selection
                pass
                

    def on_return(self, event):
        """
        Handles the Return key press to insert timestamp for new paragraphs.
        """
        # Get current cursor position
        cursor_pos = self.text_area.index(tk.INSERT)

        # Check if we're at the beginning of a line (new paragraph)
        line_start = cursor_pos.split('.')[0] + '.0'
        line_content = self.text_area.get(line_start, cursor_pos)

        # If the line is empty or only whitespace, insert timestamp
        if not line_content.strip():
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            start = self.text_area.index(tk.INSERT)
            self.text_area.insert(tk.INSERT, f"{timestamp}: ")
            end = self.text_area.index(tk.INSERT)
            self.text_area.tag_add("timestamp", start, end)
            return 'break'  # Prevent default newline insertion

        # Otherwise, allow normal newline
        return None

# --- Main execution block ---
if __name__ == "__main__":
    root = tk.Tk() # Create the main Tkinter window
    editor = TextEditor(root) # Instantiate our TextEditor class
    root.mainloop() # Start the Tkinter event loop (keeps the window open)

