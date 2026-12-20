"""find even and odd"""
s=set(map(int,input("enter elements").split()))
even=set()
odd=set()
for i in s:
    if i%2==0:
        even.add(i)
    else:
        odd.add(i)
print("even",even)
print("odd",odd)
