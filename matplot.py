import matplotlib.pyplot as plt
from RandomWalk import RandomWalk

rw = RandomWalk(50_000)
rw.fill_walk()
plt.style.use('_classic_test_patch')
fig, ax = plt.subplots(figsize=(15, 9))
ax.scatter(rw.x_values, rw.y_values, s= 15, c=rw.y_values, cmap=plt.cm.Reds, edgecolor='none')
ax.scatter(0, 0, c='green', edgecolors='none', s=100)
ax.scatter(rw.x_values[-1], rw.y_values[-1], c='blue', edgecolors= 'none', s=100)
ax.get_xaxis().set_visible(False)
ax.get_yaxis().set_visible(False)
plt.show()