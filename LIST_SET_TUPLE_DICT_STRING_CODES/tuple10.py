"""find the sum of tuple eleemnts using fucntion"""
def total(t):
    s=0
    for i in t:
        s=s+i
    return s
t=tuple(map(int,input("enter numbers").split()))
print("sum",total(t))

