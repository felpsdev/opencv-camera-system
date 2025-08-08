from uuid import UUID
from cv2 import VideoCapture
from PyQt5.QtCore import pyqtSignal

class Camera():
  onPropChange = pyqtSignal(str)
  
  def __init__(self, id: UUID, ip: str, username: str, password: str, name: str):
    self.id = id;
    self.ip = ip;

    self.username = username;
    self.password = password;
    
    self.capture: VideoCapture = None
    self.status = "DISCONNECTED"
    self.name = name;