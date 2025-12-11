import numpy as np
import scipy as sc

from typing import Callable, Union
from scipy.optimize import OptimizeResult, minimize_scalar

import sympy as smp
import math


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
    x = var
    if func_sympy is not None:
        fun_prime_sympy = smp.diff(func_sympy, x)
    else:
        # Fallback если func_sympy не передан
        raise ValueError("func_sympy должен быть передан для метода Дэвидона")

    def derivative(f_prime_sym, x_val):
        """Численное вычисление производной с помощью sympy"""
        try:
            return float(f_prime_sym.evalf(subs={x: x_val}))
        except:
            # Если не удалось вычислить производную, возвращаем большое значение
            return float('inf')

    x1 = initial_point
    f1 = fun(x1)
    f1_prime = derivative(fun_prime_sympy, x1)

    # Проверка на начальную точку близкую к минимуму
    if abs(f1_prime) < tol:
        if callback:
            callback(0, x1, f1)
        return OptimizeResult(x=x1, fun=f1, success=True, nfev=1, nit=0, message="Начальная точка близка к минимуму.")

    # Определяем направление поиска
    direction = -1 if f1_prime > 0 else 1

    # Находим интервал, где производные имеют разные знаки
    x2 = x1 + direction * stepsize
    f2 = fun(x2)
    f2_prime = derivative(fun_prime_sympy, x2)

    nfev = 2
    k = 0

    # Поиск интервала с разными знаками производных
    while nfev < maxiter:
        if f1_prime * f2_prime <= 0:
            break

        x1, f1, f1_prime = x2, f2, f2_prime
        stepsize *= 2
        x2 = x1 + direction * stepsize
        f2 = fun(x2)
        f2_prime = derivative(fun_prime_sympy, x2)
        nfev += 1

    if nfev >= maxiter or abs(x2 - x1) < 1e-10:
        # Не удалось найти интервал, возвращаем лучшую из найденных точек
        if f1 < f2:
            best_x, best_f = x1, f1
        else:
            best_x, best_f = x2, f2
        if callback:
            callback(k, best_x, best_f)
        return OptimizeResult(x=best_x, fun=best_f, success=False, nfev=nfev, nit=k, message="Не удалось найти интервал.")

    # Основной цикл кубической интерполяции
    for iteration in range(maxiter - nfev):
        # Проверка на деление на ноль
        if abs(x2 - x1) < 1e-10:
            break

        # Вычисление параметров кубической интерполяции
        z = (3 * (f1 - f2) / (x2 - x1)) + f1_prime + f2_prime
        
        # Проверка на отрицательное значение под корнем
        discriminant = z ** 2 - f1_prime * f2_prime
        if discriminant < 0:
            # Если дискриминант отрицательный, используем линейную интерполяцию
            if abs(f1_prime - f2_prime) < 1e-10:
                x_tilde = (x1 + x2) / 2
            else:
                x_tilde = x1 - f1_prime * (x2 - x1) / (f2_prime - f1_prime)
        else:
            w = np.sqrt(discriminant)
            denominator = f2_prime - f1_prime + 2 * w
            
            if abs(denominator) < 1e-10:
                # Если знаменатель близок к нулю, используем среднюю точку
                x_tilde = (x1 + x2) / 2
            else:
                mu = (f2_prime + w - z) / denominator
                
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

        if callback:
            callback(k, x_tilde, f_tilde)

        # Проверка критерия останова
        if abs(x_tilde) > 1e-10:
            rel_x_change = abs((x1 - x_tilde) / x_tilde)
        else:
            rel_x_change = abs(x1 - x_tilde)
        
        if abs(f_tilde_prime) <= tol and rel_x_change <= tol_f:
            return OptimizeResult(x=x_tilde, fun=f_tilde, success=True, nfev=nfev, nit=k, message="Оптимум найден.")

        # Обновление интервала
        if f_tilde <= min(f1, f2):
            if f_tilde_prime * f1_prime < 0:
                # Корень между x1 и x_tilde
                x2, f2, f2_prime = x_tilde, f_tilde, f_tilde_prime
            elif f_tilde_prime * f2_prime < 0:
                # Корень между x_tilde и x2
                x1, f1, f1_prime = x_tilde, f_tilde, f_tilde_prime
            else:
                # Производная не меняет знак, выбираем лучшую точку
                if f_tilde < f1:
                    x1, f1, f1_prime = x_tilde, f_tilde, f_tilde_prime
                else:
                    x2, f2, f2_prime = x_tilde, f_tilde, f_tilde_prime
        else:
            # Если значение функции не улучшилось, сужаем интервал
            if abs(x_tilde - x1) < abs(x_tilde - x2):
                x1 = x_tilde
                f1 = f_tilde
                f1_prime = f_tilde_prime
            else:
                x2 = x_tilde
                f2 = f_tilde
                f2_prime = f_tilde_prime

    # Если достигнуто максимальное число итераций, возвращаем лучшую найденную точку
    if f1 < f2:
        best_x, best_f = x1, f1
    else:
        best_x, best_f = x2, f2
    
    return OptimizeResult(x=best_x, fun=best_f, success=False, nfev=nfev, nit=k, message="Достигнуто максимальное число итераций.")
