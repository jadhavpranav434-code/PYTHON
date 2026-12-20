"""merge two dictionaryy"""
def merge(d1,d2):
    d3={}
    for v,k in d1.items():
        d3[k]=v
    for v,k in d2.items():
        d3[k]=v
    print("new dictionary",d3)
d1={"a":20,"b":30}
d2={"c":40,"d":50}
merge(d1,d2)        
