from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel
from ui import Theme

from .header import Header
from .grid import Grid

class AppLayout(QWidget):
  _layout = QVBoxLayout()
  
  header: Header
  grid: Grid

  def __init__(self, app: QApplication):
    super().__init__()
    self.setLayout(self._layout)
    
    # Layout
    self._layout.setSpacing(0)
    self._layout.setContentsMargins(0, 0, 0, 0)
    
    self.header = Header()
    self._layout.addWidget(self.header)

    self.grid = Grid()
    self._layout.addWidget(self.grid)
    
    self.connectHeader()
    self.connectGrid()
    
  def connectGrid(self):
    self.grid.onFrameFocused.connect(self.header.hide)
    self.grid.onFrameUnfocused.connect(self.header.show)
  
  def connectHeader(self):
    self.header.onGridSizeChange.connect(self.grid.setLayoutSize)
    