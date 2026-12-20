def palindrome():
    s=input("enter Stringg")
    rev=""
    for i in s:
        rev=i+rev
    if s==rev:
        print("String is palindrome")
    else:
        print("not palindrome")

palindrome()        
