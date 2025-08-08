from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication, QSizePolicy, QPushButton, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout

from ui import Button

# Props
class HeaderProps():
  BASE_HEIGHT = 25
  PADDING = 10
  
  def fixedHeight():
    return HeaderProps.BASE_HEIGHT + HeaderProps.PADDING * 2

# Component
class Header(QWidget):
  _layout = QHBoxLayout()
  
  onAddedRequest = pyqtSignal()
  onGridSizeChange = pyqtSignal(QSize)
  
  def __init__(self):
    super().__init__()

    self.setFixedHeight(HeaderProps.fixedHeight())
    self.setLayout(self._layout)

    self._layout.setContentsMargins(
      HeaderProps.PADDING, 
      HeaderProps.PADDING, 
      HeaderProps.PADDING, 
      HeaderProps.PADDING
    )

    self._layout.addLayout(self.mountCameraLayout())
    self._layout.addLayout(self.mountGridLayout())

  def mountGridLayout(self):
    layout = QHBoxLayout()

    twoSizeBtn = Button(text="2x2")
    twoSizeBtn.clicked.connect(lambda: self.onGridSizeChange.emit(QSize(2, 2)))
    
    threeSizeBtn = Button(text="3x3")
    threeSizeBtn.clicked.connect(lambda: self.onGridSizeChange.emit(QSize(3, 3)))

    fullscreenBtn = Button()
    fullscreenBtn.setObjectName("fullScreenButton")
    fullscreenBtn.setIconSize(QSize(16, 16))
    fullscreenBtn.clicked.connect(lambda: self.onFullscreenClick(fullscreenBtn))
    self.updateFullscreenBtn(fullscreenBtn)

    layout.addWidget(twoSizeBtn)
    layout.addWidget(threeSizeBtn)
    layout.addWidget(fullscreenBtn)
    layout.setAlignment(Qt.AlignmentFlag.AlignRight)
    
    return layout
  
  def onFullscreenClick(self, widget: Button):
    if self.window().isFullScreen():
      self.window().showNormal()
    else:
      self.window().showFullScreen()
    self.updateFullscreenBtn(widget)
  
  def updateFullscreenBtn(self, widget: Button):
    fullscreen = self.window().isFullScreen()
    
    minimizeIcon = QIcon("assets/minimize.svg")
    maximizeIcon = QIcon("assets/maximize.svg")
    
    if fullscreen:
      widget.setIcon(minimizeIcon)
    else:
      widget.setIcon(maximizeIcon)      
  
  def mountCameraLayout(self):
    layout = QHBoxLayout()

    addCameraBtn = Button(text=" Nova Câmera")
    addCameraBtn.clicked.connect(self.onAddedRequest.emit)
    
    addCameraBtn.setIcon(QIcon("assets/camera_add.svg"))
    addCameraBtn.setIconSize(QSize(16, 16))
    
    layout.addWidget(addCameraBtn)
    layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
    
    return layout