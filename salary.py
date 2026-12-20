#COUNT TAX ON SALARY
sal=float(input("enter salary"))
if sal<250000:
         tax=0
elif sal<=50000 and sal>250000:
         tax=sal*0.10
else:
     tax=sal*0.20
     print("tax=",tax)      
              
