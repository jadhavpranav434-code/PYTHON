def consonants():
    s=input("enter Stringg")
    c=0
    for i in s:
        if i.isalpha()and i not in "aieouAIEOU":
            c=c+1
    print(c)
consonants()    
