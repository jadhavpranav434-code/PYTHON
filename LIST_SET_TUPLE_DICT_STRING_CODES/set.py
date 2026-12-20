d1={}
n=int(input("enter limit:"))
for i in range (n):
    num=int(input("enter number:"))
    d1.setdefault(i,num)

print(d1)    
