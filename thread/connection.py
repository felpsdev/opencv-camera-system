import time

from typing import List
from uuid import UUID
from cv2 import VideoCapture

from PyQt5.QtCore import QThread, pyqtSignal

class WaitRow():
  def __init__(self, id: UUID, rtsp: str):
    self.id = id
    self.rtsp = rtsp

class ConnectionThread(QThread):
  queue: List[WaitRow] = []
  
  onConnection = pyqtSignal(UUID, VideoCapture)
  onConnectionFailed = pyqtSignal(UUID)
  
  def addToQueue(self, id: UUID, rtsp: str):
    self.queue.append(WaitRow(id, rtsp))
  
  def run(self):
    while True:
      time.sleep(0.5)
      if len(self.queue) > 0:
        for row in self.queue:
          capture = VideoCapture(row.rtsp)
          if capture.isOpened():
            self.onConnection.emit(row.id, capture)
          else:
            self.onConnectionFailed.emit(row.id)
          self.queue.remove(row)