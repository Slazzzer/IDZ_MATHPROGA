import sys, logging
from typing import Callable, Union


def get_logger(module_name: str) -> logging.Logger:
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.DEBUG)
    handler = logging.StreamHandler(sys.stdout)

    formatter = logging.Formatter('%(asctime)s %(levelname)s [%(name)s#%(funcName)s] at %(lineno)d --> %(message)s')
    handler.setFormatter(formatter)
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)

    return logger


logger = get_logger(__name__)


def get_error_message(message: str, ex: Exception) -> str:
    return '%s, см.:\n%s, %s: %s' % (message, ex.__class__, ex.__cause__, ex)


import os


def get_path_suffix(filename: str) -> str:
    return os.path.splitext(filename)[1]


import io, re


def load_config(

        filename: str,
        file_format: str,
        loader: Callable[[io.TextIOWrapper], dict[str, str]]
) -> Union[dict[str, str], None]:
    suffix = '.' + file_format
    if get_path_suffix(filename) != suffix:
        logger.error('Файл должен иметь суффикс ' + suffix)
        return None

    try:
        config_file = open(filename, 'r', encoding='utf-8')
    except OSError as ex:
        logger.error(get_error_message('Ошибка при окрытии файла ' + filename, ex))
        return None

    with config_file:
        config = loader(config_file)
        logger.info('Конфигурация успешно загружена.')
        return config


def load_style_sheet(theme: dict):
    try:
        style_qss = open('./style.qss', 'r')

    except OSError as ex:
        logger.error(get_error_message('Возникла ошибка при открытии файла style.qss', ex))

    with style_qss:
        style_sheet = style_qss.read()

        for key, value in theme.items():
            if isinstance(value, dict):
                # Если значение - словарь, обрабатываем его вложенные элементы
                for var, val in value.items():
                    style_sheet = style_sheet.replace(r'${%s}' % (var), val)
            elif isinstance(value, str):
                # Если значение - строка, используем ключ как имя переменной
                style_sheet = style_sheet.replace(r'${%s}' % (key), value)

    logger.info('Таблица стилей успешно настроена')
    return style_sheet


def load_html_template(
        theme: dict[str, str],
        config: dict[str, str]
) -> str:
    try:
        template = open('./templates/web-view-template.html', 'r')
    except OSError as ex:
        logger.error(get_error_message('Произошла ошибка при открытии html шаблона', ex))
        return None

    with template:
        # Чтобы был в строку
        template = ''.join([line.strip(' \n') for line in template.readlines()])

        template = template.replace(r'${script}', config['mathjax']['combined-component'])
        template = template.replace(r'--bg-color', theme['colors']['field'])
        template = template.replace('--text-color', theme['colors']['text'])

        logger.info('Шаблон успешно загружен и специализирован:\n%s', template)
        return template
