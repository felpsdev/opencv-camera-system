from typing import List

from PyQt5.QtWidgets import QWidget, QFrame, QGridLayout, QStackedLayout, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt, QSize, pyqtSignal

from ui.clickable_frame import ClickableFrame
from ui.rounded_label import RoundedLabel
from ui.theme import Theme
from .header import HeaderProps

# Props
class GridProps():
  SPACING = 10
  PADDING = [10, 0, 10, 10]
  
# Component
class Grid(QWidget):
  _layout = QGridLayout()
  
  layoutMounted = False
  layoutSize: QSize = QSize(2, 2)
  
  frames: List[QFrame] = []
  focused: ClickableFrame = None
  
  onLayoutUnmounted = pyqtSignal()
  onLayoutMounted = pyqtSignal()
  onFrameClicked = pyqtSignal(int)
  onFrameFocused = pyqtSignal(int)
  onFrameUnfocused = pyqtSignal()
  
  def __init__(self):
    super().__init__()
    
    self._layout.setSpacing(GridProps.SPACING)
    self._layout.setContentsMargins(
      GridProps.PADDING[0],
      GridProps.PADDING[1],
      GridProps.PADDING[2],
      GridProps.PADDING[3]
    )
    
    self.setLayout(self._layout)
    self.setObjectName("grid")
  
  def setLayoutSize(self, size: QSize):
    if not self.focused:
      self.layoutSize = size
      self.updateGrid()
  
  def updateGrid(self):
    self.layoutMounted = False
    self.onLayoutUnmounted.emit()
    
    for i in reversed(range(self._layout.count())): 
      self._layout.itemAt(i).widget().setParent(None)
    self.frames.clear()
    
    self.mountGrid()
  
  def mountGrid(self):
    if not self.layoutMounted:
      for x in range(self.layoutSize.width()):
        for y in range(self.layoutSize.height()):
          frame = self.createFrame()
          self._layout.addWidget(frame, x, y)
          self.frames.append(frame)
      
      self.layoutMounted = True
      self.onLayoutMounted.emit() 
      
  def resizeGrid(self):
    windowRect = self.window().rect()
    self.mountGrid()
    
    if self.focused:
      self.focused.setFixedSize(self.getFocusedFrameSize())

      self._layout.setSpacing(0)      
      self.setContentsMargins(0, GridProps.PADDING[0], 0, 0)
      self.setFixedSize(
        QSize(
          windowRect.width(), 
          windowRect.height()
        )
      )
      
      for frame in self.frames:
        if frame != self.focused:
          frame.setFixedSize(QSize(0,0))
      return
    
    self._layout.setSpacing(GridProps.SPACING)
    self.setContentsMargins(0, 0, 0, 0)
    self.setFixedSize(
      QSize(
        windowRect.width(), 
        windowRect.height() - HeaderProps.fixedHeight()
      )
    )
    
    for frame in self.frames:
      frame.setFixedSize(self.getFrameSize())
    
  # Frame
  def getFocusedFrameSize(self):
    windowRect = self.window().rect()
    padding = GridProps.PADDING[0]
    
    width = round(windowRect.width() - padding * 2)
    height = round(windowRect.height() - padding * 2)
    
    return QSize(width, height)
  
  def getFrameSize(self):
    gridX = self.layoutSize.width()
    gridY = self.layoutSize.height()

    windowRect = self.window().rect()
    width = round((windowRect.width() - (GridProps.PADDING[0] + GridProps.PADDING[2]) - GridProps.SPACING * (gridX - 1)) / gridX)
    height = round(((windowRect.height() - (GridProps.PADDING[1] + GridProps.PADDING[3]) - HeaderProps.fixedHeight()) - GridProps.SPACING * (gridY - 1)) / gridY)
    
    return QSize(width, height)
  
  def createFrame(self):
    widget = ClickableFrame()
    widget.setObjectName("grid_frame")
    widget.setFixedSize(self.getFrameSize())
    widget.setStyleSheet("#grid_frame { background: %s; border: 1px solid %s }" % (Theme.foreground, Theme.border))
    widget.doubleClicked.connect(lambda: self.onFrameClicked.emit(self.frames.index(widget)))
    
    return widget
  
  # Focus
  def handleFocus(self, frameId: int):
    frame = self.frames[frameId]
    
    if self.focused:
      self.focused = None
      self.resizeGrid()
      self.onFrameUnfocused.emit()
      return
    
    if frame and frame != self.focused:
      self.focused = frame
      self.onFrameFocused.emit(frameId)
      self.resizeGrid()
  
  # Events
  def resizeEvent(self, a0):
    self.resizeGrid()
    return super().resizeEvent(a0)