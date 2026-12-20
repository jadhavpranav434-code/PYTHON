"""count frequency using user throughh"""
a=list(map(int,input("enter elemetns").split()))

for i in range(len(a)):
    count=0
    for j in range(len(a)):
        if a[i]==a[j]:
            count+=1
          
    print(a[i],"=",count)
    
