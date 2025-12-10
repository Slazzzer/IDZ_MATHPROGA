# Глобальные переменные проекта
INLINE_LATEX_DELIM = r'$$'

BODY_PLACEHOLDER = r'${body}'
LATEX_PLACEHOLDER = r'${latex}'

HTML_LATEX_TEMPLATE = r"""
<div style="text-align: center; font-size:1.75rem;">
    \[%s\]
</div>""" % LATEX_PLACEHOLDER

TEX_FUNC_TEMPLATE = r'f(x) = %s'
TEX_OUTPUT_TEMPLATE = r'x_{{\min}} \approx %.6f;\quad f(x_{{\min}}) \approx %.6f;\quad k = %d'

# Сериализация/Десериализация
MUST_HAVE_KEYS = [
    'func',
    'eps_1',
    'eps_2',
    'max_iteration_count',
    'step_size',
    'initial_point'
]
MUST_HAVE_TYPES = [
    str,
    float,
    float,
    int,
    float,
    float
]
