"""find second smallest and third largest"""
a=[10,20,40,10,60,70]
b=list(set(a))
b.sort()
print(b)
print("second smallest",b[1])
print("third largest",b[-3])
