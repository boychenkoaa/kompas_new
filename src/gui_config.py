from typing import List, Tuple, Optional, Callable, TypedDict
import tkinter as tk
from gui_commands import *

class WidgetConfig(TypedDict):
    type: str
    text: str
    command: Optional[Callable]
    width: Optional[int]
    state_var: Optional[tk.Variable]
    text2: Optional[str]

class TabConfig(TypedDict):
    name: str
    title: str
    widgets: List[WidgetConfig]
    button_groups: List[List[Tuple[str, Callable]]]

# Global tab configurations
TAB_CONFIGS: List[TabConfig] = [
    {
        'name': 'testing',
        'title': 'TEST',
        'widgets': [
            {'type': 'header', 'text': 'Тестирование'},
            {'type': 'button', 'text': 'Сшить', 'command': cmd_polygonize_all}
        ],
        'button_groups': []
    },
    {
        'name': '3d',
        'title': '3D',
        'widgets': [
            {'type': 'header', 'text': 'Слайсер'},
            {'type': 'entry', 'text': 'Имя семейства слоев (уникальное)', 'width': 30, 'text2': ''},
            {'type': 'entry', 'text': 'Начальные высоты (через запятую), мм', 'width': 30},
            {'type': 'entry', 'text': 'Типовая высота', 'width': 30, 'text2': 'мм'},
            {'type': 'entry', 'text': 'Количество слоев', 'width': 30, 'text2': ''},
            {'type': 'header', 'text': 'Дождитесь сообщения о завершении'},
            {'type': 'button', 'text': 'Получить слайсы', 'command': cmd_slice}
        ],
        'button_groups': []
    },
    {
        'name': '2d',
        'title': '2D',
        'widgets': [
            {'type': 'header', 'text': 'Змейка (выделите объект)'},
            {'type': 'entry', 'text': 'Угол -90 ... 90', 'width': 30, 'text2': 'град'},
            {'type': 'entry', 'text': 'Шаг', 'width': 30, 'text2': 'мм'},
            {'type': 'button', 'text': 'Добавить змейку', 'command': cmd_add_snake},
            {'type': 'header', 'text': ' '},
            {'type': 'header', 'text': 'Лечение слоя (предварительно проверьте контура на \nзамкнутость средствами компаса и сохраните точки разрыва)'},
            {'type': 'button', 'text': 'Вылечить слой', 'command': cmd_repair_slice},
            {'type': 'header', 'text': ''},
            {'type': 'header', 'text': 'Контура'},
            {'type': 'header', 'text': 'Реверс (только для дуг, отрезков и контуров из отрезков и дуг)'},
            {'type': 'button', 'text': 'Реверс', 'command': cmd_reverse},
            {'type': 'header', 'text': 'Конвертация'},
            {'type': 'button', 'text': 'Контур -> Автолиния', 'command': cmd_contour_to_autoline},
            {'type': 'header', 'text': 'Маркеры'},
            {'type': 'button', 'text': 'Показать маркеры старт и стоп (у контуров)', 'command': cmd_show_contours_BE},
            {'type': 'button', 'text': 'Удалить маркеры старт и стоп (у контуров)', 'command': cmd_remove_all_points}
        ],
        'button_groups': []
    },
    {
        'name': 'job',
        'title': 'JOB',
        'widgets': [
            {'type': 'header', 'text': 'Параметры УП'},
            {'type': 'header', 'text': 'Обязательные поля (пустые не допускаются)'},
            {'type': 'entry', 'text': 'Скорость подхода к первой точке', 'width': 30, 'text2': 'v_down'},
            {'type': 'entry', 'text': 'Скорость свободного перемещения', 'width': 30, 'text2': 'v_free    '},
            {'type': 'entry', 'text': 'Радиус скругления углов, мм', 'width': 30, 'text2': 'accuracy'},
            {'type': 'entry', 'text': 'Высота безопасного отвода', 'width': 30, 'text2': 'h_safe'},
            {'type': 'header', 'text': 'Необязательные поля (допускаются пустые)'},
            {'type': 'entry', 'text': 'Текст перед координатой z точки*', 'width': 30, 'text2': 'z_prefix'},
            {'type': 'entry', 'text': 'Команды в конце файла**', 'width': 30, 'text2': 'end'},
            {'type': 'header', 'text': '* - Используется для повторяющегося слоя, в котором меняется только высота'},
            {'type': 'header', 'text': '** - Для разделения команд используйте разделитель \\n, например: Команда1\\nКоманда2'}
        ],
        'button_groups': [
            [('Восстановить', cmd_restore_jobprop), ('Сохранить', cmd_set_jobprop)]
        ]
    },
    {
        'name': 'path',
        'title': 'PATH',
        'widgets': [
            {'type': 'header', 'text': 'Параметры траектории'},
            {'type': 'header', 'text': 'Пустые поля игнорируются при задании и не допускаются при сохранении'},
            {'type': 'entry', 'text': 'Скорость', 'width': 30, 'text2': 'v'},
            {'type': 'entry', 'text': 'Номер сварочной программы', 'width': 30, 'text2': 'arcon'},
            {'type': 'entry', 'text': 'Команды после arcof (*)', 'width': 30, 'text2': 'arcof'},
            {'type': 'header', 'text': 'Углы наклона горелки (углы Эйлера ZYZ)'},
            {'type': 'entry', 'text': 'Угол O', 'width': 30, 'text2': 'o'},
            {'type': 'entry', 'text': 'Угол A', 'width': 30, 'text2': 'a'},
            {'type': 'entry', 'text': 'Угол T', 'width': 30, 'text2': 't'},
            {'type': 'header', 'text': 'Углы поворота осей позиционера**'},
            {'type': 'entry', 'text': 'Первая ось**', 'width': 30, 'text2': 'p1'},
            {'type': 'entry', 'text': 'Вторая ось**', 'width': 30, 'text2': 'p2'},
            {'type': 'header', 'text': '* - Для разделения команд используйте разделитель \\n, например: Команда1\\nКоманда2'},
            {'type': 'header', 'text': '** - Только для опытных пользователей'}
        ],
        'button_groups': [
            [
                ('Задать выделенному**', cmd_send_pathprop),
                ('Очистить', cmd_clean_pathprop),
                ('Восстановить', cmd_restore_pathprop),
                ('Сохранить', cmd_set_pathprop)
            ]
        ]
    },
    {
        'name': 'buffer',
        'title': 'BUF',
        'widgets': [
            {'type': 'header', 'text': 'Привязка к детали'},
            {'type': 'header', 'text': 'Если деталь не указана, то добавление работает некорректно'},
            {'type': 'state', 'text': 'Текущая деталь', 'state_var': current_part3d_name},
            {'type': 'button', 'text': 'Запомнить деталь', 'command': cmd_reset},
            {'type': 'header', 'text': ' '},
            {'type': 'entry', 'text': 'Название УП', 'width': 30},
            {'type': 'header', 'text': ' '},
            {'type': 'header', 'text': 'Можно добавлять только отрезки, автолинии и контура из отрезков и дуг'},
            {'type': 'header', 'text': 'При добавлении автолинии нужно выделить только первый ее элемент'},
            {'type': 'header', 'text': ' '},
            {'type': 'state', 'text': 'Всего траекторий', 'state_var': str_Npath},
            {'type': 'header', 'text': ' '},
            {'type': 'entry', 'text': 'Экспорт УП', 'width': 30},
            {'type': 'button', 'text': 'Экспортировать УП', 'command': cmd_export}
        ],
        'button_groups': [
            [
                ('Добавить', cmd_append_to_buffer),
                ('Очистить', cmd_clean),
                ('Удалить последнюю', cmd_pop),
                ('Подробнее', lambda: True)
            ]
        ]
    }
] 