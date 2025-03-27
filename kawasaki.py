#-------------------------------------------------------------------------------
# Name:        module1
# Purpose:
#
# Author:      Alex
#
# Created:     04.12.2023
# Copyright:   (c) Alex 2023
# Licence:     <your licence>
#-------------------------------------------------------------------------------
from base import *
from blocks import *
from properties import *

class plineFrame:
    def __init__(self, pp: plineProps):
        self.pp = pp
        self.li = []

    def pop(self, index):
        return self.li.pop(index)

    def append(self, point: rPoint):
        return self.li.append(point)
    
    def props_dict(self):
        return self.pp.as_dict()

    def __getitem__(self, index) -> rPoint:
        return self.li[index]

    def __setitem__(self, index, point:rPoint):
        self.li[index] = point
    
    def validate():
        return True
    
    def __len__(self):
        return len(self.li)
    
    def __iter__(self):
        return self.li.__iter__()


class Job:
    def __init__(self, name):
        self.name = name
        self.frames = []
        
    def append(self, new_frame: plineFrame):
        self.frames.append(new_frame)
    
    def pop(self, index):
        self.frames.pop(index)
        
    def swap(self, index1, index2):
        self.frames[index1],  self.frames[index2] = self.frames[index2],  self.frames[index1]
    
    def props_dict(self):
        return {}

    def __len__(self):
        return len(self.frames)
    
    def clean(self):
        self.frames = []
    
    def __getitem__(self, index) -> plineFrame:
        return self.frames[index]

    def get_p(self, key):
        pr = self.props_dict()
        return pr.get(key)

class kwJob(Job):
    def __init__(self, name: str, kwp: kwProps):
        super().__init__(name)
        self.kwp = kwp
    
    def props_dict(self):
        k = self.kwp
        return k.as_dict()
        
class iPostprocessor:
    def __init__(self):
        pass
    
    def build(self, job: Job) -> Blocks:
        pass
        
    def make_nc(self, job: Job) -> str:
        blocks = self.build(job)
        ans = ""
        for block in blocks:
            ans = ans + str(block) + "\n"
        return ans
    
    def find_p(self, key: str, dj: dict, dpl: dict, dpt: dict):
        ppt = dpt.get(key)
        if ppt != None:
            return ppt
        
        ppl = dpl.get(key)
        if ppl != None:
            return ppl
        
        pj = dj.get(key)
        if pj != None:
            return pj
    
        raise KeyError("Incorrect property key: " + key)
    
    def build_pt(self, dj: dict, dpl: dict, dpt: dict):
        x = self.find_p("x", dj, dpl, dpt)
        y = self.find_p("y", dj, dpl, dpt)
        z = self.find_p("z", dj, dpl, dpt)
        o = self.find_p("o", dj, dpl, dpt)
        a = self.find_p("a", dj, dpl, dpt)
        t = self.find_p("t", dj, dpl, dpt)
        p1 = self.find_p("p1", dj, dpl, dpt)
        p2 = self.find_p("p2", dj, dpl, dpt)
        v = self.find_p("v", dj, dpl, dpt)
        return rPoint((x, y, z), (o, a, t), (p1, p2), v)
        
        
class kwPostprocessor(iPostprocessor):
    def __init__(self):
        super().__init__()
    
    def build(self, job: kwJob):
        header_blocks = Blocks()
        trans_blocks = Blocks()
        body_blocks = Blocks()
                
        header_blocks.push(kwCommentBlock("JOB "+job.name))
        header_blocks.push(txtBlock("CALL head"))
        num = 0
        pline_num = 0
        dj = job.props_dict()
        
        for pline_frame in job.frames:
            if not pline_frame:
                raise ValueError("Empty pline")
            
            body_blocks.push(kwCommentBlock("path # " +str(pline_num)+ " start"))
            dpl = pline_frame.props_dict()
            hsafe = self.find_p("hsafe", dj, dpl, {})
            retract = self.find_p("retract", dj, dpl, {})
            up = self.find_p("up", dj, dpl, {})
            arcon = self.find_p("arcon", dj, dpl, {})
            arcof = self.find_p("arcof", dj, dpl, {})
            kusaka = self.find_p("kusaka", dj, dpl, {})
                            
            # retract
            if retract:
                dpt = pline_frame[0].as_dict()
                dpt = self.build_pt(dj,dpl,dpt).as_dict()
                dpt["z"] = dpt["z"] + hsafe
                dpt["v"] = dj["v_free"]
                new_pt = self.build_pt(dj, dpl, dpt)
                trans_blocks.push(pointkwBlock(num, new_pt))
                body_blocks.push(kwCommentBlock("retract"))
                body_blocks.push(kwLMOVEblock(num, new_pt))
                num += 1
            
            
            dpt = pline_frame[0].as_dict()
            new_pt = self.build_pt(dj, dpl, dpt)
            trans_blocks.push(pointkwBlock(num, new_pt))
            body_blocks.push(kwLMOVEblock(num, new_pt))
            num += 1
            
            if arcon != 0:
                body_blocks.push(kwARCONblock(arcon))
                        
            for point in pline_frame[1:]:
                dpt = point.as_dict()
                
                new_pt = self.build_pt(dj, dpl, dpt)
                trans_blocks.push(pointkwBlock(num, new_pt))
                if dpt.get("move_type") == LINEAR_MOVE_TYPE:
                    body_blocks.push(kwLMOVEblock(num, new_pt))
                elif dpt.get("move_type") == C1_MOVE_TYPE:
                    body_blocks.push(kwC1MOVEblock(num, new_pt))
                elif dpt.get("move_type") == C2_MOVE_TYPE:
                    body_blocks.push(kwC2MOVEblock(num, new_pt))
                num += 1
            
            if arcof:
                body_blocks.push(kwARCOFblock())
                body_blocks.push(kwTimerBlock("timerstop"))
            
            
            if up:
                dpt = pline_frame[-1].as_dict()
                dpt = self.build_pt(dj, dpl, dpt).as_dict()
                dpt["z"] = dpt["z"] + hsafe
                dpt["v"] = dj["v_free"]
                new_pt = self.build_pt(dj, dpl, dpt)
                trans_blocks.push(pointkwBlock(num, new_pt))
                body_blocks.push(kwCommentBlock("up"))
                body_blocks.push(kwLMOVEblock(num, new_pt))
                num += 1
                
            if kusaka:
                body_blocks.push(kwKusakaBlock())
                
                
            pline_num += 1 
        
        ans = []
        for b in header_blocks:
            ans.append(b)
        for b in trans_blocks:
            ans.append(b)        
        for b in body_blocks:
            ans.append(b)                
        return ans

class GCodePostPorcessor(iPostprocessor):
    def __init__(self):
        super().__init__()
    
    def build(self, job: kwJob):
        ans_blocks = Blocks()
        ans_blocks.push(GCodeCommentBlock("JOB "+job.name))
        
        job_props_dict = job.props_dict()
        pline_num = 1
        for pline_frame in job.frames:
            if not pline_frame:
                raise ValueError("Empty pline")
            
            ans_blocks.push(GCodeCommentBlock("path # " +str(pline_num)+ " start"))
            pline_props_dict = pline_frame.props_dict()
            point_dict = pline_frame[0].as_dict()
            new_pt = self.build_pt(job_props_dict, pline_props_dict, point_dict)
            ans_blocks.push(G00Block(new_pt))
                        
            for point in pline_frame[1:]:
                point_dict = point.as_dict()
                new_pt = self.build_pt(job_props_dict, pline_props_dict, point_dict)
                ans_blocks.push(G01Block(new_pt))
            
            pline_num += 1 
        return ans_blocks