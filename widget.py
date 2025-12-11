from method_context import *

from utils import *
from constants import *

from info_dialog import InfoDialog

import sympy as smp
import os, sys, json, yaml, re

from PySide6.QtWidgets import (
    QWidget, QMainWindow, QPlainTextEdit, QFileDialog, QTableWidgetItem, QMenuBar
)
from PySide6.QtGui import (
    QAction
)
from PySide6.QtCore import QUrl, Qt

from ui_form import Ui_MainWindow


class Widget(QMainWindow):
    logger = get_logger(__name__)
    # Загружаем конфигурацию из файлов
    messages = load_config('./data/messages.yaml', 'yaml', yaml.safe_load)
    config = load_config('./data/config.yaml', 'yaml', yaml.safe_load)
    theme = load_config('./data/theme.json', 'json', json.load)

    html_template = load_html_template(theme, config)

    def __init__(self, parent=None):
        # Конфигурация виджета верхнего уровня
        super().__init__(parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        # Блокируем изменение размера окна
        self.setFixedSize(900, 700)
        self.setWindowTitle(
            Widget.messages['main-window']['widget']['title']
        )
        self.ui.funcGroupBox.setTitle(
            Widget.messages['main-window']['func-group-box']['title']
        )
        self.ui.problemOptions.setTitle(
            Widget.messages['main-window']['problem-options-group-box']['title']
        )
        self.ui.minimizationResult.setTitle(
            Widget.messages['main-window']['minimization-result-group-box']['title']
        )

        # --- Свойства
        self.problem = None

        # --- Настраиваем внешний вид приложения
        style_sheet = load_style_sheet(Widget.theme)
        self.setStyleSheet(style_sheet)

        self.__init_combo_box()
        # --- Инициализация главного меню
        self.__init_menu_bar()

        # --- Инициализация панелей управления
        self.__init_tab()

    def __init_combo_box(self):
        self.ui.methodsComboBox.addItems(
            Widget.messages['combo-box']['methods']
        )

    def __init_menu_bar(self):
        self.ui.load_json_action.setText(
            Widget.messages['menu']['file']['load-json'])
        self.ui.file.addAction(self.ui.load_json_action)
        self.ui.load_json_action.triggered.connect(
            self.__on_load_json_action_triggered)

        self.ui.save_problem_action.setText(
            Widget.messages['menu']['file']['save-problem'])
        self.ui.file.addAction(self.ui.save_problem_action)
        self.ui.save_problem_action.triggered.connect(
            self.__on_save_problem_action_triggered)

        self.ui.about_program_action.setText(
            Widget.messages['menu']['help']['about-program']['label'])
        self.ui.about_program_action.triggered.connect(
            lambda: self.__show_info_dialog(
                Widget.messages['menu']['help']['about-program']['content'],
                Widget.messages['menu']['help']['about-program']['label']
            )
        )

        self.ui.show_notation_action.setText(
            Widget.messages['menu']['help']['notation']['label'])

        self.ui.show_notation_action.triggered.connect(lambda:
                                                       self.__show_info_dialog(
                                                           Widget.messages['menu']['help']['notation']['content'],
                                                           Widget.messages['menu']['help']['notation']['label']
                                                       )
                                                       )

        self.ui.help.addAction(self.ui.about_program_action)
        self.ui.help.addAction(self.ui.show_notation_action)

    def __init_tab(self):
        # spacing между кнопкой и textEdit

        self.ui.optimizeButton.setEnabled(False)

        placeholder_text = Widget.messages["form"]["input"]["placeholder"]
        self.ui.plainTextEdit.setPlaceholderText(placeholder_text)

        # Сигналы и слоты

        self.ui.saveInput.clicked.connect(self.on_save_button_clicked)
        self.ui.clearButton.clicked.connect(self.on_clear_button_clicked)

        self.ui.optimizeButton.clicked.connect(self.on_optimize_button_clicked)

        html_page = Widget.html_template.replace(BODY_PLACEHOLDER, '')

        self.base_url = QUrl.fromLocalFile(os.path.dirname(os.path.abspath(__file__)) + '/')
        self.ui.inputWebEngine.setHtml(html_page, baseUrl=self.base_url)
        self.ui.outputWebEngine.setHtml(html_page, baseUrl=self.base_url)

        Widget.logger.info('base_url: %s', self.base_url.toString())

        # Отладка
        self.ui.inputWebEngine.page().toPlainText(lambda html: Widget.logger.debug(
            'setted html: %s', len(html) if html is not None else 'None'))

    def __show_info_dialog(self, content: str, title: str):
        info_dialog = InfoDialog(
            content=content,
            is_show_save_button=False,
            title=title,
            parent=self
        )
        info_dialog.show()

    def on_clear_button_clicked(self):
        """Очищает все поля ввода и отображения"""
        # Очищаем поле ввода функции
        self.ui.plainTextEdit.clear()
        
        # Очищаем отображение функции
        self.ui.inputWebEngine.setHtml(
            Widget.html_template.replace(BODY_PLACEHOLDER, '')
        )
        
        # Очищаем результат оптимизации
        self.ui.outputWebEngine.setHtml(
            Widget.html_template.replace(BODY_PLACEHOLDER, '')
        )
        
        # Сбрасываем problem
        self.problem = None
        
        # Отключаем кнопку оптимизации
        self.ui.optimizeButton.setEnabled(False)
        
        Widget.logger.info('Все поля очищены')

    def on_save_button_clicked(self):

        # Сбрасываем сод. outputWebEngine
        self.ui.outputWebEngine.setHtml(
            Widget.html_template.replace(BODY_PLACEHOLDER, '')
        )

        isButtonEnabled = True

        var, func = None, None
        try:
            # (?<=[^a-zA-Z0-9])[xyzXYZ](?=[^a-zA-Z0-9])
            source_func = self.ui.plainTextEdit.toPlainText()
            if len(source_func) == 0:
                Widget.logger.error('Передано пустое выражение')
                raise ValueError(Widget.messages['form']['output']['function']['empty'])

            first_pattern = r'='
            source_func_parts = re.split(first_pattern, source_func)
            match len(source_func_parts):
                # Отсутствуют знаки равенства
                case 1:
                    source_func = source_func_parts[0]
                # Один или два знака равенства
                case 2 | 3:
                    source_func = source_func_parts[1]
                case _:
                    Widget.logger.error('В выражении более двух  знаков "=" (равенства)')
                    raise ValueError(Widget.messages['form']['output']['function']['invalid'])

            # Разрешаем точку и запятую для дробных чисел
            second_pattern = r'[^a-zA-Z0-9+\(\)\[\]\-\ \*\/\.,]+|[a-zA-Z]\[?[0-9]+\]?'

            source_func = re.sub(second_pattern, '', source_func).strip()

            # Преобразуем запятую в точку для дробных чисел (sympy использует точку)
            # Заменяем запятую на точку только в контексте чисел (цифра,запятая,цифра)
            source_func = re.sub(r'(\d),(\d)', r'\1.\2', source_func)

            # Валидация дробных чисел: проверяем на некорректные форматы
            # Не должно быть двух точек подряд (после преобразования запятых)
            if re.search(r'\.{2,}', source_func):
                Widget.logger.error('Некорректный формат дробного числа: несколько точек подряд')
                raise ValueError(Widget.messages['form']['output']['function']['invalid'])
            
            # Проверяем на некорректные комбинации разделителей
            # Не должно быть точки и запятой подряд (например, 0.,5 или 0,.5)
            if re.search(r'[.,][.,]', source_func):
                Widget.logger.error('Некорректный формат дробного числа: точка и запятая подряд')
                raise ValueError(Widget.messages['form']['output']['function']['invalid'])

            # Удаляем ведущие нули в целых числах (например, 05 -> 5, 007 -> 7)
            # Но сохраняем 0.5, 0.05 и т.д. (дробные числа)
            source_func = re.sub(r'\b0+([1-9]\d*)\b', r'\1', source_func)

            if len(source_func) == 0:
                Widget.logger.error('В выражении отсутствуют допустимые ф-ции, операторы или переменные и т.п.')
                raise ValueError(Widget.messages['form']['output']['function']['empty'])

            # Добавить проверку на размерность
            source_variables = set(
                re.findall(
                    r'(?:(?<=\W)|(?<=^))[a-zA-Z](?:(?=\W)|(?=$))',
                    source_func
                )
            )

            if len(source_variables) != 1:
                Widget.logger.error('Задан а ф-ция %d переменных.' % (len(source_variables)))
                raise ValueError(Widget.messages['form']['output']['function']['multi-dimension'].replace(r'{0}',
                                                                                                          str(len(
                                                                                                              source_variables))))

            var = smp.symbols(next(iter(source_variables)))

            # Преобразуем функции в формат sympy
            source_func = source_func.replace('arctg', 'atan')
            source_func = source_func.replace('arcctg', 'acot')
            source_func = source_func.replace('arccos', 'acos')
            source_func = source_func.replace('arcsin', 'asin')
            source_func = source_func.replace('tg', 'tan')
            source_func = source_func.replace('ctg', 'cot')
            source_func = source_func.replace('ln', 'log')  # ln -> log (натуральный логарифм)
            # lg нужно преобразовать в log10, но только если это не часть слова
            source_func = re.sub(r'\blg\b', 'log10', source_func)
            # log(x) без второго аргумента -> log(x, 2) (логарифм по основанию 2)
            # Ищем log( и заменяем на log(, 2) только если нет второго аргумента
            # Это сложная замена, делаем через регулярное выражение
            def replace_log(match):
                func_call = match.group(0)
                # Если уже есть запятая (второй аргумент), не трогаем
                if ',' in func_call:
                    return func_call
                # Иначе добавляем , 2 перед закрывающей скобкой
                return func_call.replace(')', ', 2)')
            source_func = re.sub(r'\blog\s*\([^)]+\)', replace_log, source_func)

            func = smp.simplify(source_func)
            Widget.logger.debug("func: %s", func)

            if func.has(smp.zoo) or func.has(smp.nan):
                Widget.logger.error('В выражении присутствует деление на 0, или другая ошибка')
                raise ValueError(Widget.messages['form']['output']['function']['invalid'])

            # Генерируем красивый LaTeX с улучшенным форматированием
            func_latex_raw = smp.latex(func, mode='plain')
            
            # Преобразуем обратно функции в читаемый формат для отображения
            # Обрабатываем в правильном порядке, чтобы не заменить уже замененное
            func_latex_raw = func_latex_raw.replace(r'\operatorname{atan}', r'\arctan')
            func_latex_raw = func_latex_raw.replace(r'\operatorname{acot}', r'\operatorname{arccot}')
            func_latex_raw = func_latex_raw.replace(r'\operatorname{acos}', r'\arccos')
            func_latex_raw = func_latex_raw.replace(r'\operatorname{asin}', r'\arcsin')
            func_latex_raw = func_latex_raw.replace(r'\tan', r'\operatorname{tg}')
            func_latex_raw = func_latex_raw.replace(r'\cot', r'\operatorname{ctg}')
            # log с основанием обрабатываем сначала
            func_latex_raw = func_latex_raw.replace(r'\log_{10}', r'\lg')
            func_latex_raw = func_latex_raw.replace(r'\log_{2}', r'\log')
            # Затем log без основания -> ln (натуральный логарифм)
            func_latex_raw = re.sub(r'\\log\s*(?![_\{])', r'\\ln ', func_latex_raw)
            # Для exp используем e^{...} вместо exp(...)
            func_latex_raw = re.sub(r'\\exp\s*\{([^}]+)\}', r'e^{\1}', func_latex_raw)
            func_latex_raw = re.sub(r'\\exp\s*\(([^)]+)\)', r'e^{\1}', func_latex_raw)
            # Улучшаем отображение умножения - убираем лишние \cdot между числами и переменными
            # Но оставляем \cdot в других контекстах
            func_latex_raw = re.sub(r'(\d)\s*\\cdot\s*([a-zA-Z])', r'\1 \2', func_latex_raw)
            func_latex_raw = re.sub(r'([a-zA-Z])\s*\\cdot\s*(\d)', r'\1 \2', func_latex_raw)
            func_latex_raw = re.sub(r'(\d)\s*\\cdot\s*(\d)', r'\1 \2', func_latex_raw)
            
            func_latex = TEX_FUNC_TEMPLATE % func_latex_raw

            self.ui.inputWebEngine.setHtml(
                Widget.html_template.replace(
                    BODY_PLACEHOLDER,
                    HTML_LATEX_TEMPLATE.replace(
                        LATEX_PLACEHOLDER,
                        func_latex
                    )
                ),
                baseUrl=self.base_url
            )

            self.problem = Problem()
            self.problem.var = var
            self.problem.func = func

        except Exception as ex:
            # Форматируем ошибку с переносами строк и скроллом
            error_message = str(ex).replace('<', '&lt;').replace('>', '&gt;')
            error_html = f"""
            <div style="color: #ff4444; padding: 10px; font-size: 12pt; white-space: pre-wrap; word-wrap: break-word; overflow-y: auto; max-height: 100%;">
                <strong>Ошибка:</strong><br/>
                {error_message}
            </div>
            """
            self.ui.inputWebEngine.setHtml(
                Widget.html_template.replace(
                    BODY_PLACEHOLDER,
                    error_html
                )
            )
            isButtonEnabled = False
            Widget.logger.exception(get_error_message('Произошла ошибка', ex))

        finally:
            self.ui.optimizeButton.setEnabled(isButtonEnabled)
            Widget.logger.debug('var: %s, func: %s', var, func)

    def on_optimize_button_clicked(self):
        self.problem.tol = self.ui.eps_1.value()
        self.problem.tol_f = self.ui.eps_2.value()
        self.problem.max_iteration_count = self.ui.maxIterationCount.value()
        self.problem.initial_point = self.ui.initialPoint.value()
        self.problem.step_size = self.ui.stepSize.value()

        html_body = ''
        try:

            # Можно выполнять вычисления
            methods_context = MethodsContext(
                self.problem
            )
            minimize_result = methods_context.minimize(
                self.ui.methodsComboBox.currentText()
            )

            output_latex = TEX_OUTPUT_TEMPLATE % (
                minimize_result.x,
                minimize_result.fun,
                minimize_result.nit if hasattr(minimize_result, 'nit') else minimize_result.nfev
            )

            html_body = HTML_LATEX_TEMPLATE.replace(
                LATEX_PLACEHOLDER,
                output_latex
            )

            Widget.logger.info('Мат выражение успешно сформировано')

            # Формируем отчет
            report_text = "Отчет о минимизации:\n\n"
            if hasattr(minimize_result, 'report') and minimize_result.report:
                for record in minimize_result.report:
                    report_text += f"Итерация k = {record.k}; x_k = {record.x_k:.6f}; f_k = {record.f_k:.6f}\n"
            else:
                report_text += "Отчет недоступен\n"
            
            dialog = InfoDialog(
                content=report_text,
                is_show_save_button=True,
                title='Отчёт',
                parent=self
            )
            dialog.show()

        except ValueError as ex:
            error_message = str(ex).replace('<', '&lt;').replace('>', '&gt;')
            html_body = f"""
            <div style="color: #ff4444; padding: 10px; font-size: 12pt; white-space: pre-wrap; word-wrap: break-word; overflow-y: auto; max-height: 100%;">
                <strong>{Widget.messages['form']['output']['function']['illegal-arguments']}</strong><br/><br/>
                {error_message}
            </div>
            """
            Widget.logger.exception(get_error_message('Невозможно выполнить вычисления', ex))

        except KeyError as ex:
            dialog = InfoDialog(Widget.messages['form']['output']['function']['report-not-exists'], True, self)
            Widget.logger.exception(get_error_message('В результатах вычисления отсутствует отчет', ex))

        except Exception as ex:
            error_message = str(ex).replace('<', '&lt;').replace('>', '&gt;')
            html_body = f"""
            <div style="color: #ff4444; padding: 10px; font-size: 12pt; white-space: pre-wrap; word-wrap: break-word; overflow-y: auto; max-height: 100%;">
                <strong>{Widget.messages['form']['output']['function']['not-acceptable']}</strong><br/><br/>
                {error_message}
            </div>
            """
            Widget.logger.exception(get_error_message('Задана ф-ция, имеющая точку разрыва', ex))

        finally:
            self.ui.outputWebEngine.setHtml(
                Widget.html_template.replace(
                    BODY_PLACEHOLDER, html_body
                ),
                baseUrl=self.base_url
            )
            self.ui.optimizeButton.setEnabled(False)

    def __on_load_json_action_triggered(self):
        filename = QFileDialog.getOpenFileName(
            self,
            Widget.messages['dialog']['load-json'],
            ".",
            "JSON файлы (*.json);;Все файлы (*.*)",
            "",
            QFileDialog.Option.ReadOnly
        )

        if len(filename) == 0:
            Widget.logger.info('Путь к файлу не выбран')
            return

        suffix = get_path_suffix(filename[0])
        if suffix != '.json':
            self.ui.inputWebEngine.setHtml(
                Widget.html_template.replace(
                    BODY_PLACEHOLDER,
                    Widget.messages['form']['output']['load-json']['invalid']['suffix']
                ),
                baseUrl=self.base_url
            )
            Widget.logger.info('Имя файла "%s" не оканчивается суффиксом ".json", суффикс: %s', filename[0], suffix)
            return

        problem_dict = load_config(filename[0], 'json', json.load)

        Widget.logger.info('Содержимое файла %s:\n%s', filename[0], problem_dict)

        if any(key in problem_dict for key in MUST_HAVE_KEYS) == False:
            self.ui.inputWebEngine.setHtml(
                Widget.html_template.replace(
                    BODY_PLACEHOLDER,
                    Widget.messages['form']['output']['load-json']['invalid']['structure']
                )
            )
            Widget.logger.error('В json файле отсутствует один из обязательных ключей')
            return

            # Проверка полей на тип

        if any(isinstance(value, target_type) for value in list(problem_dict.values()) for target_type in
               MUST_HAVE_TYPES) == False:
            self.ui.inputWebEngine.setHtml(
                Widget.html_template.replace(
                    BODY_PLACEHOLDER,
                    Widget.messages['form']['output']['load-json']['invalid']['types']
                )
            )
            Widget.logger.error('Хотя бы один из полей json файла имеет некорректный тип')
            return

        # Устанавливаем значения полей
        self.ui.plainTextEdit.setPlainText(
            problem_dict['func']
        )
        self.ui.eps_1.setValue(
            problem_dict['eps_1']
        )
        self.ui.eps_2.setValue(
            problem_dict['eps_2']
        )
        
        # Устанавливаем метод, если он указан в JSON
        if 'method' in problem_dict:
            method_name = problem_dict['method']
            index = self.ui.methodsComboBox.findText(method_name)
            if index >= 0:
                self.ui.methodsComboBox.setCurrentIndex(index)
                Widget.logger.info('Метод установлен из JSON: %s', method_name)
            else:
                Widget.logger.warning('Метод "%s" из JSON не найден в списке методов', method_name)
        self.ui.maxIterationCount.setValue(
            problem_dict['max_iteration_count']
        )
        self.ui.stepSize.setValue(
            problem_dict['step_size']
        )
        self.ui.initialPoint.setValue(
            problem_dict['initial_point']
        )

    def __on_save_problem_action_triggered(self):
        file_name = QFileDialog.getSaveFileName(
            self,
            Widget.messages['dialog']['save-problem'],
            "",
            "JSON файлы (*.json);;Все файлы (*.*)"
        )

        if len(file_name) == 0:
            self.diffTableInputLabel.setText("Файл для записи не выбран")
            return

        try:
            problem_json = open(file_name[0], "w+", encoding='utf-8')
        except OSError as ex:
            Widget.logger.exception(
                get_error_message('Возникла ошибка при открытии файла %s на запись.' % file_name[0], ex))

        with problem_json:
            fields_values = [
                self.ui.plainTextEdit.toPlainText(),
                self.ui.eps_1.value(),
                self.ui.eps_2.value(),
                self.ui.maxIterationCount.value(),
                self.ui.stepSize.value(),
                self.ui.initialPoint.value()
            ]
            Widget.logger.debug('Значения полей:\n%s', fields_values)
            # Сформировать словарь
            problem_dict = dict(zip(MUST_HAVE_KEYS, fields_values))
            # Добавляем метод отдельно
            problem_dict['method'] = self.ui.methodsComboBox.currentText()
            Widget.logger.debug('problem_dict:\n%s', problem_dict)
            json.dump(problem_dict, problem_json, ensure_ascii=False, indent=2)
            Widget.logger.info('Параметры задачи успешно сохранены в файл')

