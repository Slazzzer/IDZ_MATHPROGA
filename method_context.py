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
from sympy.calculus.util import continuous_domain, function_range, minimum
from sympy import solve_univariate_inequality, S, Interval, EmptySet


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
        Проверяет, подходит ли функция для минимизации методами точечного оценивания.

        Выполняет проверку на непрерывность ф-ции, а также ее первой и второй производных

        :return: True, если функция подходит, иначе False
        """
        try:
            # Определяем область определения функции
            domain = continuous_domain(self.problem.func, self.problem.var, smp.S.Reals)

            # Проверяем, что функция непрерывна
            if domain != smp.S.Reals:
                return False

            # Проверяем, что первая производная непрерывна
            f_prime = smp.diff(self.problem.func, self.problem.var)
            prime_domain = continuous_domain(f_prime, self.problem.var, domain)
            if prime_domain != domain:
                return False

            # Проверяем, что вторая производная непрерывна
            f_second = smp.diff(f_prime, self.problem.var)
            second_domain = continuous_domain(f_second, self.problem.var, domain)
            if second_domain != domain:
                return False

            return True
        except:
            # Если произошла ошибка при проверке, считаем функцию неприемлемой
            return False

    def is_function_acceptable_for_davidon(self):
        """
        Более мягкая проверка для метода Дэвидона.
        Проверяет только возможность вычисления первой и второй производных в нескольких точках.
        Не использует строгую проверку continuous_domain, которая может быть слишком строгой.
        """
        try:
            # Проверяем, что первая производная вычисляется
            f_prime = smp.diff(self.problem.func, self.problem.var)
            # Проверяем, что вторая производная вычисляется
            f_second = smp.diff(f_prime, self.problem.var)
            
            # Пробуем вычислить производные в нескольких тестовых точках
            test_points = [-2.0, -1.0, 0.0, 1.0, 2.0]
            for point in test_points:
                try:
                    # Проверяем первую производную
                    prime_val = float(f_prime.evalf(subs={self.problem.var: point}))
                    if not smp.finite(prime_val) or smp.isnan(prime_val):
                        return False
                    
                    # Проверяем вторую производную
                    second_val = float(f_second.evalf(subs={self.problem.var: point}))
                    if not smp.finite(second_val) or smp.isnan(second_val):
                        return False
                except (ValueError, TypeError, ZeroDivisionError):
                    return False
            return True
        except:
            return False

    def is_function_acceptable_for_davidon(self):
        """
        Более мягкая проверка для метода Дэвидона.
        Проверяет только первую производную и возможность её вычисления.
        """
        try:
            # Проверяем, что первая производная вычисляется
            f_prime = smp.diff(self.problem.func, self.problem.var)
            # Пробуем вычислить производную в нескольких точках
            test_points = [-1.0, 0.0, 1.0]
            for point in test_points:
                try:
                    val = float(f_prime.evalf(subs={self.problem.var: point}))
                    if not smp.finite(val) or smp.isnan(val):
                        return False
                except:
                    return False
            return True
        except:
            return False

    def minimize(self, current_method) -> OptimizeResult:

        MethodsContext.logger.info('current_method %s', current_method)
        report = []
        
        # Для метода Дэвидона используем более мягкую проверку
        if current_method == "Метод кубической интерполяции Дэвидона":
            if not self.is_function_acceptable_for_davidon():
                raise ValueError(
                    MethodsContext.messages['form']['output']['function']['not-acceptable']
                )
        else:
            # Для остальных методов используем стандартную проверку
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
