from bookstore import BookStore, save_to_xml, load_from_xml


def demo_xml_operations():
    """Демонстрация работы с XML"""
    print("=== ДЕМОНСТРАЦИЯ РАБОТЫ С XML ===")

    # Создаем тестовый магазин
    bookstore = BookStore("Тестовый магазин XML")

    # Добавляем данные
    print("\n1. Добавление тестовых данных...")
    bookstore.add_book("XML для начинающих", "Иван XMLов", 299, 5, "Программирование")
    bookstore.add_book("Python и XML", "Петр Pythonов", 450, 3, "Программирование")
    bookstore.add_customer("Алексей Тестов", "test@xml.ru", "+79990001122")

    print(f"Добавлено книг: {len(bookstore.books)}")
    print(f"Добавлено покупателей: {len(bookstore.customers)}")

    # Сохраняем в XML
    print("\n2. Сохранение в XML файл...")
    save_to_xml(bookstore, "bookstore_demo.xml")
    print("✅ Данные сохранены в bookstore_demo.xml")

    # Загружаем из XML
    print("\n3. Загрузка из XML файла...")
    new_bookstore = BookStore("Новый магазин из XML")
    load_from_xml(new_bookstore, "bookstore_demo.xml")

    print(f"✅ Загружено книг: {len(new_bookstore.books)}")
    print(f"✅ Загружено покупателей: {len(new_bookstore.customers)}")

    # Показываем загруженные данные
    print("\n4. Загруженные книги:")
    for book in new_bookstore.books.values():
        print(f"   - {book}")

    print("\n5. Загруженные покупатели:")
    for customer in new_bookstore.customers.values():
        print(f"   - {customer}")


if __name__ == "__main__":
    demo_xml_operations()