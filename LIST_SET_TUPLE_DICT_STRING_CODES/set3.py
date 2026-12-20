"""count even and odd"""
s=set(map(int,input("enter elements").split()))
even=0
odd=0
for i in s:
    if i%2==0:
        even=even+1
    else:
        odd=odd+1
print("even",even)
print("odd",odd)
