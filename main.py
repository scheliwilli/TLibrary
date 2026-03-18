import json
import os
from typing import List, Dict, Optional

class Book:
    def __init__(self, title: str, author: str, genre: str, year: int, description: str):
        self.id = None  
        self.title = title
        self.author = author
        self.genre = genre
        self.year = year
        self.description = description
        self.read = False  
        self.favorite = False  

    def to_dict(self) -> Dict:
        return {
            'id': self.id, 'title': self.title, 'author': self.author,
            'genre': self.genre, 'year': self.year, 'description': self.description,
            'read': self.read, 'favorite': self.favorite
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        book = cls(data['title'], data['author'], data['genre'], 
                  data['year'], data['description'])
        book.id = data['id']
        book.read = data['read']
        book.favorite = data['favorite']
        return book

class Library:
    def __init__(self, filename: str = 'data/books.json'):
        self.books: List[Book] = []
        self.filename = filename
        self.next_id = 1
        self.load_from_file()
    
    def add_book(self, book: Book):
        book.id = self.next_id
        self.next_id += 1
        self.books.append(book)
        print(f"Книга '{book.title}' добавлена (ID: {book.id})")
    
    def list_books(self, sort_by: str = None, filter_genre: str = None):
        filtered = self.books[:]
        
        if filter_genre:
            filtered = [b for b in filtered if filter_genre.lower() in b.genre.lower()]
        
        if sort_by == 'title':
            filtered.sort(key=lambda b: b.title.lower())
        elif sort_by == 'author':
            filtered.sort(key=lambda b: b.author.lower())
        elif sort_by == 'year':
            filtered.sort(key=lambda b: b.year)
        
        self.print_table(filtered)
    
    def print_table(self, books: List[Book]):
        if not books:
            print("Книг не найдено")
            return
        
        print("\nСПИСОК КНИГ:")
        print("-" * 80)
        print(f"{'ID':<4} {'Название':<25} {'Автор':<20} {'Год':<6} {'Жанр':<12} {'Статус':<10} {'Избр.':<6}")
        print("-" * 80)
        for book in books:
            status = "✓" if book.read else "✗"
            fav = "★" if book.favorite else " "
            print(f"{book.id:<4} {book.title[:24]:<25} {book.author[:19]:<20} "
                  f"{book.year:<6} {book.genre[:11]:<12} {status:<10} {fav:<6}")
        print("-" * 80)
    
    def search_book(self, keyword: str) -> List[Book]:
        keyword = keyword.lower()
        results = [b for b in self.books 
                  if (keyword in b.title.lower() or 
                      keyword in b.author.lower() or 
                      keyword in b.description.lower())]
        return results
    
    def toggle_favorite(self, book_id: int):
        for book in self.books:
            if book.id == book_id:
                book.favorite = not book.favorite
                status = "добавлена" if book.favorite else "удалена"
                print(f"Книга ID {book_id} {status} из избранного")
                return True
        print("Книга не найдена")
        return False
    
    def toggle_read_status(self, book_id: int):
        for book in self.books:
            if book.id == book_id:
                book.read = not book.read
                status = "прочитана" if book.read else "не прочитана"
                print(f"✅ Книга ID {book_id} отмечена как {status}")
                return True
        print("Книга не найдена")
        return False
    
    def delete_book(self, book_id: int):
        for i, book in enumerate(self.books):
            if book.id == book_id:
                removed = self.books.pop(i)
                print(f"🗑️ Книга '{removed.title}' удалена")
                return True
        print("Книга не найдена")
        return False
    
    def get_favorites(self) -> List[Book]:
        return [b for b in self.books if b.favorite]
    
    def save_to_file(self):
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        data = [{'next_id': self.next_id}] + [b.to_dict() for b in self.books]
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Данные сохранены в {self.filename}")
    
    def load_from_file(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.next_id = data[0]['next_id']
                    self.books = [Book.from_dict(b) for b in data[1:]]
                print(f"Загружено {len(self.books)} книг из файла")
            except Exception as e:
                print(f"Ошибка загрузки: {e}")


library = Library()

def print_menu():
    print("1. Просмотр всех книг")
    print("2. Добавить книгу")
    print("3. Поиск книги")
    print("4. Избранные книги")
    print("5. Изменить статус книги")
    print("6. Удалить книгу")
    print("7. Сохранить и выйти")

def main():
    print("Вы в Т-Библиотеке")

    while True:
        print_menu()
        choice = input("Выберите пункт: ").strip()

        if choice == "1":
            print("\nСортировка (Название/автор/год) или Enter для обычного списка:")
            sort_by = input().strip() or None
            print("\n Жанр (Enter - все): ")
            genre = input().strip()
            library.list_books(sort_by, genre)

        elif choice == "2":
            title = input("Название: ")
            author = input("Автор: ")
            genre = input("Жанр: ")
            year = int(input("Год: "))
            desc = input("Описание: ")
            book = Book(title, author, genre, year, desc)
            library.add_book(book)
        elif choice == "3":
            key = input("Введите ключевое слово: ")
            results = library.search_book(key)
            library.print_table(results)
        
        elif choice == "4":
            fav = library.get_favorites()
            if fav:
                print("\n Избранное")
                library.print_table(fav)
            else:
                print("В избранном ничего нет")
        
        elif choice == "5":
            print("ID книги: ")
            book_id = int(input())
            library.toggle_read_status(book_id)

        elif choice == "6":
            print("ID книги: ")
            book_id = int(input())
            library.delete_book(book_id)

        elif choice == "7":
            library.save_to_file()
            print("До встречи")
            break

        else:
            print("Введите число от 1 до 7")

        input("\n Нажмите Enter для продолжения")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        library.save_to_file()