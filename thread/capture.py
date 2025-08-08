import time
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import QFrame, QLabel

from camera.camera import Camera

class CaptureThread(QThread):
  camera: Camera = None
  widget: QFrame = None
  
  isRunning = True
  isDisabled = False
  shouldStop = False
  
  def __init__(self, camera: Camera, stopped):
    super().__init__()
    self.camera = camera
    self.stopped = stopped
    self.isRunning = True

  def setWidget(self, widget: QFrame):
    self.widget = widget

  def setDisabled(self, state: bool):
    self.isDisabled = state

  def isCaptureValid(self):
    return self.camera and self.camera.capture and self.camera.capture.isOpened()
    
  def stop(self):
    self.shouldStop = True
  
  def run(self):
    while self.isRunning:
      time.sleep(0.05)
      
      if self.isDisabled:
        time.sleep(0.5)
        continue
      
      widget = self.widget
      if widget and self.isCaptureValid():
        label = widget.findChild(QLabel, "display")
        if label:
          # Stopping logic
          if self.shouldStop:
            label.clear()
            self.isRunning = False
            
            if self.isCaptureValid():
              self.camera.capture.release()
              
            self.camera.status = "RECONNECTION_THREAD_STOPPED"
            self.stopped()
            break;
          
          # Rendering
          available, capture = self.camera.capture.read()
          if available:
            image = QImage(capture.data, capture.shape[1], capture.shape[0], QImage.Format_RGB888).rgbSwapped()
            pixmap = QPixmap.fromImage(image)
            if label and pixmap:
              label.setPixmap(pixmap.scaled(widget.size()))