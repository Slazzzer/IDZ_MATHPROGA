from dataclasses import dataclass
from typing import Optional
import sympy as smp


@dataclass
class Problem:
    """Класс для хранения параметров задачи оптимизации"""
    var: Optional[smp.Symbol] = None
    func: Optional[smp.Expr] = None
    tol: Optional[float] = None
    tol_f: Optional[float] = None
    max_iteration_count: Optional[int] = None
    initial_point: Optional[float] = None
    step_size: Optional[float] = None

