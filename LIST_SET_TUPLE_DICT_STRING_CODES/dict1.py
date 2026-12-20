"""count frequnecy of charecter"""

s=input("enter String")
d={}
for i in s:
    if i in d:
        d[i]=d[i]+1
    else:
        d[i]=1
print(d)        
