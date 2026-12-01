from kompas_base import *
from global_var import * 
from collections import namedtuple
from functools import reduce
from base import fold
from typing import List, Tuple, Optional, Union, Any, TypeVar, Generic
from abc import ABC, abstractmethod
from base_types import Status

# Определения типов для отслеживания статуса
CommandStatus = namedtuple("CommandStatus", ["command_name", "is_ok"])
QueryStatus = namedtuple("QueryStatus", ["query_name", "is_ok"])

# Переменная типа для эскиза
class SketchContext():
    """
    Контекстный менеджер для обработки операций редактирования эскиза.
    Автоматически обрабатывает вызовы BeginEdit(), EndEdit() и Update().
    """
    
    def __init__(self, sketch: Any):
        """Инициализация контекстного менеджера объектом эскиза."""
        self.sketch = sketch
    
    def __enter__(self) -> Any:
        """Вход в контекст и начало редактирования эскиза."""
        self.sketch.BeginEdit()
        return self.sketch
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Выход из контекста, завершение редактирования эскиза и его обновление."""
        self.sketch.EndEdit()
        self.sketch.Update()

class NewMOContext():
    """
    Контекстный менеджер для обработки операций с объектами модели.
    Вызывает Update() при выходе.
    """
    
    def __init__(self, mo: Any):
        """Инициализация контекстного менеджера объектом модели."""
        self.mo = mo
    
    def __enter__(self) -> Any:
        """Вход в контекст и возврат объекта модели."""
        return self.mo
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Выход из контекста и обновление объекта модели."""
        self.mo.Update()

class KompasManipulator3D(KompasApp):
    """
    Класс для манипуляции 3D-документами в Компас.
    Предоставляет методы для разрезания, создания плоскостей и управления 3D-объектами.
    """
    
    def __init__(self):
        """Инициализация манипулятора."""
        super().__init__()
        self._status = Status.NIL
    
    # ===== ЗАПРОСЫ =====
    # Свойства для доступа к компонентам API Компас
    
    @property
    def toppart7(self):
        """Запрос: главной детали активного 3D-документа."""
        return self.active_doc3d.TopPart
    
    @property
    def aux_container(self):
        """Запрос: Получение контейнера вспомогательной геометрии."""
        return self.api7.IAuxiliaryGeomContainer(self.toppart7)
    
    @property
    def model_container(self):
        """Запрос: Получение контейнера модели."""
        return self.api7.IModelContainer(self.toppart7)
    
    @property
    def active_cs(self):
        """Запрос: Получение активной системы координат (локальной или мировой)."""
        return self.aux_container.LocalCoordinateSystems.Current
    
    @property
    def active_xy_plane(self):
        """Запрос: Получение активной плоскости XY."""
        parent = self.api7.ILocalCoordinateSystem(self.active_cs) \
            if self.active_cs.ModelObjectType == self.const3d.o3d_localCoordinateSystem else self.toppart7
        return self.api7.IPlane3D(parent.DefaultObject(self.const3d.o3d_planeXOY))
    
    # Запросы для выбора и управления телами
    def selection3d(self, types: List[int] = []) -> Tuple[Any, ...]:
        """Запрос: Получение выбранных 3D-объектов, опционально отфильтрованных по типу."""
        sel = to_tuple(self.active_doc3d.SelectionManager.SelectedObjects)
        return sel if len(types) == 0 else tuple(filter(lambda obj: obj.Type in types, sel))
    
    @property
    def selected_bodies(self) -> Tuple[Any, ...]:
        """Запрос: Получение выбранных тел (тип 11009)."""
        return self.selection3d([11009])
    
    def faces_of_body(self, ibody7: Any) -> Any:
        """Запрос: Получение граней тела."""
        return self.api7.IFeature7(ibody7).ModelObjects(self.const3d.o3d_face)
    
    # ===== КОМАНДЫ =====
    # Команды создания плоскостей и геометрии
    def _plane_name(self, name_base: str, z: float) -> str:
        """Команда: Генерация имени для плоскости с определенным смещением по Z."""
        return f"{name_base} | z = {z:.2f}"
    
    def add_plane_z_offset(self, base_plane: Any, plane_name: str, z_offset: float) -> Any:
        """Команда: Создание новой плоскости путем смещения от базовой плоскости."""
        new_plane = self.aux_container.Planes3D.Add(self.const3d.o3d_planeOffset)
        with NewMOContext(new_plane):
            op = self.api7.IPlane3DByOffset(new_plane)
            op.BasePlane, op.Direction, op.Offset, op.Name = base_plane, True, z_offset, plane_name
        return op
    
    def add_sic(self, surfaces_list1: List[Any], surfaces_list2: List[Any]) -> Tuple[Any, bool]:
        """Команда: Добавление кривой пересечения поверхностей"""
        new_curve = self.aux_container.SurfacesIntersectionCurves.Add()
        with NewMOContext(new_curve):
            new_curve.AddObjects(True, surfaces_list1)
            new_curve.AddObjects(False, surfaces_list2)
            is_ok = new_curve.Update()
        return new_curve, is_ok
    
    # Команды управления эскизами и объектами
    def add_sketch(self, base_plane: Any, name: str) -> Any:
        """Команда: Создание нового эскиза на базовой плоскости."""
        new_sketch = self.model_container.Sketchs.Add()
        with NewMOContext(new_sketch):
            new_sketch.Plane = base_plane
            new_sketch.Name = name
            new_sketch.CoordinateSystem = self.active_cs
            new_sketch.Angle = 0
        return new_sketch
    
    def add_arrows_to_sketch(self, sketch: Any) -> bool:
        """Команда: Добавление стилей стрелок к эскизу."""
        with SketchContext(sketch):
            styles_manager = self.api7.IStylesManager(self.api7.IKompasDocument(self.active_doc2d))
            curves_styles = styles_manager.CurvesStyles
            istyles = self.api7.IStyles(curves_styles)
            lib_filename = ARROW_STYLE_FILENAME
            arrow5_style = istyles.AddStyleFromLibrary(lib_filename, ARROW5_ID, True)
            arrow1_style = istyles.AddStyleFromLibrary(lib_filename, ARROW1_ID, True)
    
    # Команды видимости и управления объектами
    def hide_modelobject(self, modelobject: Any) -> None:
        """Команда: Скрытие объекта модели и его дочерних элементов, если это макрообъект."""
        if modelobject.Type == 11289:  # Макрообъект
            for obj in to_tuple(modelobject.Objects):
                self.hide_modelobject(obj)
        modelobject.Hidden = True
        modelobject.Update()
    
    def hide_selection(self) -> None:
        """Команда: Скрытие всех выбранных объектов."""
        for mo in self.selection3d():
            self.hide_modelobject(mo)
    
    def add_macroobject(self, name: str, objects_tuple: Tuple[Any, ...]) -> Any:
        """Команда: Создание нового макрообъекта, содержащего указанные объекты."""
        container = self.model_container.MacroObjects3D
        new_macro = container.Add()
        with NewMOContext(new_macro):
            new_macro.StaffVisible = True
            new_macro.DoubleClickEditable = False
            new_macro.Objects = objects_tuple
            new_macro.Name = name
        self.active_doc3d.RebuildDocument()
        return new_macro