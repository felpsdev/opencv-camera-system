from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QPushButton
from ui.theme import Theme

class Button(QPushButton):
  def __init__(self, text: str = None):
    super().__init__(text)

    self.setStyleSheet("""
      QPushButton {
        background: %s;
        border: 1px solid %s; 
        border-radius: %i; 
        padding: 5px 10px 5px 10px; 
        font-size: 12px; 
        color: %s
      }
      
      QPushButton:hover {
        background: %s;
        border: 1px solid %s;
      }
      
      QPushButton:pressed {
        background: %s;
        border: 1px solid %s;
      }
      
      QPushButton:disabled {
        background: %s;
        border: 1px solid %s;
      }
    """ % (Theme.foreground, Theme.foreground, Theme.borderRadius, Theme.text, Theme.hover, Theme.hover, Theme.active, Theme.active, Theme.hover, Theme.active))
    
  def enterEvent(self, a0):
    self.setCursor(Qt.CursorShape.PointingHandCursor)
    return super().enterEvent(a0)
  
  def leaveEvent(self, a0):
    self.unsetCursor()
    return super().leaveEvent(a0)