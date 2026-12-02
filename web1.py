# web1.py 
#웹크롤링 선언
from bs4 import BeautifulSoup

#웹페이지를 로딩: open("rt" -> read text, "wt" -> write text)
page = open("Chap09_test.html", "rt", encoding="utf-8").read()

#검색이 용이한 객체 
soup = BeautifulSoup(page, "html.parser")

#전체를 보여줘
#print(soup.prettify())

#<p>를 몽땅 검색
#print(soup.find_all("p"))

#첫번째 <p>만 검색
#print(soup.find("p"))

#조건: <p class=outer-text>
#print(soup.find_all("p", class_="outer-text"))
#attrs속성을 사용 
#print(soup.find_all("p", attrs={"class": "outer-text"}))

#id=first검색
#print(soup.find_all("p", id="first"))

#태그 내부의 문자열 추출: .text, get_text() 
#<p> 문자열 </p>
for tag in soup.find_all("p"):
    title = tag.text.strip() 
    title = title.replace("\n", "")
    print(title)

#str클래스의 메서드 약간 연습 
data = "<<< spam ham egg >>>"
#문자열 가공(전처리)
result = data.strip("<> ")
print(result)

result2 = result.replace("spam", "스펨")
print(result2)

#리스트로 변환 
lst = result2.split()
print(lst)

#문자열로 합치기
print(":)".join(lst))

#정규표현식:문자열의 패턴 검색 
import re 

#raw string 표기법: r 
result = re.search(r"\d{4}", "올해는 2026년입니다.")
print(result.group())

result = re.search(r"\d{5}", "우리 동네는 52111입니다.")
print(result.group())

result = re.search("apple", "This is apple")
print(result.group())

