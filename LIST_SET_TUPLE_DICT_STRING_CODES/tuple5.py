"""Q2. Remove duplicate elements from a tuple while maintaining order"""
t=(10,20,30,20,40,50,10)
lst=[]
for i in t:
    if i not in lst:
        lst.append(i)

t=tuple(lst)
print(t)

