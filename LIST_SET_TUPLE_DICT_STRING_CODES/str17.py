def char():
    s=input("entr string:")
    new=" "
    for i in s:
        if i not in new:
            new=new+i
    print(new)
char()    
