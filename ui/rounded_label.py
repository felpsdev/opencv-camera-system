import math
from PyQt5.QtGui import QPainter, QBrush
from PyQt5.QtCore import QThread, Qt, QRectF
from PyQt5.QtWidgets import QLabel, QStyle

class RoundedLabel(QLabel):
  def __init__(self, radius: int = 0, padding: int = 0):
    super().__init__()
    self.radius = radius
    self.padding = padding
    
  def boundingRect(self):
    if self.pixmap():
      reduction = math.ceil(self.padding * 2 + self.padding / 2)
      return QRectF(self.padding, self.padding, self.pixmap().width() - reduction, self.pixmap().height() - reduction)
    
  def paintEvent(self, a0):
    pixmap = self.pixmap()
    painter = QPainter(self)
    
    if pixmap:
      brush = QBrush(pixmap)
      painter.setBrush(brush)
      painter.setPen(Qt.PenStyle.NoPen)
      painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
      painter.drawRoundedRect(self.boundingRect(), self.radius, self.radius)