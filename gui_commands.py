from kompas_base import *
from math import pi
from doc2d import *
from doc3d import *
from global_var import *
from postrpoc1 import *
from tkinter.filedialog import asksaveasfilename, askopenfilename

kapp = KompasApp()
manipulator2d = KompasManipulator2D(kapp)
manipulator3d = KompasManipulator3D(kapp)

def cmd_slice():
    try:
        if not cmd_reset():
            return 
        name = str_name.get()
        if manipulator3d.model_container.MacroObjects3D.MacroObject3D(macro_slicing_names(name)[0]) != None:
            showerror(title="Ошибка", message="Семейтво слайсов с таким названием уже есть")
            return
        
        nlayers = int(str_n.get())
        z_start_list = list(map(float, str_hstart.get().replace(" ", "").split(",")))
        if len(z_start_list) == 0:
            z_start_list = [0]
        h_main = float(str_hmain.get())
        z_list = z_start_list + [z_start_list[-1] + h_main * i for i in range(1, nlayers+1)] 
        
        body = manipulator3d.body_for_slicing
        if body == None:
            showinfo(title="Сообщение", message="Для многотельной детали нужно выделить ровно одно тело для слайсинга")
            return         
        is_success = manipulator3d.slice1(z_list, name)
        if is_success:
            showinfo(title="Сообщение", message="Слайсинг завершен успешно")
        else:
            showerror(title="Ошибка", message="Слайсинг завершен с ошибкой")
    except ValueError:
        showerror(title="Ошибка", message="Неверные числовые значения")
        
def cmd_repair_slice():
    if kapp.active_doc_dim != 2:
        showerror(title="Ошибка", message="Активный документ должен быть двумерным")
        return     
    manipulator2d.repair_slice_simple()
    
def cmd_reset():
    if kapp.active_doc_dim != 3:
        showerror(title="Ошибка", message="Активный документ должен быть трехмерным")
        return False     
    manipulator2d.update_parentdoc3d()
    current_part3d_name.set(manipulator2d.parent_doc3d.Name)
    return True
        
def cmd_export():
    filename = asksaveasfilename(defaultextension = "as", filetypes =[("AS files", "*.as"), ("TXT files", "*.txt")])
    if filename != "":
        f = open(filename,"w")
        as_prog_txt = make_nc()
        f.write(as_prog_txt)
        f.close()
    cmd_clean()

def is_all_json(path: SketchPath2d):
    for i in range(len(path.hyper_strings)):
        if not is_json(path.hyper_strings[i]) or not is_json(path.layer_strings[i]):
            showerror(title="Ошибка ввода", message="Некорректная json-строка в элементе "+str(i))
            return False
    return True

def cmd_append_to_buffer():
    if kapp.active_doc_dim != 2:
        showerror(title="Ошибка", message="Активный документ должен быть двумерным")
        return
    sel =  manipulator2d.selection2d()
    if sel == None or len(sel) != 1:
        showerror(title="Ошибка ввода", message="Должен быть выделен ровно один объект")
        return
    sel_0 = sel[0]
    try:
        new_sketch_path2d = manipulator2d.dr_object_to_SketchPath2D(sel_0)
    except: 
        showerror(title="Ошибка конвертации", message="Недопустимая геометрия")
        return
        
    if new_sketch_path2d == None:
        showerror(title="Ошибка ввода", message="Недопустимая геометрия")
        return
    
    if is_all_json(new_sketch_path2d):
        current_job.append(new_sketch_path2d)
        str_Npath.set(str(len(current_job)))
    else:
        showerror(title="Внутренняя ошибка", message="Невозможно распознать параметры траекторий")
 
 
def cmd_clean_pathprop ():
    for strvvar in [str_v, str_o, str_a, str_t, str_p1, str_p2 , str_arcon, str_arcof]:
        strvvar.set("")
    
def cmd_clean():
    current_job.clear()
    str_Npath.set(str(len(current_job)))
    
def cmd_pop():
    if len(current_job) > 0:
        current_job.pop()
    str_Npath.set(str(len(current_job)))

def dict_from_nonempty_val(keys, str_values: list[str]) -> bool:
    return dict( filter(lambda kv: kv[1] != "", zip(keys, str_values)))

