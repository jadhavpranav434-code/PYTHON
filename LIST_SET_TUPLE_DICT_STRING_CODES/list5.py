"""findd common in two list"""
a=[10,20,30,60]
b=[20,20,10,40]
c=[]
for i in a:
    if i in b and i not in c:
        c.append(i)
print(c)        
