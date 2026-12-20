s=input("enter String")
l=0
u=0
for i in s:
    if i.isupper():
        u+=1
    elif i.islower():
        l+=1
print("uppercase",u)
print("lowercae",l)
