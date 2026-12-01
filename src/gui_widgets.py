import imgui
from typing import List, Tuple, Callable, Optional
from gui_config import WidgetConfig

class WidgetFactory:
    """Factory class for creating GUI widgets using Dear ImGui."""
    
    def __init__(self):
        self._current_row = 1
    
    def create_widget(self, widget: WidgetConfig) -> None:
        widget_type = widget['type']
        if widget_type == 'header':
            self._add_header_line(widget['text'])
        elif widget_type == 'entry':
            self._add_entry_line(widget['text'], widget.get('width', 30), widget.get('text2', ''))
        elif widget_type == 'button':
            self._add_button_line(widget['text'], widget['command'])
        elif widget_type == 'state':
            self._add_state_line(widget['text'], widget['state_var'])
    
    def _add_header_line(self, text: str) -> None:
        imgui.text(text)
        imgui.separator()
    
    def _add_entry_line(self, text: str, width: int, text2: str) -> None:
        imgui.text(text)
        imgui.same_line()
        changed, value = imgui.input_text("", "", width)
        if text2:
            imgui.same_line()
            imgui.text(text2)
    
    def _add_button_line(self, text: str, command: Callable) -> None:
        if imgui.button(text):
            command()
    
    def _add_state_line(self, text: str, state_var: str) -> None:
        imgui.text(text)
        imgui.same_line()
        imgui.text(state_var)
    
    def _add_buttons_line(self, button_group: List[Tuple[str, Callable]]) -> None:
        for text, command in button_group:
            if imgui.button(text):
                command()
            imgui.same_line()
        imgui.new_line()
    
    def reset_row(self) -> None:
        self._current_row = 1

    def set_cursor_color(self, color: tuple[float, float, float, float]):
        """
        Set the cursor color for ImGui widgets.
        Args:
            color: RGBA tuple with values between 0.0 and 1.0
        """
        imgui.push_style_color(imgui.COLOR_TEXT, *color)
        imgui.pop_style_color() 