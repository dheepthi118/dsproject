import tkinter as tk
from tkinter import ttk
import threading, time, math, random

DEPARTMENTS = {
    "CEO": None, "HR": "CEO", "Engineering": "CEO", "Sales": "CEO",
    "Recruitment": "HR", "Employee Relations": "HR",
    "Backend": "Engineering", "Frontend": "Engineering", "QA": "Engineering",
    "Domestic": "Sales", "International": "Sales",
    "Cloud": "Backend", "API": "Backend",
}

DEPT_SIZES = {
    "CEO": 120, "HR": 45, "Engineering": 90, "Sales": 70,
    "Recruitment": 20, "Employee Relations": 25,
    "Backend": 50, "Frontend": 30, "QA": 20,
    "Domestic": 40, "International": 30, "Cloud": 35, "API": 28,
}

def build_children_map(parent_map):
    children = {}
    for node, parent in parent_map.items():
        children.setdefault(parent, []).append(node)
    return children

def compute_positions(root, children_map, level_gap=100, sibling_gap=100):
    positions = {}
    def dfs(node, depth=0, x_offset=[0]):
        y_pos = 100 + depth * level_gap
        kids = children_map.get(node, [])
        if not kids:
            x_pos = x_offset[0]
            x_offset[0] += sibling_gap
            positions[node] = (x_pos, y_pos)
            return x_pos, x_pos
        min_x = None
        max_x = None
        for kid in kids:
            a, b = dfs(kid, depth + 1, x_offset)
            if min_x is None: min_x = a
            max_x = b
        center = (min_x + max_x) / 2
        positions[node] = (center, y_pos)
        return min_x, max_x
    dfs(root)
    return positions

ROOT = next((n for n,p in DEPARTMENTS.items() if p is None), None)
CHILDREN = build_children_map(DEPARTMENTS)

BG_COLOR = "#f7f9fb"
TREE_BG = "#ffffff"
HEAP_BG = "#ffffff"
HEADER_COLOR1 = "#007acc"
HEADER_COLOR2 = "#00b3b3"
NODE_COLORS = ["#f9c74f","#90be6d","#43aa8b","#577590","#f3722c","#f94144"]

