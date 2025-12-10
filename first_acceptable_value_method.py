import numpy as np
import scipy as sc

from typing import Callable, Union
from scipy.optimize import OptimizeResult, minimize_scalar

import sympy as smp


def first_acceptable_value_method(
        fun: Callable,
        initial_point: float,
        maxiter=1000,
        # Величина шага > 0
        stepsize=1,
        # Точность
        tol: float = 1e-2,
        tol_f: float = 1e-4,
        # Для формирования отчета
        callback: Union[Callable, None] = None,
        var: Union[smp.Symbol, None] = None,
        func_sympy=None,
        args=(),
        # Параметры задачи, такие как максимальное количество итераций, шаг
        **options
) -> OptimizeResult:
    """
        Реализация метода первого приемлемого значения

        :param func: Целевая ф-ция
        :param maxiter: Максимальное количество итераций, по достижении которого ф-ция гарантированно завершит работу
        :tol: Относительную точность оценки значения точки минимума
        :tol_f: Относительную точность оценки значения ф-ции в этой точке eps2. tol_f должно быть на один или два порядка меньше tol
        :param stepsize: Величина шага вдоль оси Ox
        :callback: Ф-ция, добавляющая запись в отчет на каждой итерации

        :return: Экземпляр OptimizeResult, где
            x -> точка минимума;
            fun -> минимум;
            nit -> итоговое количество итераций
            success -> Статус, отображает найден ли оптимум, или ф-ция завершила работу по достижении максимального числа итераций.
    """
    x = var
    if func_sympy is not None:
        f_prime_sym = smp.diff(func_sympy, x)
    else:
        # Fallback если func_sympy не передан
        raise ValueError("func_sympy должен быть передан для метода первого допустимого значения")

    x1 = initial_point
    report = []

    for k in range(maxiter):
        x2 = x1 + stepsize

        f1 = fun(x1)
        f2 = fun(x2)
        f1_prime = float(f_prime_sym.evalf(subs={x: x1}))

        if f1 <= f2:
            x3 = x1 - stepsize
        else:
            x3 = x1 + 2 * stepsize

        f3 = fun(x3)

        # Избегаем деления на ноль
        if abs(x1) < 1e-10:
            x1 = 1e-10 if x1 >= 0 else -1e-10

        a0 = (f1 - f2 - f1_prime + f1_prime * x2 / x1) / ((x1 - x2) * (x1 + x2 - 2))
        a1 = (f1_prime - 2 * a0 * x1) / x1
        a2 = f1 - a0 * x1 ** 2 - a1 * x1

        x_tilde = -a1 / (2 * a0)
        f_tilde = fun(x_tilde)

        f_min = min(f1, f2, f3)
        x_min = x1 if f_min == f1 else (x2 if f_min == f2 else x3)

        # Добавляем запись в отчет
        if callback:
            callback(k, x_tilde, f_tilde)

        if abs((f_min - f_tilde) / f_tilde) <= tol_f and abs((x_min - x_tilde) / x_tilde) <= tol:
            return OptimizeResult(
                x=x_tilde, fun=x_tilde, success=True, nit=k + 1, message=f'Минимум успешно найден на {k}-й итерации'
            )

        if x_tilde < min(x1, x2, x3) or x_tilde > max(x1, x2, x3):
            x1 = x_min
        else:
            x1, x2, x3 = sorted([x1, x2, x3, x_tilde])[:3]

    return OptimizeResult(
        x=x_min, fun=f_min, success=False, nit=maxiter, message="Достигнуто максимальное количество итераций."
    )
