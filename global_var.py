import os
from tkinter import *
from tkinter.messagebox import showerror, showinfo
import json
import tkinter.font as tkFont

def macro_slicing_names(name: str):
    return name + " плоскости", name + "Эскизы"


LWMS_ICO_FILENAME = os.path.dirname(os.path.abspath(__file__)) + "\\lwms_logo.ico"
DEFAULT_JOB_PROPS_FILENAME =  os.path.dirname(os.path.abspath(__file__)) + "\\job_default.json"
DEFAULT_PATH_PROPS_FILENAME =  os.path.dirname(os.path.abspath(__file__)) + "\\path_default.json"

window = Tk()
hint_font = tkFont.Font(slant="italic", size=10)

#  чтобы переменные не создавалисть в пустоту

ARC2 =  13027
LINESEGMENT2 = 13025
CONTOUR2 = 13072
PLINE2 = 13085

MERGE_POINT_CONSTRAINT_TYPE = 11

# объекты-одиночки
str_hstart = StringVar()
str_hmain = StringVar()
str_n = StringVar()
str_n.set("1")
str_name = StringVar()
str_name.set("Слайс")
current_part3d_name = StringVar()
current_part3d_name.set("Отсутствует")
str_snake_angle_deg =  StringVar()
str_snake_angle_deg.set("0")
str_snake_step = StringVar()
str_snake_step.set(10)
str_Npath = StringVar()
str_Npath.set("0")
str_job_name =  StringVar()
str_job_name.set("NC")

str_v = StringVar()
str_o = StringVar()
str_a = StringVar()
str_t = StringVar()
str_p1 = StringVar()
str_p2 = StringVar()
str_arcon = StringVar()
str_arcof = StringVar()

str_v_down = StringVar()
str_v_free = StringVar()
str_accuracy = StringVar()
str_h_safe = StringVar()
str_end = StringVar()
str_z_prefix = StringVar()

ARROW_STYLE_FILENAME = os.path.dirname(os.path.abspath(__file__)) + "\\arrow.lcs"
ARROW5_ID = 32805
ARROW1_ID = 32801

MOVL = 0
MOVC1 = 1
MOVC2 = 2

current_job = []
default_job_props = {}
default_path_props = {}
# прочитать из файла при загрузке default_job_props
try:
    f = open(DEFAULT_JOB_PROPS_FILENAME)
    default_job_props = json.load(f)
    f.close()
except:
    showerror(title="Ошибка", message="Некорректный или отсутствующий файл параметров УП")
try:
    f = open(DEFAULT_PATH_PROPS_FILENAME)
    default_path_props = json.load(f)
    f.close()
except:
    showerror(title="Ошибка", message="Некорректный или отсутствующий файл параметров траектории")    



