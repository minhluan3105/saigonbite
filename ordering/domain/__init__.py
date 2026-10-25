"""Lớp DOMAIN — luật nghiệp vụ.

Không import models của Django ở đây. Mọi hàm nhận vào giá trị thuần và trả ra
giá trị thuần, nên kiểm được mà không cần database. Đó là lý do tách lớp:
sequence diagram vẽ được đúng như code chạy.
"""
