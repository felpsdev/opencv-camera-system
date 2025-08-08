import sys
from PyQt5.QtWidgets import QApplication, QWidget, QMainWindow, QVBoxLayout

from camera import CameraManager
from layout import AppLayout
from ui import Theme

class AppWindow(QMainWindow):
  app: QApplication = None
  appLayout: AppLayout = None
  
  cameraManager: CameraManager
  
  def __init__(self, app: QApplication):
    super().__init__()
    self.app = app
    
    self.setWindowTitle("Controle de Câmeras")
    self.setMinimumSize(1080, 720)
    self.setStyleSheet("background: %s" % (Theme.background))
    
    self.createLayout()
    self.cameraManager = CameraManager(self.appLayout)
    self.show()
    
  # Layout
  def createLayout(self):
    self.appLayout = AppLayout(self.app)
    self.setCentralWidget(self.appLayout)
    
  # Events
  def resizeEvent(self, a0):
    self.appLayout.grid.resizeGrid()
    return super().resizeEvent(a0)
   
if __name__ == '__main__':
  app = QApplication(sys.argv)
  window = AppWindow(app)
  app.exec()