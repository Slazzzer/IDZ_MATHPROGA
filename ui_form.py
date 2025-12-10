# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form.ui'
##
## Created by: Qt User Interface Compiler version 6.5.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QDoubleSpinBox, QGroupBox,
    QLabel, QMainWindow, QMenu, QMenuBar, QPlainTextEdit,
    QPushButton, QSizePolicy, QSpinBox, QStatusBar,
    QVBoxLayout, QWidget)
from PySide6.QtWebEngineWidgets import QWebEngineView


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(900, 700)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        
        # funcGroupBox
        self.funcGroupBox = QGroupBox(self.centralwidget)
        self.funcGroupBox.setObjectName(u"funcGroupBox")
        self.funcGroupBox.setGeometry(QRect(10, 10, 880, 200))
        
        # plainTextEdit
        self.plainTextEdit = QPlainTextEdit(self.funcGroupBox)
        self.plainTextEdit.setObjectName(u"plainTextEdit")
        self.plainTextEdit.setGeometry(QRect(10, 30, 860, 50))
        
        # saveInput button
        self.saveInput = QPushButton(self.funcGroupBox)
        self.saveInput.setObjectName(u"saveInput")
        self.saveInput.setGeometry(QRect(10, 90, 150, 35))
        
        # clearButton button
        self.clearButton = QPushButton(self.funcGroupBox)
        self.clearButton.setObjectName(u"clearButton")
        self.clearButton.setGeometry(QRect(170, 90, 150, 35))
        
        # inputWebEngine
        self.inputWebEngine = QWebEngineView(self.funcGroupBox)
        self.inputWebEngine.setObjectName(u"inputWebEngine")
        self.inputWebEngine.setGeometry(QRect(10, 135, 860, 60))
        
        # problemOptions
        self.problemOptions = QGroupBox(self.centralwidget)
        self.problemOptions.setObjectName(u"problemOptions")
        self.problemOptions.setGeometry(QRect(10, 220, 880, 200))
        
        # Label for eps_1
        self.eps1Label = QLabel(self.problemOptions)
        self.eps1Label.setObjectName(u"eps1Label")
        self.eps1Label.setGeometry(QRect(10, 30, 150, 25))
        
        # eps_1
        self.eps_1 = QDoubleSpinBox(self.problemOptions)
        self.eps_1.setObjectName(u"eps_1")
        self.eps_1.setGeometry(QRect(160, 30, 120, 30))
        self.eps_1.setDecimals(6)
        self.eps_1.setMinimum(0.000001)
        self.eps_1.setMaximum(1.0)
        self.eps_1.setValue(0.01)
        
        # Label for stepSize
        self.stepSizeLabel = QLabel(self.problemOptions)
        self.stepSizeLabel.setObjectName(u"stepSizeLabel")
        self.stepSizeLabel.setGeometry(QRect(10, 70, 150, 25))
        
        # stepSize
        self.stepSize = QDoubleSpinBox(self.problemOptions)
        self.stepSize.setObjectName(u"stepSize")
        self.stepSize.setGeometry(QRect(160, 70, 120, 30))
        self.stepSize.setDecimals(6)
        self.stepSize.setMinimum(0.000001)
        self.stepSize.setMaximum(1000.0)
        self.stepSize.setValue(1.0)
        
        # Label for initialPoint
        self.initialPointLabel = QLabel(self.problemOptions)
        self.initialPointLabel.setObjectName(u"initialPointLabel")
        self.initialPointLabel.setGeometry(QRect(10, 110, 150, 25))
        
        # initialPoint
        self.initialPoint = QDoubleSpinBox(self.problemOptions)
        self.initialPoint.setObjectName(u"initialPoint")
        self.initialPoint.setGeometry(QRect(160, 110, 120, 30))
        self.initialPoint.setDecimals(6)
        self.initialPoint.setMinimum(-1000000.0)
        self.initialPoint.setMaximum(1000000.0)
        self.initialPoint.setValue(0.0)
        
        # Label for eps_2 (выровнено с методом)
        self.eps2Label = QLabel(self.problemOptions)
        self.eps2Label.setObjectName(u"eps2Label")
        self.eps2Label.setGeometry(QRect(300, 30, 150, 25))
        
        # eps_2 (выровнено с методом)
        self.eps_2 = QDoubleSpinBox(self.problemOptions)
        self.eps_2.setObjectName(u"eps_2")
        self.eps_2.setGeometry(QRect(500, 30, 120, 30))
        self.eps_2.setDecimals(6)
        self.eps_2.setMinimum(0.000001)
        self.eps_2.setMaximum(1.0)
        self.eps_2.setValue(0.0001)
        
        # Label for maxIterationCount (выровнено с методом)
        self.maxIterLabel = QLabel(self.problemOptions)
        self.maxIterLabel.setObjectName(u"maxIterLabel")
        self.maxIterLabel.setGeometry(QRect(300, 70, 200, 25))
        
        # maxIterationCount (выровнено с методом)
        self.maxIterationCount = QSpinBox(self.problemOptions)
        self.maxIterationCount.setObjectName(u"maxIterationCount")
        self.maxIterationCount.setGeometry(QRect(500, 70, 120, 30))
        self.maxIterationCount.setMinimum(1)
        self.maxIterationCount.setMaximum(5000)
        self.maxIterationCount.setValue(1000)
        
        # Label for methodsComboBox
        self.methodLabel = QLabel(self.problemOptions)
        self.methodLabel.setObjectName(u"methodLabel")
        self.methodLabel.setGeometry(QRect(300, 110, 200, 25))
        
        # methodsComboBox (растянуто для полного отображения)
        self.methodsComboBox = QComboBox(self.problemOptions)
        self.methodsComboBox.setObjectName(u"methodsComboBox")
        self.methodsComboBox.setGeometry(QRect(500, 110, 360, 30))
        
        # optimizeButton
        self.optimizeButton = QPushButton(self.problemOptions)
        self.optimizeButton.setObjectName(u"optimizeButton")
        self.optimizeButton.setGeometry(QRect(10, 150, 860, 40))
        
        # minimizationResult
        self.minimizationResult = QGroupBox(self.centralwidget)
        self.minimizationResult.setObjectName(u"minimizationResult")
        self.minimizationResult.setGeometry(QRect(10, 430, 880, 260))
        
        # outputWebEngine
        self.outputWebEngine = QWebEngineView(self.minimizationResult)
        self.outputWebEngine.setObjectName(u"outputWebEngine")
        self.outputWebEngine.setGeometry(QRect(10, 30, 860, 220))
        
        MainWindow.setCentralWidget(self.centralwidget)
        
        # MenuBar
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 900, 22))
        
        # File menu
        self.file = QMenu(self.menubar)
        self.file.setObjectName(u"file")
        
        # Help menu
        self.help = QMenu(self.menubar)
        self.help.setObjectName(u"help")
        
        MainWindow.setMenuBar(self.menubar)
        
        # StatusBar
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)
        
        # Actions
        self.load_json_action = QAction(MainWindow)
        self.load_json_action.setObjectName(u"load_json_action")
        
        self.save_problem_action = QAction(MainWindow)
        self.save_problem_action.setObjectName(u"save_problem_action")
        
        self.about_program_action = QAction(MainWindow)
        self.about_program_action.setObjectName(u"about_program_action")
        
        self.show_notation_action = QAction(MainWindow)
        self.show_notation_action.setObjectName(u"show_notation_action")
        
        self.menubar.addAction(self.file.menuAction())
        self.menubar.addAction(self.help.menuAction())
        
        self.retranslateUi(MainWindow)
        QMetaObject.connectSlotsByName(MainWindow)
    
    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Оптимизация функций", None))
        self.funcGroupBox.setTitle(QCoreApplication.translate("MainWindow", u"Функция", None))
        self.problemOptions.setTitle(QCoreApplication.translate("MainWindow", u"Параметры задачи", None))
        self.minimizationResult.setTitle(QCoreApplication.translate("MainWindow", u"Результат минимизации", None))
        self.saveInput.setText(QCoreApplication.translate("MainWindow", u"Сохранить", None))
        self.clearButton.setText(QCoreApplication.translate("MainWindow", u"Очистить", None))
        self.optimizeButton.setText(QCoreApplication.translate("MainWindow", u"Найти оптимум целевой функции", None))
        self.file.setTitle(QCoreApplication.translate("MainWindow", u"Файл", None))
        self.help.setTitle(QCoreApplication.translate("MainWindow", u"Помощь", None))
        self.load_json_action.setText(QCoreApplication.translate("MainWindow", u"Загрузить задачу из JSON", None))
        self.save_problem_action.setText(QCoreApplication.translate("MainWindow", u"Сохранить задачу в JSON", None))
        self.about_program_action.setText(QCoreApplication.translate("MainWindow", u"О программе", None))
        self.show_notation_action.setText(QCoreApplication.translate("MainWindow", u"Обозначения", None))
        self.eps1Label.setText(QCoreApplication.translate("MainWindow", u"eps1:", None))
        self.eps2Label.setText(QCoreApplication.translate("MainWindow", u"eps2:", None))
        self.stepSizeLabel.setText(QCoreApplication.translate("MainWindow", u"Шаг:", None))
        self.maxIterLabel.setText(QCoreApplication.translate("MainWindow", u"Макс. кол-во итераций:", None))
        self.initialPointLabel.setText(QCoreApplication.translate("MainWindow", u"Начальная точка:", None))
        self.methodLabel.setText(QCoreApplication.translate("MainWindow", u"Метод:", None))

