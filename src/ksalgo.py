from kompas_base import *
from global_var import *
from typing import List, Optional, Any
from abc import ABC, abstractmethod
from doc3d import KompasManipulator3D, SketchContext
from precondition import Precondition

class KSAlgo(ABC, Precondition):
    """
    Абстрактный базовый класс для алгоритмов Kompas.
    Метод do() должен быть реализован в классе-наследнике.
    """
    
    def __init__(self, app: KompasApp):
        """Кушает приложение как аргумент."""
        self._manipulator = KompasManipulator3D(app)
    
    @abstractmethod
    def do(self) -> bool:
        """
        Переопределяется в классе-наследнике.
        """
        pass

class KSSlicer(KSAlgo):
    """
    Алгоритм слайсинга
    """
    
    def __init__(self, app: KompasApp, z_list: List[float] = [], name: str = ""):
        """Кушает приложение как аргумент. Из своего высоты и имя семейства слайсов"""
        super().__init__(app)
        self._z_list = z_list
        self._name = name
    
    def create_slice_planes(self, z_offset_list: List[float], name_base: str) -> List[Any]:
        """Команда: Создание списка плоскостей разрезания с указанными смещениями по Z."""
        return [self._manipulator.add_plane_z_offset(self._manipulator.active_xy_plane, 
                                         plane_name=self._manipulator._plane_name(name_base, z), 
                                         z_offset=z) for z in z_offset_list]
    
    def _slice_name(self, base_name: str, slice_num: int, z: float) -> str:
        """Запрос: Генерация имени для разреза."""
        return f"{base_name}_{slice_num:d}_{z:.2f}"

    def add_ic_to_sketch(self, sketch: Any, ic: Any) -> List[Any]:
        """Команда: Преобразовать кривые пересечения в элементы чертежа."""
        edges = sum([to_tuple(ic.Edges(i)) for i in range(ic.EdgesArraysCount)], start=())
        with SketchContext(sketch):
            return [sketch.AddProjectionOf(edge.MathCurve) for edge in edges]

    @property
    def body_for_slicing(self) -> Optional[Any]:
        """Запрос: Получить тело для операции слайсинга."""
        all_bodies = to_tuple(self._manipulator.api7.IFeature7(self._manipulator.toppart7).ResultBodies)
        if len(all_bodies) == 1:
            return all_bodies[0]
        
        # если выделенное тело только одно, то берем его
        sb = self._manipulator.selected_bodies
        if len(sb) == 1:
            return sb[0]
        return None

    @property
    def faces_for_slicing(self) -> Optional[Any]:
        """Запрос: Получить грани для операции слайсинга."""
        body = self.body_for_slicing
        if body is None:
            return None
        return self._manipulator.faces_of_body(body)
    
    def do(self) -> bool:
        """
        Выполняет операцию слайсинга.
        Возвращает True если успешно, False иначе.
        """
        self.pre_check(self._z_list != [] and self._name != "")
            
        planes_list = self.create_slice_planes(self._z_list, self._name)
        faces = self.faces_for_slicing
        self.pre_check(faces is not None)
            
        sic_tuple_list = [self._manipulator.add_sic(plane, self.faces_for_slicing) for plane in planes_list]
        sic_list = [t[0] for t in sic_tuple_list]
        sk_list = []
        
        for i in range(len(sic_list)):
            sketch = self._manipulator.add_sketch(planes_list[i], self._slice_name(self._name, i, self._z_list[i]))
            sic = sic_list[i]
            with SketchContext(sketch):
                self._manipulator.add_arrows_to_sketch(sketch)
                self.add_ic_to_sketch(sketch, sic)
            
            sketch.DeleteWrongProjection()
            self._manipulator.api7.IFeature7(sic).Delete()
            sk_list.append(sketch)
            
        self._manipulator.add_macroobject(f"{self._name} плоскости", planes_list)
        self._manipulator.add_macroobject(f"{self._name} эксизы", sk_list)