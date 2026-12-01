from enum import Enum, StrEnum

class TreeNodeMark:
    mark: str = '_'
    children: list[str] = ''
    
    def is_valid_child(self, child: TreeNodeMark) -> bool:
        return child.mark in self.children
    
    def is_valid_parent(self, parent: TreeNodeMark) -> bool:
        return self.mark in parent.children

class PartNodeMark(TreeNodeMark):
    mark: str = 'R'
    children: list[str] = 'B'

class SubPartNodeMark(TreeNodeMark):
    mark: str = 'B'
    children: list[str] = 'N'

class NSlicesNodeMark(TreeNodeMark):
    mark: str = 'N'
    children: str = "S"

class SliceNodeMark(TreeNodeMark):
    mark: str = 'S'
    children: str = 'GT'

class GeomNodeMark(TreeNodeMark):
    mark: str = 'G'
    children: str = ""

class TrNodeMark(TreeNodeMark): 
    mark: str = "T"
    children: str = 'U'
    
class UnitNodeMark(TreeNodeMark): 
    mark: str = 'U'
    children: str = 'P'

class PointNodeMark(TreeNodeMark):
    mark: str = 'P'
    children: str = ''

class MarkedTree:
    def __init__(self, rules: TreeRules):
        self._root = TreeNode(0, None, TreeNodeType.GLOBAL)
    
    def _add_node(self, node: TreeNode):
        self._root.add_child(new_node)
        
    