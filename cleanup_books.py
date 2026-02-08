from database import SessionLocal
import models

def cleanup():
    db = SessionLocal()
    try:
        # Delete ID 1 and 2
        books = db.query(models.Books).filter(models.Books.id.in_([1, 2])).all()
        for book in books:
            print(f"Deleting book: {book.title} (ID: {book.id})")
            db.delete(book)
        
        db.commit()
        print("Cleanup complete.")
        
        # Verify
        remaining = db.query(models.Books).all()
        print(f"Remaining books: {len(remaining)}")
    finally:
        db.close()

if __name__ == "__main__":
    cleanup()