def dict_from_strvar_list(keys, strvar_list: list[StringVar]):
    return dict_from_nonempty_val(keys, [str_var.get() for str_var in strvar_list])

def cmd_send_pathprop():
    sel = manipulator2d.selection2d()
    if sel == None or len(sel) == 0:
        showerror(title="Ошибка ввода", message="Объекты не выделены")
        return
    h_str =  json.dumps(dict_from_strvar_list(path_keysW, [str_v, str_arcon, str_arcof, str_o, str_a, str_t, str_p1, str_p2]))
    # от строки обрезаем скобки
    manipulator2d.insert_hyperlink(sel, h_str[1:len(h_str)-1])
    
def cmd_restore_pathprop():
    str_v.set(tostr(default_path_props["v"]))
    str_arcon.set(tostr(default_path_props["arcon"]))
    str_arcof.set(tostr(default_path_props["arcof"]))
    str_o.set(tostr(default_path_props["o"]))
    str_a.set(tostr(default_path_props["a"]))
    str_t.set(tostr(default_path_props["t"]))
    str_p1.set(tostr(default_path_props["p1"]))
    str_p2.set(tostr(default_path_props["p2"]))

#path_keysW = ("v", "arcon", "arcof", "o", "a", "t", "p1", "p2")
def cmd_set_pathprop():
    new_pp = dict_from_strvar_list(path_keysW, [str_v, str_arcon, str_arcof, str_o, str_a, str_t, str_p1, str_p2])
    if validate_dict(new_pp, path_keysW):
        default_path_props.update(new_pp)
    cmd_restore_pathprop()   

def cmd_restore_jobprop():
    str_v_down.set(tostr(default_job_props["v_down"]))
    str_v_free.set (tostr(default_job_props["v_free"]))
    str_accuracy.set (tostr(default_job_props["accuracy"]))
    str_h_safe.set(tostr(default_job_props["h_safe"]))
    str_end.set(tostr(default_job_props["end"]))
    str_z_prefix.set(tostr(default_job_props["z_prefix"]))

def cmd_set_jobprop():
    new_jp = dict_from_strvar_list(job_own_keys, [str_v_down, str_h_safe, str_v_free, str_accuracy, str_z_prefix, str_end])
    # часть ключей обязательные, вместо остальных ставим ""
    if validate_dict(new_jp, job_own_main_keys):
        for key in job_own_keys:
            if new_jp.get(key) == None:
                new_jp[key] = ""
        default_job_props.update(new_jp)
    cmd_restore_jobprop()   
 
# TODO  изменено  
def cmd_add_snake():
    sel = manipulator2d.selection2d(None)
    if sel == None:
        showerror(title="Ошибка ввода", message="Нужен ровно один или несколько контуров, образующих полигон")
        return
    
    try:
        angle = float(str_snake_angle_deg.get())
        step = float(str_snake_step.get())
        manipulator2d.insert_snake_of_dr_objects(list(sel), angle/180.0*pi, step, sag = 0.1)
    except:
        showerror(title="Ошибка ввода", message="Неверные числовые значения / ошибка геометрии")

def cmd_reverse():
    if manipulator2d.active_doc2d == None:
        showerror(title="Ошибка ввода", message="Пустое выделение")
        return
    
    results = manipulator2d.reverse_selection()
    failed_count = [result[0] for result in results].count(False)
    if failed_count > 0:
        showerror("Сообщение","{:d} из {:d} выделенных элементов не реверсированы".format(failed_count, len(results)))

def cmd_contour_to_autoline():
    sel = manipulator2d.selection2d([CONTOUR2])
    if len(sel) != 1:
        showerror(title="Ошибка ввода", message="Должен быть выделен ровно один контур")
        return
    is_ok, first = manipulator2d.dr_contourLA_to_autoline(sel[0])
    if not is_ok:
        showerror(title="Ошибка ", message="Одна или несколько связей не были созданы")
        

def cmd_show_contours_BE():
    if manipulator2d.active_doc2d == None:
        showerror("Нет активного 2D-документа")
    manipulator2d.update_BE_of_contours()
    
def cmd_remove_all_points():
    if manipulator2d.active_doc2d == None:
        showerror("Нет активного 2D-документа")
        return
    manipulator2d.delete_all_points()
    
