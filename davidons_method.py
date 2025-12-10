import numpy as np
import scipy as sc

from typing import Callable, Union
from scipy.optimize import OptimizeResult, minimize_scalar

import sympy as smp


def davidons_method(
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
        args=(),
        var: Union[smp.Symbol, None] = None,
        func_sympy=None,
        # Параметры задачи, такие как максимальное количество итераций, шаг
        **options
) -> OptimizeResult:
    """
        Реализация метода кубической интерполяции Дэвидона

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
    report = []

    x = var
    if func_sympy is not None:
        fun_prime_sympy = smp.diff(func_sympy, x)
    else:
        # Fallback если func_sympy не передан
        raise ValueError("func_sympy должен быть передан для метода Дэвидона")

    def derivative(f_prime_sym, x_val):
        """Численное вычисление производной с помощью sympy"""
        return float(f_prime_sym.evalf(subs={x: x_val}))

    x1 = initial_point
    f1 = fun(x1)
    f1_prime = derivative(fun_prime_sympy, x1)

    if abs(f1_prime) < tol:
        return OptimizeResult(x=x1, success=True, nfev=1, message="Начальная точка близка к минимуму.")

    direction = -1 if f1_prime > 0 else 1

    x2 = x1 + direction * stepsize
    f2 = fun(x2)
    f2_prime = derivative(fun_prime_sympy, x2)

    nfev = 2

    while nfev < maxiter:
        if f1_prime * f2_prime <= 0:
            break

        x1, f1, f1_prime = x2, f2, f2_prime
        stepsize *= 2
        x2 = x1 + direction * stepsize
        f2 = fun(x2)
        f2_prime = derivative(fun_prime_sympy, x2)
        nfev += 1

    else:
        return OptimizeResult(x=None, success=False, nit=nfev, message="Не удалось найти интервал.")

    k = 0
    for _ in range(maxiter - nfev):
        z = (3 * (f1 - f2) / (x2 - x1)) + f1_prime + f2_prime
        w = np.sqrt(z ** 2 - f1_prime * f2_prime)
        mu = (f2_prime + w - z) / (f2_prime - f1_prime + 2 * w)

        if mu < 0:
            x_tilde = x2
        elif mu > 1:
            x_tilde = x1
        else:
            x_tilde = x2 - mu * (x2 - x1)

        f_tilde = fun(x_tilde)
        f_tilde_prime = derivative(fun_prime_sympy, x_tilde)
        nfev += 1
        k += 1

        if f_tilde <= f1:
            if abs(f_tilde_prime) <= tol and abs((x1 - x_tilde) / x_tilde) <= tol_f:
                if callback:
                    callback(k, x_tilde, f_tilde)
                return OptimizeResult(x=x_tilde, success=True, nfev=nfev, message="Оптимум найден.")

            if f_tilde_prime * f1_prime < 0:
                x2, f2, f2_prime = x1, f1, f1_prime
            else:
                x1, f1, f1_prime = x_tilde, f_tilde, f_tilde_prime

            x1, f1, f1_prime = x_tilde, f_tilde, f_tilde_prime

        else:
            x_tilde -= 0.5 * (x_tilde - x1)

        if callback:
            callback(k, x_tilde, f_tilde)

    return OptimizeResult(x=None, success=False, nit=maxiter, message="Достигнуто максимальное число итераций.")
