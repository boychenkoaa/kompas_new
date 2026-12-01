import tkinter as tk
from tkinter import ttk, messagebox
from typing import Any, Dict, Type, Optional, List, Union, get_type_hints, get_origin, get_args, Callable
from pydantic import BaseModel, Field, field_validator
import inspect
import datetime
from enum import Enum 
from base import cond

class WidgetFactory:
    """Фабричный класс для создания виджетов Tkinter на основе типов полей."""
    
    def __init__(self, parent_frame: ttk.Frame):
        """Инициализация фабрики виджетов.
        
        Аргументы:
            parent_frame: Родительский фрейм, где будут размещены виджеты
        """
        self.parent_frame = parent_frame
    
    def create_widget(self, name: str, field_type: Any, default_value: Any) -> tk.Widget:
        """Создание соответствующего виджета на основе типа поля."""
        origin = get_origin(field_type)
        args = get_args(field_type)
        
        # Обработка опциональных типов
        if origin is Union and type(None) in args:
            # Получаем фактический тип (исключая None)
            actual_type = next(arg for arg in args if arg is not type(None))
            return self.create_widget(name, actual_type, default_value)
        
        # Обработка типов Enum
        if inspect.isclass(field_type) and issubclass(field_type, Enum):
            return self.create_enum_widget(field_type, default_value)
        
        # Обработка типов списков
        if origin is list or field_type == list:
            return self.create_list_widget(default_value)
        
        # Обработка базовых типов
        create_func = cond(
            [
                (field_type is bool, self.create_bool_widget),
                (field_type is int, self.create_int_widget),
                (field_type is float, self.create_float_widget),
                (field_type is str, self.create_str_widget),
                (field_type is datetime.datetime, self.create_datetime_widget),
                (field_type is list, self.create_list_widget),
            ], 
            self.create_default_widget
        )

        
        # По умолчанию используем простой виджет ввода, если нет специального обработчика
        return create_func(default_value)
    
    def create_bool_widget(self, default_value: bool) -> tk.Widget:
        """Создание виджета для логических значений."""
        var = tk.BooleanVar(value=default_value)
        widget = ttk.Checkbutton(self.parent_frame, variable=var)
        widget.var = var
        return widget
    
    def create_int_widget(self, default_value: int) -> tk.Widget:
        """Создание виджета для целочисленных значений."""
        var = tk.StringVar(value=str(default_value))
        widget = ttk.Spinbox(self.parent_frame, from_=-1000, to=1000, textvariable=var)
        widget.var = var
        return widget
    
    def create_float_widget(self, default_value: float) -> tk.Widget:
        """Создание виджета для значений с плавающей точкой."""
        var = tk.StringVar(value=str(default_value))
        widget = ttk.Spinbox(self.parent_frame, from_=-1000.0, to=1000.0, increment=0.1, textvariable=var)
        widget.var = var
        return widget
    
    def create_str_widget(self, default_value: str) -> tk.Widget:
        """Создание виджета для строковых значений."""
        var = tk.StringVar(value=default_value)
        widget = ttk.Entry(self.parent_frame, textvariable=var)
        widget.var = var
        return widget
    
    def create_list_widget(self, default_value: list) -> tk.Widget:
        """Создание виджета для списочных значений."""
        widget = tk.Text(self.parent_frame, height=5, width=30)
        if default_value:
            if isinstance(default_value, list):
                widget.insert("1.0", "\n".join(str(item) for item in default_value))
            else:
                widget.insert("1.0", str(default_value))
        return widget
    
    def create_datetime_widget(self, default_value: Any) -> tk.Widget:
        """Создание виджета для значений даты и времени."""
        var = tk.StringVar(value=str(default_value))
        widget = ttk.Entry(self.parent_frame, textvariable=var)
        widget.var = var
        return widget
    
    def create_enum_widget(self, field_type: Enum, default_value: Any) -> tk.Widget:
        """Создание виджета для значений перечисления."""
        # Создаем выпадающий список для значений перечисления
        values = [item.value for item in field_type]
        var = tk.StringVar(value=str(default_value.value) if isinstance(default_value, Enum) else str(default_value))
        widget = ttk.Combobox(self.parent_frame, textvariable=var, values=values, state="readonly")
        widget.var = var
        # Сохраняем класс перечисления для последущего преобразования
        widget.enum_class = field_type
        return widget
    
    def create_default_widget(self, default_value: Any) -> tk.Widget:
        """Создание виджета по умолчанию для неизвестных типов."""
        var = tk.StringVar(value=str(default_value))
        widget = ttk.Entry(self.parent_frame, textvariable=var)
        widget.var = var
        return widget


