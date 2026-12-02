# web2.py 
from bs4 import BeautifulSoup
#웹서버에 요청
import urllib.request 
#검색 
import re 

#파일에 저장(wt: "write text") 
f = open("clien.txt", "wt", encoding="utf-8")

#웹브라우져의 헤더 
hdr = {"User-Agent": "Mozilla/5.0"}

#페이징처리
for i in range(0,10):
    url = "https://www.clien.net/service/board/sold?&od=T31&category=0&po=" + str(i)
    print(url)
    #요청 객체 생성
    req = urllib.request.Request(url, headers=hdr)
    page = urllib.request.urlopen(req).read()
    #검색이 용이한 객체
    soup = BeautifulSoup(page, "html.parser")
    items = soup.find_all("span", attrs={"data-role":"list-title-text"})
    for item in items:
        title = item.text.strip()
        if re.search("아이패드", title):
            print(title)
            f.write(title + "\n")

#파일 닫고 완료
f.close()

# <span class="subject_fixed" data-role="list-title-text" title="아이패드 프로 13인치 M4 256기가+애플펜슬 프로 박풀">
# 		아이패드 프로 13인치 M4 256기가+애플펜슬 프로 박풀
# </span>