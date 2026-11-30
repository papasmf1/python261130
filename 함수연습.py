#함수연습.py 
#1)함수를 정의(기본값을 명시)
def times(a=10, b=20):
    return a*b 

#2)함수를 호출
print(times())
print(times(5))
print(times(5,6))

#키워드인자 방식
def connectURI(server, port):
    strURL = "http://" + server + ":" + port 
    return strURL 

print(connectURI("multi.com", "80"))
print(connectURI(port="8080", server="test.com"))

#함수 내부에서 해석(LGB)
x = 20 
def func(a):
    return x+a

#호출
print(func(1))

def func2(a):
    x = 5 
    return x+a 

#호출
print(func2(1))