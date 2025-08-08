from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QLineEdit
from ui.theme import Theme

class LineEdit(QLineEdit):
  def __init__(self):
    super().__init__()

    self.setStyleSheet("""
      QLineEdit {
        background: %s;
        border: 1px solid %s; 
        border-radius: %i; 
        padding: 5px 10px 5px 10px; 
        font-size: 12px; 
        color: %s
      }
      
      QLineEdit:hover {
        border: 1px solid %s;
      }

      QLineEdit:focus {
        border: 1px solid %s;
        background: %s;
      }
    """ % (Theme.foreground, Theme.foreground, Theme.borderRadius, Theme.text, Theme.border, Theme.hover, Theme.hover))
    
  def enterEvent(self, a0):
    self.setCursor(Qt.CursorShape.IBeamCursor)
    return super().enterEvent(a0)
  
  def leaveEvent(self, a0):
    self.unsetCursor()
    return super().leaveEvent(a0)