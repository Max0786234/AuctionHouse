import pymysql

# Use PyMySQL as MySQLdb replacement so Django can connect without mysqlclient
pymysql.install_as_MySQLdb()

# config project package (copy of auctionHouse)
