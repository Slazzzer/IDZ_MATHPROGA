from problem import Problem

from powells_method import powells_method
from first_acceptable_value_method import first_acceptable_value_method
from davidons_method import davidons_method

from utils import get_logger, load_config

import scipy as sc
from scipy.optimize import OptimizeResult

from dataclasses import dataclass, asdict
from typing import Callable

import sympy as smp
import math


@dataclass
class ReportRecord:
    # Номер итерации
    k: int = 0
    # Текущее приближение к точке оптимума
    x_k: float = 0.0
    # Значение ф-ции на текущей итерации
    f_k: float = 0.0


def report_callback(report, k, x_k, f_k):
    report.append(ReportRecord(
        k=k,
        x_k=x_k,
        f_k=f_k
    ))
    # Логируем каждую 50-ю итерацию для отслеживания прогресса
    if k % 50 == 0 or k < 5:
        MethodsContext.logger.info('Итерация k = %d; x_k = %f; f_k = %f' % (k, x_k, f_k))


import yaml


class MethodsContext:
    logger = get_logger(__name__)
    messages = load_config('./data/messages.yaml', 'yaml', yaml.safe_load)
    methods_impl = [powells_method, first_acceptable_value_method, davidons_method]

    def __init__(self, problem: Problem):
        super().__init__()

        # Предусловия:
        if not all([v is not None for v in asdict(problem).values()]):
            raise ValueError(
                MethodsContext.messages['form']['output']['function']['initial-conditions']['options']
            )
        self.problem = problem

        combo_box_items = MethodsContext.messages['combo-box']['methods']
        if len(combo_box_items) != 3:
            raise ValueError(
                MethodsContext.messages['form']['output']['function']['initial-conditions']['methods']
            )

        self.methods_map: dict[str, Callable] = dict(zip(combo_box_items, MethodsContext.methods_impl))

    def func(self, x):
        return float(self.problem.func.evalf(15, subs={self.problem.var: x}))

    def is_function_acceptable(self):
        """
        Мягкая проверка для метода Пауэлла (не требует производных).
        Проверяет только возможность вычисления функции в нескольких точках.
        """
        try:
            # Пробуем вычислить функцию в нескольких тестовых точках
            test_points = [-2.0, -1.0, 0.0, 1.0, 2.0]
            for point in test_points:
                try:
                    val = self.func(point)
                    if not math.isfinite(val):
                        return False
                except (ValueError, TypeError, ZeroDivisionError):
                    return False
            return True
        except:
            return False

    def is_function_acceptable_with_derivatives(self):
        """
        Мягкая проверка для методов, требующих производные (Дэвидон и первый приемлемый).
        Проверяет только возможность вычисления первой производной в нескольких точках.
        Не использует строгую проверку continuous_domain, которая может быть слишком строгой.
        """
        try:
            # Проверяем, что первая производная может быть вычислена
            f_prime = smp.diff(self.problem.func, self.problem.var)
            
            # Пробуем вычислить производную в нескольких тестовых точках
            # Используем точки вокруг начальной точки и несколько стандартных точек
            test_points = [-2.0, -1.0, 0.0, 1.0, 2.0]
            if self.problem.initial_point is not None:
                # Добавляем точки вокруг начальной точки
                initial = self.problem.initial_point
                test_points.extend([initial - 1.0, initial, initial + 1.0])
            
            # Убираем дубликаты и сортируем
            test_points = sorted(set(test_points))
            
            for point in test_points:
                try:
                    # Проверяем, что производная вычисляется и дает конечное значение
                    prime_val = float(f_prime.evalf(subs={self.problem.var: point}))
                    # Проверяем на NaN и бесконечность
                    if not math.isfinite(prime_val):
                        return False
                except (ValueError, TypeError, ZeroDivisionError, AttributeError):
                    return False
            return True
        except Exception:
            # Если не удалось вычислить производную вообще, функция не подходит
            return False

    def minimize(self, current_method) -> OptimizeResult:

        MethodsContext.logger.info('current_method %s', current_method)
        report = []
        
        # Для методов, требующих производные (Дэвидон и первый приемлемый), используем проверку с производными
        if current_method == "Метод кубической интерполяции Дэвидона" or current_method == "Метод первого допустимого значения":
            if not self.is_function_acceptable_with_derivatives():
                raise ValueError(
                    MethodsContext.messages['form']['output']['function']['not-acceptable']
                )
        else:
            # Для метода Пауэлла используем простую проверку (не требует производных)
            if not self.is_function_acceptable():
                raise ValueError(
                    MethodsContext.messages['form']['output']['function']['not-acceptable']
                )
        
        minimize_result = self.methods_map[current_method](
            fun=self.func,
            initial_point=self.problem.initial_point,

            tol=self.problem.tol,
            tol_f=self.problem.tol_f,

            stepsize=self.problem.step_size,
            maxiter=self.problem.max_iteration_count,

            callback=lambda k, x_k, f_k: report_callback(report, k, x_k, f_k),
            var=self.problem.var,
            func_sympy=self.problem.func
        )

        # Добавляем отчет в результат
        minimize_result.report = report
        
        MethodsContext.logger.info('Минимизация целевой ф-ции успешно завершена, см.:\n%s', minimize_result)
        return minimize_result
