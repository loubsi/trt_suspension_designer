from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QLabel, QPushButton, QHBoxLayout, QFileDialog
import sys
import io
import pkgutil
import importlib
import inspect
import os

class ScriptUI(QWidget):
    def __init__(self):
        """Constructor
        """
        super().__init__()
        self.init_ui()

    def init_ui(self):
        """Initializes the UI
        """
        main_layout = QVBoxLayout()
        self.open_script_btn = QPushButton("Open script")
        self.open_script_btn.clicked.connect(self.load_script)
        main_layout.addWidget(self.open_script_btn)
        self.text_box = QTextEdit()
        main_layout.addWidget(self.text_box)
        self.error_text = QTextEdit()
        main_layout.addWidget(self.error_text)
        run_save_widget = QWidget()
        run_save_layout = QHBoxLayout()
        run_save_widget.setLayout(run_save_layout)
        self.save_script_btn = QPushButton("Save script")
        self.save_script_btn.clicked.connect(self.save_script)
        run_save_layout.addWidget(self.save_script_btn)
        self.run_btn = QPushButton("Run")
        self.run_btn.clicked.connect(self.run_script)
        run_save_layout.addWidget(self.run_btn)
        main_layout.addWidget(run_save_widget)
        self.setLayout(main_layout)

    def run_code_string(self, code, locals_scope):
        """Runs a code string with the local functions

        Args:
            code (str): code
            locals_scope (dict): Scope

        Returns:
            _type_: Output, Error, Namespace
        """
        # Capture stdout / stderr
        stdout_bak, stderr_bak = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = io.StringIO(), io.StringIO()

        # Namespace isolé (comme runpy)
        globalns = {}
        globalns.update(locals_scope)  # ← injecte toutes tes fonctions locales

        error = None
        try:
            exec(code, globalns)
        except Exception as e:
            error = str(e)

        output = sys.stdout.getvalue()
        errout = sys.stderr.getvalue()

        # Restauration
        sys.stdout, sys.stderr = stdout_bak, stderr_bak

        return output, errout + (error or ""), globalns
    
    def load_all_modules_and_functions(self):
        """Takes all the modules and functions from a path

        Args:
            package_path (str, optional): Path of the folder to explore. Defaults to ".".

        Returns:
            _type_: dict of the context
        """
        ctx = {}
        package_path = os.path.dirname(os.path.abspath(__file__))
        for fname in os.listdir(package_path):
            if fname.endswith(".py") and not fname.startswith("__"):
                filepath = os.path.join(package_path, fname)
                module_name = os.path.splitext(fname)[0]
                spec = importlib.util.spec_from_file_location(module_name, filepath)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                for name, obj in inspect.getmembers(module):
                    ctx[name] = obj
        return ctx
    
    def run_script(self):
        """Runs the script in the text box
        """
        code = self.text_box.toPlainText()
        locals_scope = self.load_all_modules_and_functions()
        output, error, globalns = self.run_code_string(code, locals_scope)
        self.error_text.setText(output + "\n" + error)

    def save_script(self):
        """Saves the script to a file
        """
        filename, _ = QFileDialog.getSaveFileName(self, "Save Script", "", "Python Files (*.py)")

        if filename:
            with open(filename, "w") as f:
                f.write(self.text_box.toPlainText())

    def load_script(self):
        """Loads a script in the textbox
        """
        filename, _ = QFileDialog.getOpenFileName(self, "Open Script", "", "Python Files (*.py)")

        if filename:
            with open(filename, "r") as f:
                self.text_box.setText(f.read())
    


    