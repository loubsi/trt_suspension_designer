import sys
from PyQt5.QtWidgets import QApplication, QWidget, QTabWidget, QVBoxLayout
from PyQt5.QtCore import QEvent
from points_ui import PointsUI
from static_ui import StaticUI
from dynamic_ui import DynamicUI
from script_ui import ScriptUI
import pyvista as pv


class MainWindow(QWidget):
    def __init__(self):
        """Constructor of the main UI class
        """
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """Places the different graphic elements in the window
        """
        self.setWindowTitle("TRT Suspension Designer")
        self.setGeometry(100, 100, 800, 500)
        self.tabs = QTabWidget() # Widget principal pour choisir entre les 3 modes
        self.tab_1 = PointsUI()
        self.tab_2 = StaticUI()
        self.tab_3 = DynamicUI()
        self.tab_4 = ScriptUI()
        self.tabs.addTab(self.tab_1, "Points")
        self.tabs.addTab(self.tab_2, "Static analysis")
        self.tabs.addTab(self.tab_3, "Dynamic analysis")
        self.tabs.addTab(self.tab_4, "Scripting")
        self.layout = QVBoxLayout()
        self.layout.addWidget(self.tabs)
        self.setLayout(self.layout)

    def closeEvent(self, event: QEvent):
        """Handles the closing of the app and closes the pyvista instances.

        Args:
            event (QEvent): Event
        """
        self.tab_1.middle_widget.widget.plotter.close()
        self.tab_2.middle_widget.widget.plotter.close()

        pv.close_all()
        
        event.accept()
        

def main():
    """Main loop
    """
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()