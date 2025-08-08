from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QFrame

from ui.button import Button
from ui.line_edit import LineEdit
from ui.theme import Theme

class CreationDialog(QDialog):
  def __init__(
    self, 
    parent=None, 
    warning=None,
    name=None,
    ip=None,
    username=None,
    password=None
  ):
    super().__init__(parent)

    self.setWindowTitle("Adicionando Câmera")
    self.setContentsMargins(5, 5, 5, 5)
    self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
    self.setStyleSheet("QDialog { background: %s } QLabel { color: %s }" % (Theme.background, Theme.hover))

    layout = QVBoxLayout()
  
    if warning:
      layout.addWidget(self.createWarning(warning))
      layout.addSpacing(5)
  
    infoLabel = QLabel("Informações")
    layout.addWidget(infoLabel)
  
    self.name = LineEdit()
    self.name.setPlaceholderText("Nome")
    self.name.setText(name)
    layout.addWidget(self.name)
    layout.addSpacing(5)
  
    infoLabel = QLabel("Conexão")
    layout.addWidget(infoLabel)
  
    self.ip = LineEdit()
    self.ip.setPlaceholderText("IP")
    self.ip.setText(ip)
    layout.addWidget(self.ip)
  
    self.username = LineEdit()
    self.username.setPlaceholderText("Usuário")
    self.username.setText(username)
    layout.addWidget(self.username)
    
    self.password = LineEdit()
    self.password.setEchoMode(QLineEdit.Password)
    self.password.setPlaceholderText("Senha")
    self.password.setText(password)
    layout.addWidget(self.password)
    
    # Actions
    actionsLayout = QHBoxLayout()
    
    createBtn = Button("Criar")
    createBtn.clicked.connect(self.accept)
    actionsLayout.addWidget(createBtn)
    
    cancelBtn = Button("Cancelar")
    cancelBtn.clicked.connect(self.reject)
    actionsLayout.addWidget(cancelBtn)
    
    layout.addSpacing(5)
    layout.addLayout(actionsLayout)
    layout.setAlignment(Qt.AlignmentFlag.AlignTop)
    
    self.setLayout(layout)
    
  def createWarning(self, message: str):
    label = QLabel(message)
    label.setContentsMargins(8, 8, 8, 8)
    label.setStyleSheet("background: rgba(255, 0, 0, 0.2); border-radius: %i; color: rgba(255, 0, 0, 0.8)" % (Theme.borderRadius))
    return label