class TkinterFormGenerator:
    """Генерация форм Tkinter из классов Pydantic BaseModel."""
    
    def __init__(self, root: tk.Tk = None, title: str = "Form"):
        """Инициализация генератора форм.
        
        Аргументы:
            root: Опциональное корневое окно Tkinter. Если None, будет создано новое.
            title: Заголовок окна для формы.
        """
        self.root = root or tk.Tk()
        self.root.title(title)
        self.frame = ttk.Frame(self.root, padding="10")
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        self.widgets = {}
        self.current_row = 0
        
        # Создаем фабрику виджетов
        self.widget_factory = WidgetFactory(self.frame)
    
    def generate_form(self, model_class: Type[BaseModel]) -> Dict[str, Any]:
        """Генерация формы из класса модели Pydantic.
        
        Аргументы:
            model_class: Класс Pydantic BaseModel
            
        Возвращает:
            Словарь имен полей и соответствующих объектов виджетов
        """
        # Получаем информацию о полях из модели
        fields = model_class.model_fields
        
        # Создаем виджеты для каждого поля
        for name, field in fields.items():
            self._create_field_widget(name, field)
        
        # Добавляем кнопку отправки
        submit_btn = ttk.Button(self.frame, text="Submit", command=lambda: self._on_submit(model_class))
        submit_btn.grid(row=self.current_row, column=0, columnspan=2, pady=10)
        self.current_row += 1
        
        return self.widgets
    
    def _create_field_widget(self, name: str, field) -> None:
        """Создание соответствующего виджета для поля."""
        # Получаем свойства поля
        field_type = field.annotation
        field_default = field.default if field.default is not None else ""
        field_title = field.title or name.replace("_", " ").title()
        field_description = field.description
        
        # Создаем метку
        label = ttk.Label(self.frame, text=f"{field_title}:")
        label.grid(row=self.current_row, column=0, sticky=tk.W, pady=5)
        
        # Создаем всплывающую подсказку, если есть описание
        if field_description:
            self._create_tooltip(label, field_description)
        
        # Создаем соответствующий виджет на основе типа поля, используя фабрику виджетов
        widget = self.widget_factory.create_widget(name, field_type, field_default)
        widget.grid(row=self.current_row, column=1, sticky=tk.EW, pady=5)
        
        # Сохраняем ссылку на виджет
        self.widgets[name] = widget
        self.current_row += 1
    
    def _create_tooltip(self, widget, text):
        """Создание простой всплывающей подсказки для виджета."""
        def enter(event):
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            # Создаем окно верхнего уровня
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{x}+{y}")
            
            label = ttk.Label(self.tooltip, text=text, justify=tk.LEFT,
                             background="#ffffe0", relief=tk.SOLID, borderwidth=1)
            label.pack(ipadx=1)
        
        def leave(event):
            if hasattr(self, "tooltip"):
                self.tooltip.destroy()
        
        widget.bind("<Enter>", enter)
        widget.bind("<Leave>", leave)
    
    def _on_submit(self, model_class):
        """Обработка отправки формы и валидации."""
        try:
            # Собираем значения из виджетов
            data = {}
            for name, widget in self.widgets.items():
                if hasattr(widget, 'var'):  # Entry, Spinbox, Checkbutton, Combobox
                    value = widget.var.get()
                    # Преобразуем строковое значение в enum, если необходимо
                    if hasattr(widget, 'enum_class'):
                        # Находим элемент перечисления с соответствующим значением
                        for enum_member in widget.enum_class:
                            if str(enum_member.value) == value:
                                value = enum_member
                                break
                    data[name] = value
                elif isinstance(widget, tk.Text):  # Текстовый виджет для списков
                    text = widget.get("1.0", tk.END).strip()
                    if text:
                        data[name] = text.split("\n")  # Разделяем по строкам
                    else:
                        data[name] = []
            
            # Создаем и валидируем модель
            model_instance = model_class(**data)
            
            # Показываем сообщение об успехе
            messagebox.showinfo("Успех", "Данные формы корректны!")
            
            # Вы можете вернуть экземпляр модели или сделать с ним что-то здесь
            print(model_instance.model_dump_json(indent=2))
            
        except Exception as e:
            # Показываем ошибку валидации
            messagebox.showerror("Ошибка валидации", str(e))


# Пример использования
def create_form_for_model(model_class: Type[BaseModel], title: str = "Form"):
    """Создание и запуск формы для модели Pydantic."""
    root = tk.Tk()
    app = TkinterFormGenerator(root, title)
    ans = app.generate_form(model_class)
    print(ans)
    root.mainloop()
    

# Пример модели и создания формы
if __name__ == "__main__":
    # Пример перечисления для демонстрации
    class UserRole(str, Enum):
        ADMIN = "admin"
        USER = "user"
        GUEST = "guest"
    
    # Пример модели
    class UserSettings(BaseModel):
        username: str = Field(default = "Alex", title="Имя пользователя", description="Ваше логин-имя пользователя")
        email: str = Field(default = "example.com",  title="Адрес электронной почты")
        age: int = Field(18, title="Возраст", description="Должен быть не менее 18")
        is_active: bool = Field(True, title="Активный аккаунт")
        interests: List[float] = Field([], title="Интересы", description="По одному на строку")
        role: UserRole = Field(default=UserRole.USER, title="Роль пользователя", description="Выберите роль пользователя")
        
        @field_validator('age')
        def age_must_be_reasonable(cls, v):
            if v < 18:
                raise ValueError('Должно быть не менее 18')
            if v > 120:
                raise ValueError('Должен быть разумный возраст')
            return v
    
    # Создаем и показываем форму
    create_form_for_model(UserSettings, "Настройки пользователя")