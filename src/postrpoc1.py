# -*- coding: utf-8 -*-
import json
import datetime, time
from typing import NamedTuple
from base import *
from blocks import *
from global_var import * 
from functools import reduce

def find_key(key: str, dict_list: list[dict]):
    for di in dict_list:
        if di.get(key) != None:
            return di[key]

#
def build_dict(keys: keys_tuple, dict_list: list[dict]) -> dict:
    ans = dict.fromkeys(keys)
    for key in keys:
        ans[key] = find_key(key, dict_list)
    return ans

def is_json(myjson: str):
    try:
        json.loads(myjson)
    except ValueError:
        return False
    return True

def is_json_br(myjson: str):
    try:
        json.loads('{'+myjson+'}')
    except ValueError:
        return False
    return True


# если в списках больше 1 элемента, то первый набор для траектории, остальные для точек
# если в списках строк по одному элементу, то поточечных свойств нет, только для траектория
class SketchPath2d(NamedTuple):
    xyt_list: list[tuple[float, float, int]]
    z: float
    hyper_strings: list[str]
    layer_strings: list[str]

# пока не используется
class SketchPline3d(NamedTuple):
    xyzt_list: list[tuple[float, float, float, ]]
    attr_strings: list[str]
    
class JobPath3d:
    def __init__(self):
        self.xyzt_list = []
        self.path_props = {}
        self.point_prop_list = []
    
    # добавить обработку исключений
    def from_SketchPath2d(self, path: SketchPath2d):
        z =  path.z
        self.xyzt_list = [(p[0], p[1], z, p[2]) for p in path.xyt_list]
        h_dict0 = json.loads(path.hyper_strings[0])
        l_dict0 = json.loads(path.layer_strings[0])
        self.path_prop = build_dict(path_keysW, [h_dict0, l_dict0])
        if len(path.hyper_strings) == 1:
            self.point_prop_list = None
            return
        hl_str_pairs = zip(path.hyper_strings, path.layer_strings)
        self.point_prop_list = list([build_dict(point_keysW, [json.loads(h_str), json.loads(l_str)]) for h_str, l_str in hl_str_pairs])
            
    def __repr__(self):
        return "Path_prop = " + str(self.path_prop) + "\npoint_prop_list :" + str(self.path_prop) + "\nxyzt_list:" + str(self.xyzt_list)

MOVE_BLOCKS_TYPES_TABLE = {MOVL: kwLMOVEblock, MOVC1: kwC1MOVEblock, MOVC2: kwC2MOVEblock}

def current_job_to_blocks() -> Blocks:
    blocks = Blocks()
    head_block = txtBlock("")
    blocks.push(head_block)
    path_num = 0
    point_num = 0
    hsafe =  float(default_job_props["h_safe"])
    v_free =  default_job_props["v_free"]
    v_down =  default_job_props["v_down"]
    end_str =  default_job_props["end"]
    z_prefix = default_job_props["z_prefix"] 
    
    header_blocks = Blocks()
    header_blocks.push(kwCommentBlock("JOB "+str_job_name.get()))
    header_blocks.push(txtBlock("CALL head"))    
    trans_blocks = Blocks()
    body_blocks = Blocks()    
    
    for sketch_path in current_job:
        path_num += 1
        path = JobPath3d()
        path.from_SketchPath2d(sketch_path)
        pp = build_dict(path_keysW, [path.path_prop, default_path_props])
        body_blocks.push(kwCommentBlock("... path # " + str(path_num)))
        #ретракт
        start = path.xyzt_list[0]
        retract_p9 = P9(start[0], start[1], start[2]+hsafe, pp["o"], pp["a"], pp["t"], pp["p1"], pp["p2"], v_free)
        body_blocks.push(kwLMOVEblock(point_num, retract_p9))
        trans_blocks.push(pointkwBlock(point_num, retract_p9, z_prefix))
        point_num += 1
        # нулевая точка
        start_p9 = P9(start[0], start[1], start[2], pp["o"], pp["a"], pp["t"], pp["p1"], pp["p2"], v_down)
        trans_blocks.push(pointkwBlock(point_num, start_p9, z_prefix))
        body_blocks.push(kwLMOVEblock(point_num, start_p9))
        point_num += 1
        
        body_blocks.push(kwARCONblock(pp["arcon"]))
        
        for i in range(1, len(path.xyzt_list)):
            pt = build_dict(point_keysW, [pp] if path.point_prop_list == None else [path.point_prop_list[i-1], pp])
            xyzt = path.xyzt_list[i]
            p9 = P9(xyzt[0], xyzt[1], xyzt[2], pt["o"], pt["a"], pt["t"], pp["p1"], pp["p2"], pt["v"])                
            
            body_blocks.push(MOVE_BLOCKS_TYPES_TABLE[xyzt[3]](point_num, p9))
            trans_blocks.push(pointkwBlock(point_num, p9, z_prefix))
            point_num += 1
            
        body_blocks.push(kwARCOFblock(tostr(pp["arcof"]).replace("\\n", "\n")))
        stop = path.xyzt_list[-1]
        up_p9 = P9(stop[0], stop[1], stop[2]+hsafe, pp["o"], pp["a"], pp["t"], pp["p1"], pp["p2"], v_free)
        trans_blocks.push(pointkwBlock(point_num, up_p9, z_prefix))
        body_blocks.push(kwLMOVEblock(point_num, up_p9))
        point_num += 1
    
    trans_blocks.extend(body_blocks)
    header_blocks.extend(trans_blocks)
    header_blocks.push(txtBlock(end_str.replace("\\n", "\n") ))
    return header_blocks
        
   
def make_nc() -> str:
    return reduce(lambda block1, block2: str(block1) + '\n' + str(block2), current_job_to_blocks()) 
