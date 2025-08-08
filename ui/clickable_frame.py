from PyQt5.QtWidgets import QFrame
from PyQt5.QtCore import pyqtSignal

class ClickableFrame(QFrame):
  clicked = pyqtSignal()
  doubleClicked = pyqtSignal()
  
  def __init__(self):
    super().__init__()
    
  def mouseDoubleClickEvent(self, a0):
    self.doubleClicked.emit()
    return super().mouseDoubleClickEvent(a0)
    
  def mousePressEvent(self, a0):
    self.clicked.emit()
    return super().mousePressEvent(a0)