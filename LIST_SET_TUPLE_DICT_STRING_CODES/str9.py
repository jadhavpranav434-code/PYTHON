def digit():
    s=input("enter String")
    c=0
    for i in s:
        if i.isdigit():
            c=c+1
    print("digit",c)
digit()    
