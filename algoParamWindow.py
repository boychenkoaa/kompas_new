#algo_window
from tkinter import Tk, Toplevel, Button, Label, Frame, StringVar, Entry
from idlelib.tooltip import Hovertip
from algo_specification import AlgoArgument, AlgoSpecification

FRAME_TITLE = "Параметры алгоритма"
BTN_OK_CAPTION = "Применить"
DEFAULT_ENTRY_WIDTH = 10

class AlgoInputFrame(Frame):
    def __init__(self, parent: Tk, spec: AlgoSpecification, ok_command: callable):
        super().__init__(parent=parent)
        
        lbl =  Label(parent=self, text=spec.name)
        lbl.grid(column = 0, row=0, sticky='nsew', ipadx=5)        
        self._last_row = 1
        self._textvars = {}
        for arg in spec:
            self._textvars[arg.name] = StringVar()
        
        self._ok_command = ok_command
        self._from_spec(spec)
       
    def _add_line(self, new_argument: AlgoArgument):
        # метка слева
        lbl_left =  Label(parent=self, text=new_argument.name)
        lbl_left.grid(column = 0, row=self._last_row, sticky='nsew', ipadx=5)
        myTip = Hovertip(lbl_left,new_argument.description)
        
        # подсказка
        txt_entry = Entry(parent=self, DEFAULT_ENTRY_WIDTH=10, textvariable=self._textvars[new_argument.name])
        txt_entry.grid(column=1, ipadx=5, row=self._last_row)
        
        # метка справа - ед. измерения
        lbl_right =  Label(parent=self, text=new_argument.units)
        lbl_right.grid(column = 2, row=self._last_row, sticky='nsew', ipadx=5)        
        self._last_row += 1
    
    def _from_spec(self, spec: AlgoSpecification):
        for arg in spec:
            self._add_line(arg)
        
        btn = Button(parent=self, text=BTN_OK_CAPTION, command = self._do)
        btn.grid(column=0, row=self._last_row, ipadx=5, sticky='nsew', columnspan = 3)         
    
    def _do(self):
        self._ok_command()