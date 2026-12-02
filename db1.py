
# db1.py 
import sqlite3

#연결객체 생성(임시로 메모리에서만 작업)
con = sqlite3.connect(":memory:")
#커서객체 생성
cur = con.cursor()

#테이블 구조(스키마)를 생성 - Ansi SQL 99 표준안 기준
cur.execute("create table PhoneBook (name text, phone text);")

#1건 입력
cur.execute("insert into PhoneBook (name, phone) values ('Alice', '010-1234-5678');")
#입력 파라메터 처리 
cur.execute("insert into PhoneBook (name, phone) values (?, ?);", 
    ('Bob', '010-9876-5432'))
#여러건 입력 
dataList = (("tom", "010-1111-2222"), ("jerry", "010-3333-4444"))
cur.executemany("insert into PhoneBook (name, phone) values (?, ?);", dataList)

#검색
cur.execute("select * from PhoneBook;")
#선택한 블럭 주석: ctrl + / 
# for row in cur:
#     print(row)
print("---fetchone()---")
print(cur.fetchone())
print("---fetchmany(2)---")
print(cur.fetchmany(2))
print("---fetchall()---")
print(cur.fetchall())
