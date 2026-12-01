# 반복구문.py 

value = 5 
while value > 0:
    print(value)
    value -= 1


print("---for in---")
for i in range(5):
    print(i)

lst = [100, 200, 300]
for item in lst:
    print(item) 

print("---range()함수---")
print( list(range(10)) )
print( list(range(1,11)) )
print( list(range(1,32)) )
print( list(range(2000, 2027)) )

print("---리스트 컴프리헨션---")
lst = list(range(1,11))
print([i*2 for i in lst if i>5])
tp = ("apple", "banana")
print([v.upper() for v in tp])

print("---필터링---")
lst = [10, 25, 30]
itemL = filter(lambda x: x > 20, lst)
for item in itemL:
    print(item)