import copy
import math
import random
import time
from typing import List
from uuid import UUID
from PyQt5.QtGui import QImage, QPixmap, QIcon
from PyQt5.QtCore import QThread, Qt, QSize, pyqtSignal
from PyQt5.QtSvg import QSvgWidget
from PyQt5.QtWidgets import QLabel, QStackedLayout, QHBoxLayout, QLabel, QFrame, QVBoxLayout, QSizePolicy
from cv2 import VideoCapture

from camera.camera import Camera
from layout import Grid
from thread.capture import CaptureThread
from ui import Theme
from ui.button import Button

class RenderView():
  camera: Camera
  captureThread: CaptureThread = None
  
  mounted = False
  
  def __init__(self, camera: Camera):
    self.camera = camera

class RenderThread(QThread):
  views: List[RenderView] = []
  grid: Grid

  cameraRemoved = pyqtSignal(UUID)
  cameraRestarted = pyqtSignal(UUID)
  cameraClosed = pyqtSignal(UUID)
  captureThreadStarted = pyqtSignal(UUID)

  def __init__(self, grid: Grid):
    super().__init__()
    self.grid = grid
    self.connectToGrid()

  def append(self, camera: Camera):
    if self.getByCamera(camera):
      return
    
    view = RenderView(camera)
    self.views.append(view)
    self.mount(view)

  def appendCaptureThread(self, view: RenderView):
    view.captureThread = CaptureThread(view.camera, lambda: self.cameraClosed.emit(view.camera.id))
    view.captureThread.start()
    self.captureThreadStarted.emit(view.camera.id)

  def remove(self, camera: Camera):
    view = self.getByCamera(camera)
    if view:
      widget = self.getFrameWidget(view)
      view.captureThread.stop()
      
      if widget:
        widgetLayout = widget.layout()
        for child in widget.children():
          if widgetLayout != child:
            widgetLayout.removeWidget(child)
            
      self.views.remove(view)
      self.grid.updateGrid()

  def getByCamera(self, camera: Camera):
    for view in self.views:
      if str(view.camera.id) == str(camera.id):
        return view

  # Widget
  def getFrameWidget(self, view: RenderView):
    index = self.views.index(view)
    if index != None and len(self.grid.frames) > index:
      return self.grid.frames[index]
    
  def syncWidgetByCamera(self, camera: Camera):
    self.syncWidget(self.getByCamera(camera))
    
  def syncWidget(self, view: RenderView):
    frameWidget = self.getFrameWidget(view)
    if frameWidget and view.mounted:
      camera = view.camera
      
      title = frameWidget.findChild(QLabel, "title")
      status = frameWidget.findChild(QLabel, "status")
      indicator = frameWidget.findChild(QFrame, "indicator")
      loader = frameWidget.findChild(QFrame, "loader")
      
      restartBtn = frameWidget.findChild(Button, "restartButton")
      
      if title and title.text() != camera.name:
        title.setText(camera.name)
      
      if status and status.text() != camera.status:
        status.setText(camera.status)

      if indicator:
        if camera.status == "CONNECTED":
          indicator.setStyleSheet("background: green")
        else:
          indicator.setStyleSheet("background: red")
      
      if loader:
        if camera.status == "CONNECTED" or camera.status == "CONNECTION_FAILED":
          loader.hide()
        else:
          loader.show()
  
      if restartBtn:
        if camera.status == "CONNECTING":
          restartBtn.setDisabled(True)
        else:
          restartBtn.setDisabled(False)
  
  def focusWidget(self, frameId: int):
    if len(self.views) > frameId:
      view = self.views[frameId]
      if view and view.mounted:
        self.grid.handleFocus(frameId)
        
        # Disabling others rendering
        for _view in self.views:
          if _view != view and _view.captureThread:
            _view.captureThread.setDisabled(self.grid.focused != None)
  
  # Mount
  def mountAll(self):
    for view in self.views:
      self.mount(view)
    
  def unmountAll(self):
    for view in self.views:
      view.mounted = False
      if view.captureThread:
        view.captureThread.setWidget(None)
    if self.grid.layoutMounted:
      self.mountAll()
    
  def mount(self, view: RenderView):
    if view.mounted:
      return
    
    widget = self.getFrameWidget(view)
    if widget:
      # Layout
      layout = QStackedLayout()
      layout.setContentsMargins(0,0,0,0)
      layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
      
      # Display
      displayLayout = QVBoxLayout()
      displayLayout.setAlignment(Qt.AlignmentFlag.AlignTop)
      displayLayout.setContentsMargins(0, 0, 0, 0)
      
      display = QLabel()
      display.setObjectName("display")
      display.setStyleSheet("#display { background: %s; }" % (Theme.foreground))
      display.setLayout(displayLayout)
      
      layout.addWidget(display)
      
      # Header
      headerLayout = QHBoxLayout()
      headerLayout.setContentsMargins(10, 5, 5, 5)
      headerLayout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
      
      header = QFrame()
      header.setObjectName("header")
      header.setStyleSheet("""
        #header { 
          background: %s; 
          border-bottom-left-radius: %i;
          border-bottom-right-radius: %i;
        }
        
        #title {
          color: %s;
          background: transparent;
          font-size: 12px
        }
        
        #indicator {
          border-radius: 4px;
        }
        
        #status {
          color: %s;
          background: transparent;
          font-size: 8px;
        }
      """ % (Theme.border, Theme.borderRadius, Theme.borderRadius, Theme.text, Theme.text)
      ) 
      header.setLayout(headerLayout)
      displayLayout.addWidget(header)
      
      # Content
      indicator = QFrame()
      indicator.setObjectName("indicator")
      indicator.setFixedSize(QSize(8, 8))
      
      status = QLabel()
      status.setObjectName("status")
      status.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
      
      title = QLabel()
      title.setObjectName("title")
      
      # Sizing
      headerLayout.addWidget(indicator)
      headerLayout.addWidget(title)
      headerLayout.addStretch()
      headerLayout.addWidget(status)
      
      # Actions
      removeBtn = Button()
      removeBtn.setObjectName("removeButton")
      removeBtn.setIcon(QIcon("assets/trash.svg"))
      removeBtn.setIconSize(QSize(16, 16))
      removeBtn.clicked.connect(lambda: self.cameraRemoved.emit(view.camera.id))
      
      restartBtn = Button()
      restartBtn.setObjectName("restartButton")
      restartBtn.setIcon(QIcon("assets/restart.svg"))
      restartBtn.setIconSize(QSize(16, 16))
      restartBtn.clicked.connect(lambda: self.cameraRestarted.emit(view.camera.id))
      
      headerLayout.addSpacing(5)
      headerLayout.addWidget(restartBtn)
      headerLayout.addWidget(removeBtn)
      
      header.setFixedHeight(headerLayout.sizeHint().height())
      
      # Loader
      loaderLayout = QVBoxLayout()
      loaderLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
      
      loaderFrame = QFrame()
      loaderFrame.setObjectName("loader")
      loaderFrame.setLayout(loaderLayout)
      loaderFrame.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding)
      loaderFrame.setStyleSheet("background: transparent")
      
      loader = QSvgWidget("assets/loader.svg")
      loader.setFixedSize(50, 50)
      
      loaderLayout.addWidget(loader)
      displayLayout.addWidget(loaderFrame)
      
      # Layout
      widget.setLayout(layout)
      view.mounted = True
      self.syncWidget(view)
    
  # Grid Events
  def connectToGrid(self):
    self.grid.onLayoutMounted.connect(self.mountAll)
    self.grid.onLayoutUnmounted.connect(self.unmountAll)
    self.grid.onFrameClicked.connect(self.focusWidget)
    
  # Rendering
  def run(self):
    while True:
      time.sleep(0.01)
      if self.grid:
        for view in self.views:
          # Handle reconnection
          if view.camera.status == "RECONNECTION_REQUEST":
            view.camera.status = "RECONNECTION_THREAD_STOPPING"
            view.captureThread.stop()
            continue
          
          # Handle connection
          if view.camera.status == "WAITING_CAPTURE_THREAD":
            self.appendCaptureThread(view)
            continue
          
          # Update widget
          if view.captureThread and view.captureThread.widget == None:
            widget = self.getFrameWidget(view)
            if widget:
              view.captureThread.setWidget(widget)
