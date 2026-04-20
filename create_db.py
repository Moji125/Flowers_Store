import sqlite3

conn = sqlite3.connect('flowers_store.db')
cur = conn.cursor()
cur.execute('PRAGMA foreign_keys = ON;')
cur.execute('''CREATE TABLE Categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT
);''')
cur.execute('''CREATE TABLE Flowers (
    flower_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL,
    color TEXT,
    FOREIGN KEY(category_id) REFERENCES Categories(category_id)
);''')

sample_categories = [
    ('Roses', 'ดอกกุหลาบ เหมาะสำหรับโอกาสพิเศษ'),
    ('Tulips', 'ดอกทิวลิป สีสันสดใส เหมาะสำหรับของขวัญ'),
    ('Orchids', 'ดอกกล้วยไม้ หรูหราและติดทนนาน')
]
cur.executemany('INSERT INTO Categories (name, description) VALUES (?, ?);', sample_categories)

flowers = [
    ('Red Rose Bouquet', 1, 750.0, 12, 'Red'),
    ('White Tulip Bunch', 2, 420.0, 8, 'White'),
    ('Pink Orchid Set', 3, 1200.0, 5, 'Pink'),
    ('Yellow Tulip Pack', 2, 380.0, 10, 'Yellow'),
    ('Mixed Rose Arrangement', 1, 900.0, 7, 'Red/White')
]
cur.executemany('INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?);', flowers)

conn.commit()
conn.close()
print('Created flowers_store.db with sample data')
