import sqlite3
import time
from typing import List
from uuid import uuid4, UUID
from urllib.parse import quote
from cv2 import VideoCapture

from layout import AppLayout
from layout.dialogs.creation import CreationDialog
from thread import ConnectionThread, RenderThread

from .camera import Camera

class CameraManager():
  appLayout: AppLayout
  cameraList: List[Camera] = []
  
  database: sqlite3.Connection
  databaseCursor: sqlite3.Cursor
  
  connectionThread: ConnectionThread
  renderThread: RenderThread
  
  def __init__(self, appLayout: AppLayout):
    self.appLayout = appLayout
    
    self.startupThreads()
    self.startupDatabase()
   
  # Threads
  def startupThreads(self):
    # Connection
    self.connectionThread = ConnectionThread()
    self.connectionThread.onConnection.connect(self.cameraConnection)
    self.connectionThread.onConnectionFailed.connect(self.cameraConnectionFailed)
    self.connectionThread.start()
    
    # Render
    self.renderThread = RenderThread(self.appLayout.grid)
    self.renderThread.cameraRemoved.connect(self.cameraRemoved)
    self.renderThread.cameraRestarted.connect(self.cameraRestarted)
    self.renderThread.cameraClosed.connect(self.cameraClosed)
    self.renderThread.captureThreadStarted.connect(self.cameraCaptureStarted)
    self.renderThread.start()
    
    # Header
    self.appLayout.header.onAddedRequest.connect(lambda: self.processDialog(CreationDialog(self.appLayout)))
  
  # Database
  def startupDatabase(self):
    self.database = sqlite3.connect("storage.db")
    self.databaseCursor = self.database.cursor()
    self.databaseCursor.execute("CREATE TABLE IF NOT EXISTS cameras (id TEXT, ip TEXT, username TEXT, password TEXT, name TEXT)")
    self.loadupDatabase()
    # self.databaseCursor.execute("INSERT INTO cameras VALUES(?, ?, ?, ?, ?)", (str(uuid4()), "192.168.0.4", "admin", "#13@12$1604willys", "camera teste"))
  
  def loadupDatabase(self):
    if self.databaseCursor:
      response = self.databaseCursor.execute("SELECT * FROM cameras")
      for row in response.fetchall():
        self.registerCamera(Camera(UUID(row[0]), row[1], row[2], row[3], row[4]))
 
  def insertOnDatabase(self, camera: Camera):
    if self.databaseCursor and self.database:
      self.databaseCursor.execute("INSERT INTO cameras VALUES(?, ?, ?, ?, ?)", (str(camera.id), camera.ip, camera.username, camera.password, camera.name))
      self.database.commit()
  
  def existsOnDatabase(self, camera: Camera):
    if self.databaseCursor:
      response = self.databaseCursor.execute("SELECT id FROM cameras WHERE ip='%s'" % (camera.ip))
      if response.fetchone() is not None:
        return True
    return False
  
  def removeFromDatabase(self, camera: Camera):
    if self.databaseCursor:
      self.databaseCursor.execute("DELETE FROM cameras WHERE id='%s'" % (str(camera.id)))
      self.database.commit()
  
  # Camera
  def processDialog(self, dialog: CreationDialog):
    if not dialog.exec():
      return
    
    name = dialog.name.text()
    username = dialog.username.text()
    password = dialog.password.text()
    ip = dialog.ip.text()
    
    if username == "" or ip == "" or name == "":
      self.processDialog(
        CreationDialog(
          self.appLayout, 
          warning="Preencha todos os campos",
          name=name,
          username=username,
          password=password,
          ip=ip
        )
      )
      return
    
    camera = Camera(uuid4(), ip, username, password, name)
    if self.existsOnDatabase(camera):
      self.processDialog(
        CreationDialog(
          self.appLayout, 
          warning="Uma câmera com o ip mencionado já existe",
          name=name,
          username=username,
          password=password,
          ip=ip
        )
      )
      return
      
    self.insertOnDatabase(camera)
    self.registerCamera(camera)
  
  def registerCamera(self, camera: Camera):
    if self.getCamera(camera.id):
      return False
    
    self.cameraList.append(camera)
    self.loadCamera(camera)
    
    return True
    
  def loadCamera(self, camera: Camera):
    if camera.status != "DISCONNECTED" and camera.status != "RECONNECTION_THREAD_STOPPED":
      return False
    
    self.renderThread.append(camera)
    self.connectionThread.addToQueue(
      camera.id,
      f"rtsp://{camera.username}:{quote(camera.password, safe='')}@{camera.ip}:554"
    )
    
    camera.status = "CONNECTING"
    self.syncCameraRender(camera)
    
    return True
  
  def removeCamera(self, camera: Camera):
    if not self.existsOnDatabase(camera):
      return
    
    self.removeFromDatabase(camera)
    self.renderThread.remove(camera)
  
    if camera.capture and camera.capture.isOpened():
      camera.capture.release()
      
    self.cameraList.remove(camera)
  
  def cameraConnection(self, cameraId: UUID, capture: VideoCapture):
    camera = self.getCamera(cameraId)
    if camera:
      camera.status = "WAITING_CAPTURE_THREAD"
      camera.capture = capture
      self.syncCameraRender(camera)
      
  def cameraConnectionFailed(self, cameraId: UUID):
    camera = self.getCamera(cameraId)
    if camera:
      camera.status = "CONNECTION_FAILED"
      self.syncCameraRender(camera)
   
  def cameraCaptureStarted(self, cameraId: UUID):
    camera = self.getCamera(cameraId)
    if camera and camera.status == "WAITING_CAPTURE_THREAD":
      camera.status = "CONNECTED"
      self.syncCameraRender(camera)
   
  def cameraRestarted(self, cameraId: UUID):
    camera = self.getCamera(cameraId)
    if camera and camera.status != "CONNECTING":
      camera.status = "RECONNECTION_REQUEST"
      self.syncCameraRender(camera)
    
  def cameraRemoved(self, cameraId: UUID):
    camera = self.getCamera(cameraId)
    if camera:
      self.removeCamera(camera)
    
  def cameraClosed(self, cameraId: UUID):
    camera = self.getCamera(cameraId)
    if camera and camera.status == "RECONNECTION_THREAD_STOPPED":
      self.loadCamera(camera)
  
  # Accessors
  def syncCameraRender(self, camera: Camera):
    self.renderThread.syncWidgetByCamera(camera)
  
  def getCamera(self, cameraId: UUID):
    for camera in self.cameraList:
      if str(camera.id) == str(cameraId):
        return camera
    return None