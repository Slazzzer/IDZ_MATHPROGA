# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'info_dialog.ui'
##
## Created by: Qt User Interface Compiler version 6.5.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QDialog, QPushButton,
    QSizePolicy, QTextEdit, QVBoxLayout, QWidget)


class Ui_Dialog(object):
    def setupUi(self, Dialog):
        if not Dialog.objectName():
            Dialog.setObjectName(u"Dialog")
        Dialog.resize(700, 500)
        
        self.verticalLayout = QVBoxLayout(Dialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        
        # textEdit
        self.textEdit = QTextEdit(Dialog)
        self.textEdit.setObjectName(u"textEdit")
        self.textEdit.setReadOnly(True)
        
        self.verticalLayout.addWidget(self.textEdit)
        
        # okButton
        self.okButton = QPushButton(Dialog)
        self.okButton.setObjectName(u"okButton")
        
        self.verticalLayout.addWidget(self.okButton)
        
        # saveReportButton
        self.saveReportButton = QPushButton(Dialog)
        self.saveReportButton.setObjectName(u"saveReportButton")
        
        self.verticalLayout.addWidget(self.saveReportButton)
        
        self.retranslateUi(Dialog)
        QMetaObject.connectSlotsByName(Dialog)
    
    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"Диалог", None))
        self.okButton.setText(QCoreApplication.translate("Dialog", u"ОК", None))
        self.saveReportButton.setText(QCoreApplication.translate("Dialog", u"Сохранить отчёт", None))