class DepartmentVizApp:
    def __init__(self, master):
        self.master = master
        master.title("🌿 Department Hierarchy Visualization System")
        master.configure(bg=BG_COLOR)

        self.header = tk.Canvas(master, height=80, bg=BG_COLOR, highlightthickness=0)
        self.header.pack(fill="x")

        master.after(100, self._draw_gradient_header)

        # Buttons
        btn_frame = tk.Frame(master, bg=BG_COLOR)
        btn_frame.pack(pady=10)
        style = {"font": ("Segoe UI", 10, "bold"), "width": 20, "height": 2, "bd": 0, "fg": "white"}

        self.btn_tree = tk.Button(btn_frame, text="🌳 Show Hierarchy Tree",
                                  bg="#0077b6", command=self.animate_tree, **style)
        self.btn_heap = tk.Button(btn_frame, text="📊 Show Max Heap",
                                  bg="#2a9d8f", command=self.animate_heap, **style)
        self.btn_reset = tk.Button(btn_frame, text="🔁 Reset Visualization",
                                   bg="#e76f51", command=self.reset_all, **style)

        self.btn_tree.grid(row=0, column=0, padx=10)
        self.btn_heap.grid(row=0, column=1, padx=10)
        self.btn_reset.grid(row=0, column=2, padx=10)

        main_frame = tk.Frame(master, bg=BG_COLOR)
        main_frame.pack(fill="both", expand=True, padx=10)

        self.tree_canvas = tk.Canvas(main_frame, bg=TREE_BG, width=700, height=500,
                                     highlightthickness=2, highlightbackground="#d0d0d0")
        self.tree_canvas.pack(side="left", fill="both", expand=True, padx=5)

        self.heap_canvas = tk.Canvas(main_frame, bg=HEAP_BG, width=550, height=500,
                                     highlightthickness=2, highlightbackground="#d0d0d0")
        self.heap_canvas.pack(side="left", fill="both", expand=True, padx=5)

        info = tk.Label(master, text="📘 Developed by Dheepthi KB — Rajalakshmi Institute of Technology\n"
                                     "Tree shows department structure; heap shows priority by size.",
                        bg="#e9f5ff", font=("Segoe UI", 10, "italic"), fg="#004b70", pady=10)
        info.pack(fill="x", pady=5)

        self.positions = compute_positions(ROOT, CHILDREN, 90, 100)
        self._normalize_positions()
        self.heap = []
        self.insert_order = sorted(DEPT_SIZES.items(), key=lambda x: -x[1])

    def _draw_gradient_header(self):
        w = self.header.winfo_width()
        h = self.header.winfo_height()
        for i in range(h):
            ratio = i / h
            color = self._blend(HEADER_COLOR1, HEADER_COLOR2, ratio)
            self.header.create_line(0, i, w, i, fill=color)
        self.header.create_text(w//2, h//2, text="Department Hierarchy Visualization System",
                                font=("Segoe UI", 20, "bold"), fill="white")

    def _blend(self, c1, c2, t):
        c1, c2 = c1.lstrip('#'), c2.lstrip('#')
        r1,g1,b1 = int(c1[:2],16), int(c1[2:4],16), int(c1[4:],16)
        r2,g2,b2 = int(c2[:2],16), int(c2[2:4],16), int(c2[4:],16)
        r = int(r1 + (r2-r1)*t)
        g = int(g1 + (g2-g1)*t)
        b = int(b1 + (b2-b1)*t)
        return f'#{r:02x}{g:02x}{b:02x}'

    def _normalize_positions(self):
        xs = [p[0] for p in self.positions.values()]
        min_x, max_x = min(xs), max(xs)
        for k, (x, y) in list(self.positions.items()):
            nx = 80 + (x - min_x)/(max_x - min_x + 1e-9) * 550
            self.positions[k] = (nx, y)

    def animate_tree(self):
        threading.Thread(target=self._tree_thread, daemon=True).start()

    def _tree_thread(self):
        self.tree_canvas.delete("all")
        self.tree_canvas.create_text(350, 25, text="🏢 Department Hierarchy Tree",
                                     font=("Segoe UI", 14, "bold"), fill="#004b70")
        order = self._bfs(ROOT)
        for node in order:
            self._draw_tree_node(node)
            time.sleep(0.4)
            parent = DEPARTMENTS[node]
            if parent:
                self._draw_edge(parent, node)

    def _bfs(self, root):
        q, order = [root], []
        while q:
            n = q.pop(0)
            order.append(n)
            q.extend(CHILDREN.get(n, []))
        return order

    def _draw_tree_node(self, node):
        x, y = self.positions[node]
        r = 30
        color = random.choice(NODE_COLORS)
        self.tree_canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline="#333", width=2)
        self.tree_canvas.create_text(x, y, text=f"{node}\n{DEPT_SIZES[node]}", font=("Segoe UI", 9, "bold"))

    def _draw_edge(self, parent, child):
        (x1, y1), (x2, y2) = self.positions[parent], self.positions[child]
        self.tree_canvas.create_line(x1, y1+25, x2, y2-25, fill="#444", width=2, arrow=tk.LAST)

    def animate_heap(self):
        threading.Thread(target=self._heap_thread, daemon=True).start()

    def _heap_thread(self):
        self.heap_canvas.delete("all")
        self.heap = []
        self.heap_canvas.create_text(260, 25, text="📊 Max Heap (Department Priority)",
                                     font=("Segoe UI", 14, "bold"), fill="#004b70")
        for name, val in self.insert_order:
            self.heap.append((val, name))
            self._draw_heap()
            time.sleep(0.4)
            self._bubble_up()
            time.sleep(0.3)

    def _draw_heap(self):
        self.heap_canvas.delete("node")
        depth_gap = 85
        w = 250
        center = 260
        for i, (v, n) in enumerate(self.heap):
            depth = int(math.log2(i+1))
            pos_in_level = i - (2**depth - 1)
            level_count = 2**depth
            span = w/(level_count+1)
            x = center - w/2 + span*(pos_in_level+1)
            y = 80 + depth * depth_gap
            color = random.choice(NODE_COLORS)
            self.heap_canvas.create_oval(x-30, y-30, x+30, y+30, fill=color,
                                         outline="#333", width=2, tags="node")
            self.heap_canvas.create_text(x, y, text=f"{n}\n{v}", font=("Segoe UI", 9, "bold"), tags="node")
            if i > 0:
                parent = (i-1)//2
                p_depth = int(math.log2(parent+1))
                p_pos = parent - (2**p_depth - 1)
                p_count = 2**p_depth
                p_span = w/(p_count+1)
                px = center - w/2 + p_span*(p_pos+1)
                py = 80 + p_depth * depth_gap
                self.heap_canvas.create_line(px, py+30, x, y-30, fill="#777", width=2, tags="node")

    def _bubble_up(self):
        i = len(self.heap) - 1
        while i > 0:
            p = (i - 1)//2
            if self.heap[p][0] >= self.heap[i][0]:
                break
            self.heap[p], self.heap[i] = self.heap[i], self.heap[p]
            self._draw_heap()
            time.sleep(0.3)
            i = p

    def reset_all(self):
        self.tree_canvas.delete("all")
        self.heap_canvas.delete("all")
        self.heap.clear()

root = tk.Tk()
app = DepartmentVizApp(root)
root.geometry("1366x768")
root.mainloop()
