import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

class VirtualizedTextEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Text Editor")
        self.current_file = None
        self.encrypted = False
        self.password = None
        self.page_count = 1
        self.current_page = 1
        self.line_height = 20  # px
        self.lines_per_page = 45  # Approx for A4
        
        # Configure A4 dimensions (approx 800x1120 pixels)
        self.root.geometry("850x1150")
        
        self.create_widgets()
        self.create_menu()
        self.setup_encryption()
        
        self.text.bind("<KeyRelease>", self.update_pagination)
        self.text.bind("<MouseWheel>", self.update_pagination)
        self.text.bind("<Configure>", self.update_pagination)

    def create_widgets(self):
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Text widget with virtualization
        self.text = tk.Text(main_frame, wrap=tk.WORD, font=('Arial', 12),
                           undo=True, maxundo=100)
        self.scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL,
                                      command=self.text.yview)
        self.text.configure(yscrollcommand=self.scrollbar.set)
        
        # Grid layout
        self.text.grid(row=0, column=0, sticky='nsew')
        self.scrollbar.grid(row=0, column=1, sticky='ns')
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)

        # Status bar
        self.status_bar = ttk.Label(self.root, text="Page 1/1 | Line 1")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_command(label="Save As", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.text.edit_undo)
        edit_menu.add_command(label="Redo", command=self.text.edit_redo)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        
        self.root.config(menu=menubar)

    def setup_encryption(self):
        self.salt = os.urandom(16)
        self.kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000
        )

    def generate_key(self, password):
        return base64.urlsafe_b64encode(
            self.kdf.derive(password.encode()))
    
    def update_pagination(self, event=None):
        total_lines = int(self.text.index('end-1c').split('.')[0])
        self.page_count = max(1, (total_lines // self.lines_per_page) + 1)
        first_visible_line = int(self.text.index('@0,0').split('.')[0])
        self.current_page = max(1, first_visible_line // self.lines_per_page + 1)
        current_line = int(self.text.index(tk.INSERT).split('.')[0])
        self.status_bar.config(
            text=f"Page {self.current_page}/{self.page_count} | Line {current_line}"
        )

    def new_file(self):
        self.text.delete('1.0', tk.END)
        self.current_file = None
        self.encrypted = False
        self.update_pagination()

    def open_file(self):
        filetypes = [
            ('Text Files', '*.txt'),
            ('Word Documents', '*.docx'),
            ('Encrypted Files', '*.enc')
        ]
        path = filedialog.askopenfilename(filetypes=filetypes)
        if not path:
            return
        
        try:
            if path.endswith('.docx'):
                doc = docx.Document(path)
                content = '\n'.join([p.text for p in doc.paragraphs])
                self.text.delete('1.0', tk.END)
                self.text.insert(tk.END, content)
            elif path.endswith('.enc'):
                password = self.get_password()
                if not password:
                    return
                with open(path, 'rb') as f:
                    encrypted = f.read()
                content = self.decrypt(encrypted, password)
                self.text.delete('1.0', tk.END)
                self.text.insert(tk.END, content)
                self.encrypted = True
            else:
                with open(path, 'r') as f:
                    content = f.read()
                self.text.delete('1.0', tk.END)
                self.text.insert(tk.END, content)
            
            self.current_file = path
            self.update_pagination()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open file: {str(e)}")

    def save_file(self):
        if self.current_file:
            self.save_content(self.current_file)
        else:
            self.save_as()

    def save_as(self):
        filetypes = [
            ('Text Files', '*.txt'),
            ('Word Documents', '*.docx'),
            ('Encrypted Files', '*.enc')
        ]
        path = filedialog.asksaveasfilename(filetypes=filetypes,
                                          defaultextension='.txt')
        if not path:
            return
        self.save_content(path)
        self.current_file = path

    def save_content(self, path):
        content = self.text.get('1.0', tk.END)
        try:
            if path.endswith('.docx'):
                doc = docx.Document()
                for line in content.split('\n'):
                    p = doc.add_paragraph(line)
                    p.paragraph_format.line_spacing = 1.5
                section = doc.sections[0]
                section.page_height = 1123  # A4 dimensions in points
                section.page_width = 793
                section.left_margin = Inches(1)
                section.right_margin = Inches(1)
                doc.save(path)
            elif path.endswith('.enc'):
                password = self.get_password(confirm=True)
                if not password:
                    return
                encrypted = self.encrypt(content, password)
                with open(path, 'wb') as f:
                    f.write(encrypted)
                self.encrypted = True
            else:
                with open(path, 'w') as f:
                    f.write(content)
            messagebox.showinfo("Success", "File saved successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {str(e)}")

    def get_password(self, confirm=False):
        password = simpledialog.askstring("Password", "Enter password:",
                                         show='*')
        if confirm:
            confirm_pw = simpledialog.askstring("Confirm Password",
                                               "Confirm password:",
                                               show='*')
            if password != confirm_pw:
                messagebox.showerror("Error", "Passwords do not match")
                return None
        return password

    def encrypt(self, data, password):
        key = self.generate_key(password)
        cipher = Fernet(key)
        return cipher.encrypt(data.encode())

    def decrypt(self, data, password):
        try:
            key = self.generate_key(password)
            cipher = Fernet(key)
            return cipher.decrypt(data).decode()
        except:
            messagebox.showerror("Error", "Incorrect password or corrupt data")
            return ''

if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualizedTextEditor(root)
    root.mainloop()