import numpy as np
import scipy as sc

from typing import Callable, Union
from scipy.optimize import OptimizeResult, minimize_scalar

def powells_method(
    fun: Callable,
    initial_point: float,
    maxiter = 1000,
    # Величина шага > 0
    stepsize = 1,
    # Точность
    tol: float = 1e-2,
    tol_f: float = 1e-4,
    # Для формирования отчета
    callback: Union[Callable, None] = None,
    args = (),
    # Параметры задачи, такие как максимальное количество итераций, шаг
    **options
) -> OptimizeResult:
    """
        Реализация метода квадратичной интерполяции Пауэлла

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

    k = 0

    # Инициализация точек
    x1 = initial_point
    x2 = x1 + stepsize
    f1 = fun(x1)
    f2 = fun(x2)

    if f1 > f2:
        x3 = x1 + 2 * stepsize
    else:
        x3 = x1 - stepsize
    f3 = fun(x3)

    while k < maxiter:
        # Сортировка точек по значениям функции
        points = [(x1, f1), (x2, f2), (x3, f3)]
        points.sort(key=lambda x: x[1])
        x_min, f_min = points[0]

        # Вычисляем x_tilde
        try:
            numerator = (
                (x2**2 - x3**2) * f1 + (x3**2 - x1**2) * f2 + (x1**2 - x2**2) * f3
            )
            denominator = (
                (x2 - x3) * f1 + (x3 - x1) * f2 + (x1 - x2) * f3
            )
            if abs(denominator) < 1e-12:
                raise ZeroDivisionError
            x_tilde = 0.5 * (numerator / denominator)
            f_tilde = fun(x_tilde)
        except ZeroDivisionError:
            x_tilde = x1
            f_tilde = f1

        # Добавляем запись в отчет
        if callback:
            callback(k, x_tilde, f_tilde)

        # Проверка критерия останова
        first_cond = abs((f_min - f_tilde) / f_tilde)
        second_cond = abs((x_min - x_tilde) / x_tilde)
        if first_cond <= tol_f and second_cond <= tol:
            return OptimizeResult(
                x=x_tilde, success=True, fun=f_tilde, nit=k,
                message=f'Минимум успешно найден на {k}-й итерации'
            )

        # Обновление точек
        if x_tilde >= x1 and x_tilde <= x3:
            if x_min < x_tilde:
                x1, f1 = x1, f1
                x2, f2 = x_min, f_min
                x3, f3 = x_tilde, f_tilde
            else:
                x1, f1 = x_tilde, f_tilde
                x2, f2 = x_min, f_min
                x3, f3 = x_min, f_min
        else:
            x1, f1 = x_tilde, f_tilde

        k += 1

    return OptimizeResult(
        x=x_tilde, success=False, fun=f_tilde, nit=maxiter,
        message='Превышено максимальное количество итераций'
    )
