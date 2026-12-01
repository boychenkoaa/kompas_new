import imgui
import glfw
from OpenGL.GL import *
from typing import Dict
from gui_base import *
from gui_commands import *
from global_var import * 
from gui_config import TAB_CONFIGS, TabConfig
from gui_widgets import WidgetFactory

class WAAMGUI:
    def __init__(self):
        self.widget_factory = WidgetFactory()
        self._setup_window()
        self._validate_defaults()
        
    def _setup_window(self):
        """Initialize the main window and its components"""
        if not glfw.init():
            raise Exception("Failed to initialize GLFW")
            
        self.window = glfw.create_window(800, 600, "WAAM", None, None)
        if not self.window:
            glfw.terminate()
            raise Exception("Failed to create GLFW window")
            
        glfw.make_context_current(self.window)
        imgui.create_context()
        
    def _validate_defaults(self):
        """Validate default settings"""
        if not validate_dict(default_job_props, job_own_keys):
            showerror(title="Ошибка", message="Не задан один или несколько параметров УП по умолчанию")  
        if not validate_dict(default_path_props, path_keysW):
            showerror(title="Ошибка", message="Не задан один или несколько параметров траектории по умолчанию")
            
    def _render_tab(self, config: TabConfig):
        """Render a single tab based on its configuration"""
        if imgui.begin_tab_item(config['title'])[0]:
            # Add widgets
            for widget in config['widgets']:
                self.widget_factory.create_widget(widget)
                
            # Add button groups
            for button_group in config['button_groups']:
                self.widget_factory._add_buttons_line(button_group)
                
            imgui.end_tab_item()
            
    def run(self):
        """Main application loop"""
        while not glfw.window_should_close(self.window):
            glfw.poll_events()
            
            imgui.new_frame()
            
            # Main window
            imgui.begin("WAAM", True)
            
            # Tab bar
            if imgui.begin_tab_bar("TabBar"):
                for tab_config in TAB_CONFIGS:
                    self._render_tab(tab_config)
                imgui.end_tab_bar()
                
            imgui.end()
            
            # Rendering
            imgui.render()
            glClear(GL_COLOR_BUFFER_BIT)
            imgui.render_platform_windows()
            glfw.swap_buffers(self.window)
            
        imgui.destroy_context()
        glfw.terminate()

# Create and run the application
try:
    app = WAAMGUI()
    app.run()
except Exception as e:
    showerror(title="Критическая ошибка", message=f"Не удалось запустить приложение: {str(e)}")
