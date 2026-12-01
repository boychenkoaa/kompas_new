# mpl plotter
from geom2d_base import Pline2, X, Y, Z

from matplotlib.pyplot import plot, show

COLORS = sorted(['black', 'gray', 'loghtcoral', 'brown', 'firebrick', 'tomato', \
          'saddlebrown', 'darkorange', 'orange', 'gold', 'darkkhaki', \
          'yellow', 'darkseagreen', 'limegreen','green', 'aquamarine', \
          'steelblue', 'midnightblue', 'blueviolet', 'indigo', 'plum', 'deeppink', 'pink'])

def mpl_plot_plines(plines: list[Pline2]):
    i = 0
    for pline in plines:
        plot([p[X] for p in pline], [p[Y] for p in pline], marker ="o", linestyle = "-", color = COLORS[i], ms =2.5)
        i = (i + 1) % len((COLORS))
    show()
    

# test
# pline1 = [(0, 1), (2, 0), (4, 2)]
# pline2 = [(0, -1), (-2, 0), (-4, -2)]
# pline3 = [(-3, 3), (3, 3), (3, -3), (-3, -3), (-3, 3)]
# mpl_plot_plines([pline1, pline2, pline3])
