from die import Die
from plotly.graph_objs import Bar, Layout
from plotly import offline

die_1 = Die()
die_2 = Die(10)
results = []
frequencies = []

for roll_num in range(50_000):
    result = die_1.roll_die() + die_2.roll_die()
    results.append(result)

for value in range(2, die_1.sides + die_2.sides):
    frequency = results.count(value)
    frequencies.append(frequency)

x_values = list(range(2, die_1.sides + die_2.sides))
data = [Bar(x=x_values, y=frequencies)]
x_axis_config = {'title': 'Result', 'dtick': 1}
y_axis_config = {'title': 'Frequency of Result'}

my_layout = Layout(title='Results of rolling D6 and D10 50_000 times',
                   xaxis = x_axis_config, yaxis = y_axis_config)

offline.plot({'data':data, 'layout':my_layout}, filename='d6_d6.html')