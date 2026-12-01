class ListNode:
    def __init__(self, value, prev, next):
        self.value = value
        self.prev = prev
        self.next = next

class List:
    def __init__(self):
        self._dummy = ListNode(None, None, None)
        self._dummy.next = self._dummy
        self._dummy.prev = self._dummy

    @property
    def is_empty(self):
        return self._head == self._dummy

    @property
    def _head(self):
        return self._dummy.next

    @property
    def _tail(self):
        return self._dummy.prev

    def _insert_after_node(self, after_node:ListNode, value):
        new_node = ListNode(value, after_node, after_node.next)
        after_node.next.prev = new_node
        after_node.next = new_node

    def _delete_node(self, node: ListNode):
        node.prev.next = node.next
        node.next.prev = node.prev
        return node.value

    def pop_head(self):
        if self.is_empty:
            return None
        return self._delete_node(self._dummy.next)

    def pop_tail(self):
        if self.is_empty:
            return None
        return self._delete_node(self._dummy.prev)    

    def insert_head(self, value):
        self._insert_after_node(self._dummy, value)

    def insert_tail(self, value):
        self._insert_after_node(self._dummy.prev, value)   

    @property
    def head_value(self):
        return self._head.value

    @property
    def tail_value(self):
        return self._tail.value    

    def clear(self):
        self._dummy.next = self._dummy
        self._dummy.prev = self._dummy

    @property
    def values_list(self):
        ans = []
        node = self._dummy.next
        while node != self._dummy:
            ans.append(node.value)
            node = node.next
        return ans

    def __str__(self):
        return str(self.values_list)

    def __repr__(self):
        return str(self)

class Stack:
    def __init__(self):
        self._li = List()
        
    @property
    def is_empty(self):
        return self._li.is_empty
    
    def push(self, value):
        self._li.insert_head(value)

    def pop(self):
        return self._li.pop_head()

    def clear(self):
        self._li.clear()

    @property
    def values_list(self):
        return self._li.values_list

    @property
    def top(self):
        return self._li.head_value

    def __repr__(self):
        return str(self._li)    

class Queue:
    def __init__(self):
        self._li = List()

    @property
    def is_empty(self):
        return self._li.is_empty

    def push(self, value):
        self._li.insert_tail(value)

    def pop(self):
        return self._li.pop_head()

    def clear(self):
        self._li.clear()

    @property
    def values_list(self):
        return self._li.values_list

    @property
    def top(self):
        return self._li.head_value

    def __repr__(self):
        return str(self._li)