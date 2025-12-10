# This Python file uses the following encoding: utf-8
from PySide6.QtWidgets import (
    QDialog, QFileDialog
)

from ui_info_dialog import Ui_Dialog

import sys, logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
handler = logging.StreamHandler(sys.stdout)

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
handler.setLevel(logging.DEBUG)
logger.addHandler(handler)


class InfoDialog(QDialog):
    def __init__(
            self,
            content: str,
            is_show_save_button=False,
            title: str = 'Справка',
            parent=None
    ):
        super().__init__(parent)

        self.setWindowTitle(title)
        self.ui = Ui_Dialog()
        self.ui.setupUi(self)
        
        # Применяем стили родительского окна, если они есть
        if parent:
            self.setStyleSheet(parent.styleSheet())

        self.ui.okButton.clicked.connect(lambda: self.close())

        self.ui.saveReportButton.setEnabled(is_show_save_button)
        self.ui.saveReportButton.setVisible(is_show_save_button)
        self.ui.saveReportButton.clicked.connect(self.__on_save_report_button_clicked)

        # Определяем, является ли контент HTML или обычным текстом
        # Если контент начинается с HTML тегов, используем setHtml, иначе setPlainText
        if content.strip().startswith('<') and ('<div' in content or '<h' in content or '<p' in content or '<ul' in content):
            self.ui.textEdit.setHtml(content)
        else:
            self.ui.textEdit.setPlainText(content)

    def __on_save_report_button_clicked(self):
        import os
        # Сохраняем в папку проекта
        default_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports')
        os.makedirs(default_path, exist_ok=True)
        
        file_name = QFileDialog.getSaveFileName(
            self, 
            'Сохранить отчёт', 
            os.path.join(default_path, 'report.txt'),
            'Текстовые файлы (*.txt);; Все файлы (*.*)'
        )

        if file_name[0]:
            try:
                with open(file_name[0], 'w+', encoding='utf-8') as output_file:
                    output_file.write(self.ui.textEdit.toPlainText())
                logger.info('Отчет успешно сохранен в %s', file_name[0])
            except OSError as ex:
                logger.error('Ошибка при открытии файла "%s" для сохранения отчета: %s', file_name[0], ex)
