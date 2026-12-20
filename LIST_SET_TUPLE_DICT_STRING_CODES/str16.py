def long():
    s=input("enter senetencess")
    words=s.split()
    long=" "
    for i in words:
        if len(i)>len(long):
            long=i
    print(long)
long()    
