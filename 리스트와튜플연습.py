# 리스트와튜플연습.py

#리스트데모
colors = ["red", "blue", "green"]
print(colors)
print(len(colors))
colors.append("white")
print(colors)
colors.remove("blue")
print(colors)
print(colors.index("green"))

#세트데모 
a = {1,2,3,3}
b = {3,4,4,5}
print(a)
print(b)
print(type(a))
print(a.union(b))
print(a.intersection(b))

#튜플
tp = (100, 200, 300)
print(type(tp))
print(tp.index(200))

#용도
def calc(a,b):
    return a+b, a*b 

#호출
result = calc(3,4)
print(result)

print("id:%s, name:%s" % ("kim","김유신"))

#문자열을 조립: f-string (python 3.6지원)
name = "전우치"
age = 30 
print(f"{name}, {age}")
print("name:{0}, age:{1}".format(name, age))

#형식변환
a = list( (1,2,3) )
a.append(100)
print(a)

#딕셔너리 
d = {"apple":"red", "banana":"yellow"}
print(d)
#입력
d["cherry"] = "red"
print(d)
#삭제
del d["apple"]
#검색
print(d["banana"])

for item in d.items():
    print(item)

