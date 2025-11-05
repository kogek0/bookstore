from typing import List, Dict, Optional, Union
from datetime import datetime
import json
import xml.etree.ElementTree as ET


# Собственное исключение
class BookStoreError(Exception):
    """Базовое исключение для книжного магазина"""
    pass


class BookNotFoundError(BookStoreError):
    """Исключение когда книга не найдена"""
    pass


class InsufficientStockError(BookStoreError):
    """Исключение когда недостаточно книг в наличии"""
    pass


class Author:
    """Класс для представления автора книги"""

    def __init__(self, author_id: int, name: str, birth_year: Optional[int] = None):
        self.author_id = author_id
        self.name = name
        self.birth_year = birth_year

    def __str__(self) -> str:
        return f"Автор: {self.name} (ID: {self.author_id})"

    def to_dict(self) -> Dict:
        """Преобразование в словарь для сериализации"""
        return {
            'author_id': self.author_id,
            'name': self.name,
            'birth_year': self.birth_year
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Author':
        """Создание объекта из словаря"""
        return cls(
            author_id=data['author_id'],
            name=data['name'],
            birth_year=data.get('birth_year')
        )


class Book:
    """Класс для представления книги"""

    def __init__(self, book_id: int, title: str, author: Author,
                 price: float, quantity: int = 0, genre: str = ""):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.price = price
        self.quantity = quantity
        self.genre = genre

    def update_quantity(self, amount: int) -> None:
        """Обновление количества книг"""
        if self.quantity + amount < 0:
            raise InsufficientStockError(f"Недостаточно книг: {self.title}")
        self.quantity += amount

    def __str__(self) -> str:
        return f"'{self.title}' - {self.author.name} | Цена: {self.price}₽ | В наличии: {self.quantity}"

    def to_dict(self) -> Dict:
        """Преобразование в словарь для сериализации"""
        return {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author.to_dict(),
            'price': self.price,
            'quantity': self.quantity,
            'genre': self.genre
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Book':
        """Создание объекта из словаря"""
        author = Author.from_dict(data['author'])
        return cls(
            book_id=data['book_id'],
            title=data['title'],
            author=author,
            price=data['price'],
            quantity=data['quantity'],
            genre=data.get('genre', '')
        )


class Customer:
    """Класс для представления покупателя"""

    def __init__(self, customer_id: int, name: str, email: str, phone: str = ""):
        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.phone = phone

    def __str__(self) -> str:
        return f"Покупатель: {self.name} (Email: {self.email})"

    def to_dict(self) -> Dict:
        """Преобразование в словарь для сериализации"""
        return {
            'customer_id': self.customer_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Customer':
        """Создание объекта из словаря"""
        return cls(
            customer_id=data['customer_id'],
            name=data['name'],
            email=data['email'],
            phone=data.get('phone', '')
        )


class OrderItem:
    """Класс для элемента заказа"""

    def __init__(self, book: Book, quantity: int):
        self.book = book
        self.quantity = quantity
        self.subtotal = book.price * quantity

    def __str__(self) -> str:
        return f"{self.book.title} x{self.quantity} = {self.subtotal}₽"

    def to_dict(self) -> Dict:
        """Преобразование в словарь для сериализации"""
        return {
            'book': self.book.to_dict(),
            'quantity': self.quantity,
            'subtotal': self.subtotal
        }


class Order:
    """Класс для представления заказа"""

    def __init__(self, order_id: int, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.items: List[OrderItem] = []
        self.order_date = datetime.now()
        self.total_amount = 0.0
        self.status = "новый"

    def add_item(self, book: Book, quantity: int) -> None:
        """Добавление книги в заказ"""
        if quantity <= 0:
            raise ValueError("Количество должно быть положительным")

        if book.quantity < quantity:
            raise InsufficientStockError(f"Недостаточно книг '{book.title}' в наличии")

        # Проверяем, есть ли уже эта книга в заказе
        for item in self.items:
            if item.book.book_id == book.book_id:
                item.quantity += quantity
                item.subtotal = item.book.price * item.quantity
                self._update_total()
                return

        # Если книги нет в заказе, добавляем новую позицию
        self.items.append(OrderItem(book, quantity))
        self._update_total()

    def remove_item(self, book_id: int) -> None:
        """Удаление книги из заказа"""
        self.items = [item for item in self.items if item.book.book_id != book_id]
        self._update_total()

    def _update_total(self) -> None:
        """Обновление общей суммы заказа"""
        self.total_amount = sum(item.subtotal for item in self.items)

    def process_order(self) -> None:
        """Обработка заказа - уменьшение количества книг на складе"""
        for item in self.items:
            item.book.update_quantity(-item.quantity)
        self.status = "обработан"

    def __str__(self) -> str:
        items_str = "\n".join([f"  - {item}" for item in self.items])
        return f"Заказ #{self.order_id}\nПокупатель: {self.customer.name}\n{items_str}\nИтого: {self.total_amount}₽"

    def to_dict(self) -> Dict:
        """Преобразование в словарь для сериализации"""
        return {
            'order_id': self.order_id,
            'customer': self.customer.to_dict(),
            'items': [item.to_dict() for item in self.items],
            'order_date': self.order_date.isoformat(),
            'total_amount': self.total_amount,
            'status': self.status
        }


class BookStore:
    """Основной класс книжного магазина"""

    def __init__(self, name: str):
        self.name = name
        self.books: Dict[int, Book] = {}
        self.customers: Dict[int, Customer] = {}
        self.orders: Dict[int, Order] = {}
        self.authors: Dict[int, Author] = {}
        self.next_book_id = 1
        self.next_customer_id = 1
        self.next_order_id = 1
        self.next_author_id = 1

    # CRUD операции для книг
    def add_book(self, title: str, author_name: str, price: float,
                 quantity: int = 0, genre: str = "") -> Book:
        """Добавление новой книги"""
        author = self._find_or_create_author(author_name)
        book = Book(self.next_book_id, title, author, price, quantity, genre)
        self.books[book.book_id] = book
        self.next_book_id += 1
        return book

    def get_book(self, book_id: int) -> Book:
        """Получение книги по ID"""
        if book_id not in self.books:
            raise BookNotFoundError(f"Книга с ID {book_id} не найдена")
        return self.books[book_id]

    def update_book(self, book_id: int, **kwargs) -> None:
        """Обновление информации о книге"""
        book = self.get_book(book_id)
        for key, value in kwargs.items():
            if hasattr(book, key):
                setattr(book, key, value)

    def delete_book(self, book_id: int) -> None:
        """Удаление книги"""
        if book_id not in self.books:
            raise BookNotFoundError(f"Книга с ID {book_id} не найдена")
        del self.books[book_id]

    # CRUD операции для покупателей
    def add_customer(self, name: str, email: str, phone: str = "") -> Customer:
        """Добавление нового покупателя"""
        customer = Customer(self.next_customer_id, name, email, phone)
        self.customers[customer.customer_id] = customer
        self.next_customer_id += 1
        return customer

    def get_customer(self, customer_id: int) -> Customer:
        """Получение покупателя по ID"""
        if customer_id not in self.customers:
            raise ValueError(f"Покупатель с ID {customer_id} не найден")
        return self.customers[customer_id]

    # Операции с заказами
    def create_order(self, customer_id: int) -> Order:
        """Создание нового заказа"""
        customer = self.get_customer(customer_id)
        order = Order(self.next_order_id, customer)
        self.orders[order.order_id] = order
        self.next_order_id += 1
        return order

    def process_order(self, order_id: int) -> None:
        """Обработка заказа"""
        if order_id not in self.orders:
            raise ValueError(f"Заказ с ID {order_id} не найден")
        self.orders[order_id].process_order()

    # Поиск и фильтрация
    def find_books_by_author(self, author_name: str) -> List[Book]:
        """Поиск книг по автору"""
        return [book for book in self.books.values()
                if author_name.lower() in book.author.name.lower()]

    def find_books_by_title(self, title: str) -> List[Book]:
        """Поиск книг по названию"""
        return [book for book in self.books.values()
                if title.lower() in book.title.lower()]

    def get_books_in_stock(self) -> List[Book]:
        """Получение книг в наличии"""
        return [book for book in self.books.values() if book.quantity > 0]

    # Вспомогательные методы
    def _find_or_create_author(self, author_name: str) -> Author:
        """Поиск или создание автора"""
        for author in self.authors.values():
            if author.name.lower() == author_name.lower():
                return author

        # Создаем нового автора
        author = Author(self.next_author_id, author_name)
        self.authors[author.author_id] = author
        self.next_author_id += 1
        return author

    # Статистика
    def get_total_inventory_value(self) -> float:
        """Общая стоимость инвентаря"""
        return sum(book.price * book.quantity for book in self.books.values())

    def get_total_books_count(self) -> int:
        """Общее количество книг на складе"""
        return sum(book.quantity for book in self.books.values())

    # Сериализация в JSON
    def to_dict(self) -> Dict:
        """Преобразование магазина в словарь"""
        return {
            'name': self.name,
            'books': [book.to_dict() for book in self.books.values()],
            'customers': [customer.to_dict() for customer in self.customers.values()],
            'orders': [order.to_dict() for order in self.orders.values()],
            'authors': [author.to_dict() for author in self.authors.values()]
        }

    def save_to_json(self, filename: str) -> None:
        """Сохранение данных в JSON файл"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    def load_from_json(self, filename: str) -> None:
        """Загрузка данных из JSON файла"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.name = data['name']

            # Загрузка авторов
            self.authors.clear()
            for author_data in data['authors']:
                author = Author.from_dict(author_data)
                self.authors[author.author_id] = author

            # Загрузка книг
            self.books.clear()
            for book_data in data['books']:
                book = Book.from_dict(book_data)
                self.books[book.book_id] = book

            # Загрузка покупателей
            self.customers.clear()
            for customer_data in data['customers']:
                customer = Customer.from_dict(customer_data)
                self.customers[customer.customer_id] = customer

            # Загрузка заказов
            self.orders.clear()
            for order_data in data['orders']:
                customer_id = order_data['customer']['customer_id']
                customer = self.customers[customer_id]
                order = Order(order_data['order_id'], customer)
                order.order_date = datetime.fromisoformat(order_data['order_date'])
                order.total_amount = order_data['total_amount']
                order.status = order_data['status']

                # Загрузка элементов заказа
                for item_data in order_data['items']:
                    book_id = item_data['book']['book_id']
                    book = self.books[book_id]
                    order.add_item(book, item_data['quantity'])

                self.orders[order.order_id] = order

            # Обновление счетчиков ID
            self.next_book_id = max(self.books.keys(), default=0) + 1
            self.next_customer_id = max(self.customers.keys(), default=0) + 1
            self.next_order_id = max(self.orders.keys(), default=0) + 1
            self.next_author_id = max(self.authors.keys(), default=0) + 1

        except FileNotFoundError:
            print(f"Файл {filename} не найден. Создан новый магазин.")
        except Exception as e:
            print(f"Ошибка при загрузке данных: {e}")


def save_to_xml(bookstore: BookStore, filename: str):
    """Сохранение данных в XML файл"""
    root = ET.Element("bookstore")
    root.set("name", bookstore.name)

    # Сохранение авторов
    authors_elem = ET.SubElement(root, "authors")
    for author in bookstore.authors.values():
        author_elem = ET.SubElement(authors_elem, "author")
        author_elem.set("id", str(author.author_id))
        name_elem = ET.SubElement(author_elem, "name")
        name_elem.text = author.name
        if author.birth_year:
            birth_elem = ET.SubElement(author_elem, "birth_year")
            birth_elem.text = str(author.birth_year)

    # Сохранение книг
    books_elem = ET.SubElement(root, "books")
    for book in bookstore.books.values():
        book_elem = ET.SubElement(books_elem, "book")
        book_elem.set("id", str(book.book_id))

        title_elem = ET.SubElement(book_elem, "title")
        title_elem.text = book.title

        author_elem = ET.SubElement(book_elem, "author")
        author_elem.set("id", str(book.author.author_id))
        author_elem.text = book.author.name

        price_elem = ET.SubElement(book_elem, "price")
        price_elem.text = str(book.price)

        quantity_elem = ET.SubElement(book_elem, "quantity")
        quantity_elem.text = str(book.quantity)

        if book.genre:
            genre_elem = ET.SubElement(book_elem, "genre")
            genre_elem.text = book.genre

    # Сохранение покупателей
    customers_elem = ET.SubElement(root, "customers")
    for customer in bookstore.customers.values():
        customer_elem = ET.SubElement(customers_elem, "customer")
        customer_elem.set("id", str(customer.customer_id))

        name_elem = ET.SubElement(customer_elem, "name")
        name_elem.text = customer.name

        email_elem = ET.SubElement(customer_elem, "email")
        email_elem.text = customer.email

        if customer.phone:
            phone_elem = ET.SubElement(customer_elem, "phone")
            phone_elem.text = customer.phone

    # Сохранение заказов
    orders_elem = ET.SubElement(root, "orders")
    for order in bookstore.orders.values():
        order_elem = ET.SubElement(orders_elem, "order")
        order_elem.set("id", str(order.order_id))

        customer_elem = ET.SubElement(order_elem, "customer_id")
        customer_elem.text = str(order.customer.customer_id)

        date_elem = ET.SubElement(order_elem, "order_date")
        date_elem.text = order.order_date.isoformat()

        total_elem = ET.SubElement(order_elem, "total_amount")
        total_elem.text = str(order.total_amount)

        status_elem = ET.SubElement(order_elem, "status")
        status_elem.text = order.status

        items_elem = ET.SubElement(order_elem, "items")
        for item in order.items:
            item_elem = ET.SubElement(items_elem, "item")

            book_elem = ET.SubElement(item_elem, "book_id")
            book_elem.text = str(item.book.book_id)

            quantity_elem = ET.SubElement(item_elem, "quantity")
            quantity_elem.text = str(item.quantity)

            subtotal_elem = ET.SubElement(item_elem, "subtotal")
            subtotal_elem.text = str(item.subtotal)

    # Запись в файл
    tree = ET.ElementTree(root)
    tree.write(filename, encoding="utf-8", xml_declaration=True)


def load_from_xml(bookstore: BookStore, filename: str):
    """Загрузка данных из XML файла"""
    try:
        tree = ET.parse(filename)
        root = tree.getroot()

        bookstore.name = root.get("name", "Bookstore")

        # Загрузка авторов
        authors_elem = root.find("authors")
        if authors_elem is not None:
            for author_elem in authors_elem.findall("author"):
                author_id = int(author_elem.get("id"))
                name = author_elem.find("name").text
                birth_year_elem = author_elem.find("birth_year")
                birth_year = int(birth_year_elem.text) if birth_year_elem is not None else None

                author = Author(author_id, name, birth_year)
                bookstore.authors[author_id] = author

        # Загрузка книг
        books_elem = root.find("books")
        if books_elem is not None:
            for book_elem in books_elem.findall("book"):
                book_id = int(book_elem.get("id"))
                title = book_elem.find("title").text

                author_elem = book_elem.find("author")
                author_id = int(author_elem.get("id"))
                author = bookstore.authors[author_id]

                price = float(book_elem.find("price").text)
                quantity = int(book_elem.find("quantity").text)

                genre_elem = book_elem.find("genre")
                genre = genre_elem.text if genre_elem is not None else ""

                book = Book(book_id, title, author, price, quantity, genre)
                bookstore.books[book_id] = book

        # Загрузка покупателей
        customers_elem = root.find("customers")
        if customers_elem is not None:
            for customer_elem in customers_elem.findall("customer"):
                customer_id = int(customer_elem.get("id"))
                name = customer_elem.find("name").text
                email = customer_elem.find("email").text

                phone_elem = customer_elem.find("phone")
                phone = phone_elem.text if phone_elem is not None else ""

                customer = Customer(customer_id, name, email, phone)
                bookstore.customers[customer_id] = customer

        # Загрузка заказов
        orders_elem = root.find("orders")
        if orders_elem is not None:
            for order_elem in orders_elem.findall("order"):
                order_id = int(order_elem.get("id"))
                customer_id = int(order_elem.find("customer_id").text)
                customer = bookstore.customers[customer_id]

                order = Order(order_id, customer)
                order.order_date = datetime.fromisoformat(order_elem.find("order_date").text)
                order.total_amount = float(order_elem.find("total_amount").text)
                order.status = order_elem.find("status").text

                # Загрузка элементов заказа
                items_elem = order_elem.find("items")
                if items_elem is not None:
                    for item_elem in items_elem.findall("item"):
                        book_id = int(item_elem.find("book_id").text)
                        quantity = int(item_elem.find("quantity").text)
                        book = bookstore.books[book_id]
                        order.add_item(book, quantity)

                bookstore.orders[order_id] = order

        # Обновление счетчиков ID
        bookstore.next_book_id = max(bookstore.books.keys(), default=0) + 1
        bookstore.next_customer_id = max(bookstore.customers.keys(), default=0) + 1
        bookstore.next_order_id = max(bookstore.orders.keys(), default=0) + 1
        bookstore.next_author_id = max(bookstore.authors.keys(), default=0) + 1

    except FileNotFoundError:
        print(f"Файл {filename} не найден")
    except Exception as e:
        print(f"Ошибка при загрузке XML: {e}")


# Демонстрация работы
def main():
    """Демонстрация работы книжного магазина"""

    # Создание магазина
    bookstore = BookStore("Книжный рай")

    try:
        # Добавление книг
        book1 = bookstore.add_book("Преступление и наказание", "Фёдор Достоевский", 450, 10, "Классика")
        book2 = bookstore.add_book("Война и мир", "Лев Толстой", 600, 5, "Классика")
        book3 = bookstore.add_book("1984", "Джордж Оруэлл", 350, 8, "Антиутопия")

        # Добавление покупателей
        customer1 = bookstore.add_customer("Иван Иванов", "ivan@mail.ru", "+79123456789")
        customer2 = bookstore.add_customer("Мария Петрова", "maria@mail.ru")

        # Создание и обработка заказов
        order1 = bookstore.create_order(customer1.customer_id)
        order1.add_item(book1, 2)
        order1.add_item(book3, 1)
        order1.process_order()

        order2 = bookstore.create_order(customer2.customer_id)
        order2.add_item(book2, 1)
        order2.add_item(book1, 1)

        # Демонстрация поиска
        print("Книги Достоевского:")
        for book in bookstore.find_books_by_author("Достоевский"):
            print(f"  - {book}")

        print(f"\nКниги в наличии: {bookstore.get_total_books_count()}")
        print(f"Стоимость инвентаря: {bookstore.get_total_inventory_value()}₽")

        # Сохранение в JSON
        bookstore.save_to_json("bookstore_data.json")
        print("\nДанные сохранены в JSON файл")

        # Загрузка из JSON
        new_bookstore = BookStore("Новый магазин")
        new_bookstore.load_from_json("bookstore_data.json")
        print(f"Загружен магазин: {new_bookstore.name}")
        print(f"Количество книг: {len(new_bookstore.books)}")

    except BookStoreError as e:
        print(f"Ошибка магазина: {e}")
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()