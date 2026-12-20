s=input("enter String")
v=0
c=0
for i in s:
    if i in "aieouAIEOU":
        
        v+=1
    elif i.isalpha():
        c+=1
print("vowels",v)
print("consonants",c)

 
