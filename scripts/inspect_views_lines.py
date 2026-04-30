import sys
path = r"c:\Users\sharad.u\Desktop\Utility\main\views\mseb_unit3_views.py"
with open(path, 'rb') as f:
    lines = f.readlines()
for i in range(120,160):
    b = lines[i-1]
    print(i, b.rstrip(b"\r\n").decode('utf-8', 'backslashreplace'))
    print('  repr:', repr(b))
