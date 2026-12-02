# web2.py 
from bs4 import BeautifulSoup
#웹서버에 요청
import urllib.request 
#검색 
import re 

#파일에 저장(wt: "write text") 
f = open("todayHumor.txt", "wt", encoding="utf-8")

#웹브라우져의 헤더 
hdr = {"User-Agent": "Mozilla/5.0"}

#페이징처리
for i in range(1,11):
    url = "https://www.todayhumor.co.kr/board/list.php?table=bestofbest&page=" + str(i)
    print(url)
    #요청 객체 생성
    req = urllib.request.Request(url, headers=hdr)
    page = urllib.request.urlopen(req).read()
    #검색이 용이한 객체
    soup = BeautifulSoup(page, "html.parser")
    items = soup.find_all("td", attrs={"class":"subject"})
    for item in items:
        title = item.find("a").text.strip()
        if re.search("일본", title):
            print(title)
            f.write(title + "\n")

#파일 닫고 완료
f.close()

#<td class=subject>
#   <a href="/board/view.php">무협 세계관 같은 한중 바둑 라이벌.jpg</a>
#</td>
