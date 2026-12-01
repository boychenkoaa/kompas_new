# -*- coding: utf-8 -*-
#|proj

import pythoncom
from win32com.client import Dispatch, gencache
import os
from geom2d import *
#import LDefin2D
#import MiscellaneousHelpers as MH

from tkinter import *
from tkinter.messagebox import showerror, showinfo


#  Подключим константы API Компас
kompas6_constants = gencache.EnsureModule("{75C9F5D0-B5B8-4526-8681-9903C567D2ED}", 0, 1, 0).constants
kompas6_constants_3d = gencache.EnsureModule("{2CAF168C-7961-4B90-9DA2-701419BEEFE3}", 0, 1, 0).constants
const3d = kompas6_constants_3d

#  Подключим описание интерфейсов API5
kompas6_api5_module = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
kompas_object = kompas6_api5_module.KompasObject(Dispatch("Kompas.Application.5")._oleobj_.QueryInterface(kompas6_api5_module.KompasObject.CLSID, pythoncom.IID_IDispatch))

#  Подключим описание интерфейсов API7
kompas_api7_module = gencache.EnsureModule("{69AC2981-37C0-4379-84FD-5DD2F3C0A520}", 0, 1, 0)
application = kompas_api7_module.IApplication(Dispatch("Kompas.Application.7")._oleobj_.QueryInterface(kompas_api7_module.IApplication.CLSID, pythoncom.IID_IDispatch))
KAPI7 = kompas_api7_module

#Documents = application.Documents
kompas_document, kompas_document_3d, iDocument3D, iPart7, iPart = None, None, None, None, None

def get_active_drawing_container(idoc2d):
    view_manager = idoc2d.ViewsAndLayersManager
    views = view_manager.Views
    active_view = views.ActiveView
    drawing_container = KAPI7.IDrawingContainer(active_view)
    return drawing_container

#  Получим активный документ
def get_active_document3d():
    kompas_document = application.ActiveDocument
    
    if kompas_document is None:
        application.MessageBoxEx("Не найден активный документ", "Ошибка",0 )
        exit()
    
    active_doc_type = kompas_document.DocumentType
    if active_doc_type == kompas6_constants.ksDocumentFragment:
        application.MessageBoxEx("Пожалуйста, выйдите из режима редактирования зскиза. Слайсер работает только с активными документами типа ksDocumentPart", "Ошибка", 0)
        exit() 
    elif active_doc_type == kompas6_constants.ksDocumentPart:
        kompas_document_3d = kompas_api7_module.IKompasDocument3D(kompas_document)
        iDocument3D = kompas_object.ActiveDocument3D()
        iPart7 = kompas_document_3d.TopPart
        iPart = iDocument3D.GetPart(const3d.pTop_Part)
        return kompas_document, kompas_document_3d, iDocument3D, iPart7, iPart
    
    application.MessageBoxEx("Активный документ должен иметь тип ksDocumentPart", "Ошибка",0 )
    exit()    

# смещение плоскости XY
def offsetXY(iPart, iPart7, offset, name, direction: bool = True):
    iAuxiliaryGeomContainer  = KAPI7.IAuxiliaryGeomContainer(iPart7)
    lcs = iAuxiliaryGeomContainer.LocalCoordinateSystems.Current
    lcs = KAPI7.ILocalCoordinateSystem(lcs)
    
    if lcs.ModelObjectType == const3d.o3d_pointCS:
        XYplane = iPart.EntityCollection(const3d.o3d_planeXOY).First()
    else:
        XYplane = to5((lcs.DefaultObject(const3d.o3d_planeXOY)))

    obj = iPart.NewEntity(const3d.o3d_planeOffset)
    idef = obj.GetDefinition()
    idef.direction = direction
    idef.SetPlane(XYplane)
    idef.offset = offset
    obj.name = name
    obj.Create()
    return obj

def offsetXY_multi(iPart, iPart7, offset_list, name_base, direction: bool = True):
    return [offsetXY(iPart, iPart7, offset, name_base + str(offset), direction) for offset in offset_list ]

def angle_plane(iPart, angle, name):
    obj = iPart.NewEntity(const3d.o3d_planeAngle)
    iDefinition = obj.GetDefinition()
    iDefinition.angle = angle
    iPlane = iPart.GetDefaultEntity(const3d.o3d_planeXOY)
    iDefinition.SetPlane(iPlane)
    iAxis = iPart.GetDefaultEntity(const3d.o3d_axisOX)
    iDefinition.SetAxis(iAxis)
    obj.name = name
    obj.Create()

