"""find the frquency of  number without using count()"""
a=[10,10,0,20,30]


for i in range(len(a)):
    count=0
    for j in range(len(a)):
        if a[i]==a[j]:
            count+=1
    print(a[i],"=",count)        

        
