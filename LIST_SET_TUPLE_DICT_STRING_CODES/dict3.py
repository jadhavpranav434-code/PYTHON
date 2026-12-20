"""conunt even odd"""
def even_odd(d):
    even={}
    odd={}
    for k,v in d.items():
        if v%2==0:
            even[k]=v
        else:
            odd[k]=v
    print("even",even)
    print("odd",odd)
d={"a":10,"b":31,"c":40,"d":11}
even_odd(d)