def faces5_list_by_ibody(ibody):
    # достаем все поверхности для пересечения
    # face_collection = iPart.GetMainBody().FaceCollection()
    face_collection = ibody.FaceCollection()
    faces_num = face_collection.GetCount()
    faces_list = [face_collection.GetByIndex(i) for i in range(faces_num)]
    return faces_list

def faces7_list_by_ibody(ibody):
# достаем все поверхности для пересечения
    return [ to7(face) for face in faces5_list_by_ibody(ibody)]

def curve_intersetcion_add(iAuxiliaryGeomContainer, ibody, plane):
    faces_list = faces7_list_by_ibody(ibody)
    si_curves = iAuxiliaryGeomContainer.SurfacesIntersectionCurves
    new_curve = si_curves.Add()
    new_curve.SetObjects(plane, faces_list)
    new_curve.Update()
    return new_curve

def curve_intersetcion_add_multi(iAuxiliaryGeomContainer, ibody, planes):
    return [curve_intersetcion_add(iAuxiliaryGeomContainer, ibody, plane) for plane in planes]

def to_tuple(variant_entity):
    if type(variant_entity) != tuple:
        return tuple([variant_entity])
    else:
        return variant_entity

def to5(object):
    return kompas_object.TransferInterface (object,1,2)

def to7(object):
    return kompas_object.TransferInterface (object,2,1)

def selection3d(application):
    document3d = KAPI7.IKompasDocument3D(application.ActiveDocument)
    # добавить анализ типа документа
    # print(document3d.DocumentType)
    manager = document3d.SelectionManager
    selected_ojbects = manager.SelectedObjects
    return to_tuple(selected_ojbects)

def selection2d(application):
    document2d = KAPI7.IKompasDocument2D(application.ActiveDocument)
    # добавить анализ типа документа print(document2d.DocumentType)
    iKompasDocument2D1 = KAPI7.IKompasDocument2D1(document2d)
    manager = iKompasDocument2D1.SelectionManager
    return to_tuple(manager.SelectedObjects)


def add_3dpolyline(iPart, point_list, name):
    obj = iPart.NewEntity(const3d.o3d_polyline)
    iDefinition = obj.GetDefinition()
    iDefinition.closed = False
    for point in point_list:
        iDefinition.AddVertex(point[0], point[1], point[2], 0)
    obj.name = name
    obj.Create()
    return obj


