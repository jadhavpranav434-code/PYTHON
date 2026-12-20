"""count frequenscy using conunt()"""
a=[10,20,20,30,40]
b=[]
for i in a:
    if i not in b:
        print(i,"=",a.count(i))
        b.append(i)
print(b)
