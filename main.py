from bookstore import BookStore, BookNotFoundError, InsufficientStockError


def demo_bookstore():
    """Демонстрация работы книжного магазина"""

    # Создание магазина
    bookstore = BookStore("Книжный рай")

    try:
        # Добавление книг
        print("=== ДОБАВЛЕНИЕ КНИГ ===")
        book1 = bookstore.add_book("Преступление и наказание", "Фёдор Достоевский", 450, 10, "Классика")
        book2 = bookstore.add_book("Война и мир", "Лев Толстой", 600, 5, "Классика")
        book3 = bookstore.add_book("1984", "Джордж Оруэлл", 350, 8, "Антиутопия")
        book4 = bookstore.add_book("Мастер и Маргарита", "Михаил Булгаков", 500, 3, "Роман")

        print("Добавленные книги:")
        for book in bookstore.books.values():
            print(f"  - {book}")

        # Добавление покупателей
        print("\n=== ДОБАВЛЕНИЕ ПОКУПАТЕЛЕЙ ===")
        customer1 = bookstore.add_customer("Иван Иванов", "ivan@mail.ru", "+79123456789")
        customer2 = bookstore.add_customer("Мария Петрова", "maria@mail.ru")

        print("Зарегистрированные покупатели:")
        for customer in bookstore.customers.values():
            print(f"  - {customer}")

        # Создание заказов
        print("\n=== СОЗДАНИЕ ЗАКАЗОВ ===")
        order1 = bookstore.create_order(customer1.customer_id)
        order1.add_item(book1, 2)
        order1.add_item(book3, 1)
        print("Заказ #1 создан:")
        print(order1)

        # Обработка заказа
        print("\n=== ОБРАБОТКА ЗАКАЗА ===")
        order1.process_order()
        print(f"Статус заказа: {order1.status}")
        print(f"Книг 'Преступление и наказание' осталось: {book1.quantity}")

        # Второй заказ
        print("\n=== ВТОРОЙ ЗАКАЗ ===")
        order2 = bookstore.create_order(customer2.customer_id)
        order2.add_item(book2, 1)
        order2.add_item(book4, 2)
        print("Заказ #2 создан:")
        print(order2)

        # Демонстрация поиска
        print("\n=== ПОИСК КНИГ ===")
        print("Книги Достоевского:")
        for book in bookstore.find_books_by_author("Достоевский"):
            print(f"  - {book}")

        print("\nКниги с 'мир' в названии:")
        for book in bookstore.find_books_by_title("мир"):
            print(f"  - {book}")

        # Статистика
        print("\n=== СТАТИСТИКА МАГАЗИНА ===")
        print(f"Всего книг в наличии: {bookstore.get_total_books_count()}")
        print(f"Общая стоимость инвентаря: {bookstore.get_total_inventory_value():.2f}₽")
        print(f"Книг в наличии: {len(bookstore.get_books_in_stock())}")

        # Сохранение в JSON
        print("\n=== СОХРАНЕНИЕ ДАННЫХ ===")
        bookstore.save_to_json("bookstore_data.json")
        print("Данные сохранены в bookstore_data.json")

        # Демонстрация ошибок
        print("\n=== ДЕМОНСТРАЦИЯ ОШИБОК ===")
        try:
            # Попытка купить больше книг, чем есть в наличии
            order3 = bookstore.create_order(customer1.customer_id)
            order3.add_item(book4, 5)  # Должно вызвать ошибку
        except InsufficientStockError as e:
            print(f"❌ Ошибка: {e}")

        try:
            # Попытка получить несуществующую книгу
            bookstore.get_book(999)
        except BookNotFoundError as e:
            print(f"❌ Ошибка: {e}")

    except Exception as e:
        print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    demo_bookstore()