# превратить ребро кривой в трехмерную полилинию
def linearize_edge(iedge, step=0.1):
    curve = iedge.MathCurve
    curve_type = curve.CurveType
    # если прямой
    if curve_type == 1:
        t_min = curve.ParamMin
        t_max = curve.ParamMax
        x1, y1, z1 = curve.GetPoint(t_min)
        x2, y2, z2 = curve.GetPoint(t_max)
        return [ (x1, y1, z1), (x2, y2, z2)]
    else:
        polygon = curve.CalculatePolygon(step)
        return [(polygon[3*i],polygon[3*i+1],polygon[3*i+2]) for i in range(len(polygon)//3)]

def linearize_intersection_curve(intersection_curve):
    count = intersection_curve.EdgesArraysCount
    ans = []
    for i in range(count):
        edges_arr = to_tuple(intersection_curve.Edges(i))
        for iedge in edges_arr:
            ans.append(linearize_edge(iedge))
    return ans


def segments(point_list):
    return [(point_list[i], point_list[i+1]) for i in range(len(point_list)-1)]

def intersection_curve_to_segment_list(intersection_curve):
    ans = []
    for pt_list in linearize_intersection_curve(intersection_curve):
        ans.extend(segments(pt_list))
    return ans

def segment_list3d_proj(segment_list_3d, isketch):
    def proj(point3d):
        return pr_func(point3d[0],point3d[1],point3d[2],0,0,True)[1:]
    plane = isketch.Plane
    surface = KAPI7.IPlane3D(plane).Surface
    pr_func = surface.NearPointProjection
    return [(proj(segment3d[0]), proj(segment3d[1])) for segment3d in segment_list_3d]

def segment2d_list_to_sketch_def(segment2d_list, sketch_def):
    sketch_def.BeginEdit()
    doc2d = kompas_object.ActiveDocument2D()
    for segment2d in segment2d_list:
        doc2d.ksLineSeg(segment2d[0][0], segment2d[0][1], segment2d[1][0], segment2d[1][1], 1)
    sketch_def.EndEdit()

def round_segment2d_list(segment2d_list, q = 2):
    return [ ((round(s[0][0], q), round(s[0][1], q)), (round(s[1][0], q), round(s[1][1], q))) for s in segment2d_list]


def ic_to_sk(ic, sketch, q = None):
    isketch = to7(sketch)
    sketch_def = sketch.GetDefinition()
    segment3d_list = intersection_curve_to_segment_list(ic)
    segment2d_list = segment_list3d_proj(segment3d_list, isketch)
    if not (q is None):
        segment2d_list = round_segment2d_list(segment2d_list, q)
    segment2d_list_to_sketch_def(segment2d_list, sketch_def)

# по умолчанию accuracy = 1
def slice(iPart, iPart7, iDocument3D, h_start, height, Nlayers, simplify=1, accuracy=1):
    planes_offset = offsetXY_multi(iPart, iPart7, [h_start + height * i for i in range(Nlayers)], "plane z = ", True)
    iAuxiliaryGeomContainer  = kompas_api7_module.IAuxiliaryGeomContainer(iPart7)
    planes_offset7 = [to7(plane) for plane in planes_offset]
    curve_list = curve_intersetcion_add_multi(iAuxiliaryGeomContainer, iPart.GetMainBody(), planes_offset7)
    iModelContainer = kompas_api7_module.IModelContainer(iPart7)
    sketches = []
    if simplify == 0:
        for i in range(len(planes_offset)):
            plane = planes_offset[i]
            sketch = iPart.NewEntity(const3d.o3d_sketch)
            sketch_def = sketch.GetDefinition()
            sketch_def.SetPlane(plane)
            sketch.name = "sk " + plane.name
            sketch.Create()
            iAuxiliaryGeomContainer  = KAPI7.IAuxiliaryGeomContainer(iPart7)
            lcs = iAuxiliaryGeomContainer.LocalCoordinateSystems.Current
            lcs = KAPI7.ILocalCoordinateSystem(lcs)
            sk7 = to7(sketch)
            sk7.CoordinateSystem = lcs
            sketch.Update()
            ic_to_sk(curve_list[i], sketch, accuracy)
            sketches.append(sketch)
            
    elif simplify == 1:
    # генерация скетчей проецированием кривых пересечения -- работает медленно и может плохо сшиваться
        for i in range(len(planes_offset)):
            plane = planes_offset[i]
            sketch = iPart.NewEntity(const3d.o3d_sketch)
            sketch_def = sketch.GetDefinition()
            sketch_def.SetPlane(plane)
            sketch.name = "sk | " + plane.name[5:] + " | N = " +str(i)
            sketch.Create()
            sketch_def.BeginEdit()
            ref = sketch_def.AddProjectionOf( to5(curve_list[i]))
            sketch_def.EndEdit()
            sketch.Update()
            sketches.append(sketch)

    # удаление кривых пересечения
    delete_auxillary = True
    
    if delete_auxillary:
        for curve in curve_list:
            iDocument3D.DeleteObject(to5(curve))
        
        for sketch in sketches:
            to7(sketch).DeleteWrongProjection()
           

def slice_gui():
    try:
        kompas_document, kompas_document_3d, iDocument3D, iPart7, iPart = get_active_document3d()
        height = float(str_height.get())
        nlayers = int(str_nlayers.get())
        z_start = float(str_start.get())
        slice(iPart, iPart7, iDocument3D, z_start,height,nlayers,simplify=1, accuracy=1)
        showinfo(title="Сообщение", message="Слайсинг завершен")
    except ValueError:
        showerror(title="Ошибка", message="Неверные числовые значения")

def linearize_command():
    ksdoc2d = kompas_object.ActiveDocument2D()
    if ksdoc2d == None:
        showerror(title="Ошибка", message="Нет открытого 2D-документа. Пожалуйста, войдите в режим редактирования эксиза.")
        return
    sel = get_selection2d_type(to7(ksdoc2d), [13072])
    for object in sel:
        if add_linearized_contour(ksdoc2d, object):
            ksdoc2d.ksDeleteObj(object.Reference)

def reverse_command():
    ksdoc2d = kompas_object.ActiveDocument2D()
    if ksdoc2d == None:
        showerror(title="Ошибка", message="Нет открытого 2D-документа. Пожалуйста, войдите в режим редактирования эксиза.")
        return    
    selected_contours = get_selection2d_type(to7(ksdoc2d), [13072])
    for contour in selected_contours:
        if add_reversed_contour(ksdoc2d, contour):
            ksdoc2d.ksDeleteObj(object.Reference)
  
  
def simplify_command():
    ksdoc2d = kompas_object.ActiveDocument2D()
    if ksdoc2d == None:
        showerror(title="Ошибка", message="Нет открытого 2D-документа. Пожалуйста, войдите в режим редактирования эксиза.")
        return    
    sel = get_selection2d_type(to7(ksdoc2d), [13072])
    for object in sel:
        new_contour = add_simplified_contour(ksdoc2d, object)
        print(new_contour)
        if new_contour:
            ksdoc2d.ksDeleteObj(object.Reference)

def to_pline2d_command():
    ksdoc2d = kompas_object.ActiveDocument2D()
    if ksdoc2d == None:
        showerror(title="Ошибка", message="Нет открытого 2D-документа. Пожалуйста, войдите в режим редактирования эксиза.")
        return    
    idoc2d = to7(ksdoc2d)
    sel = get_selection2d_type(idoc2d,[13072])
    for object in sel:
        if add_pline2d_from_contour(idoc2d, object, step = 0.1):
            ksdoc2d.ksDeleteObj(object.Reference)

def init_window():
    currnet_row = 0
    lbl_slicer = Label(window, text="Слайсер.")
    lbl_slicer.grid(row=currnet_row, sticky='nsew', ipadx=5)

    currnet_row += 1
    lbl_height = Label(window, text="Высота слоя")
    lbl_height.grid(column=0, row=currnet_row, sticky='nsew', ipadx=5)

    txt_height = Entry(window,width=10,textvariable=str_height)
    txt_height.grid(column=1, ipadx=5,row=currnet_row)

    lbl_mm2 = Label(window, text="мм")
    lbl_mm2.grid(column=2, row=currnet_row, sticky='nsew')

    currnet_row += 1
    lbl_Z_start = Label(window, text="Z старт")
    lbl_Z_start.grid(column=0, row=currnet_row, sticky='nsew', ipadx=5)

    txt_Z_start = Entry(window,width=10, textvariable = str_start)
    txt_Z_start.grid(column=1, ipadx=5,row=currnet_row)

    lbl_mm3 = Label(window, text="мм")
    lbl_mm3.grid(column=2, row=currnet_row, sticky='w')

    currnet_row += 1
    lbl_nlayers = Label(window, text="Количество слоев")
    lbl_nlayers.grid(column=0, row=currnet_row, sticky='nsew', ipadx=5)

    txt_nlayers = Entry(window,width=10, textvariable = str_nlayers)
    txt_nlayers.grid(column=1, ipadx=5, row=currnet_row)

    lbl_4 = Label(window, text="шт")
    lbl_4.grid(column=2, row=currnet_row, sticky='nsew')

    currnet_row += 1
    btn_get_leayers = Button(window, text="Получить слои",  command=slice_gui)
    btn_get_leayers.grid(column=0, row=currnet_row, ipadx=5, sticky='nsew', columnspan = 3)
    
    currnet_row += 1
    lbl_space = Label(window, text="")
    lbl_space.grid(row=currnet_row, column = 0, sticky='w', ipadx=3)    
    
    currnet_row += 1
    lbl_editor = Label(window, text="Операции с контурами")
    lbl_editor.grid(row=currnet_row, column = 0, sticky='w', ipadx=3)
    
    currnet_row += 1
    btn_reverse = Button(window, text="Обратить", command = reverse_command)
    btn_reverse.grid(column=0, row=currnet_row, ipadx=5, sticky='nsew', columnspan = 3)
    
    currnet_row += 1
    btn_simplify = Button(window, text="Упростить контур (дуги и отрезки)", command = simplify_command)
    btn_simplify.grid(column=0, row=currnet_row, ipadx=5, sticky='nsew', columnspan = 3)
    
    currnet_row += 1
    btn_linearize= Button(window, text="Упростить контур (только отрезки)", command = linearize_command)
    btn_linearize.grid(column=0, row=currnet_row, ipadx=5, sticky='nsew', columnspan = 3)
    
    window.mainloop()


kompas_document, kompas_document_3d, iDocument3D, iPart7, iPart = get_active_document3d()
window = Tk()
window.title("Слайсер")
#application.MessageBoxEx(os.getcwd(), "Информация",0 )
#application.MessageBoxEx(os.path.dirname(os.path.abspath(__file__)), "Информация",0)
ico_filename = os.path.dirname(os.path.abspath(__file__)) + "\lwms_logo.ico"
window.iconbitmap(ico_filename)
str_height= StringVar()
str_start = StringVar()
str_nlayers = StringVar()
init_window()