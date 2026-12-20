from datetime import datetime, timedelta, timezone

from common.database import SessionLocal, engine
from common.models import Base, Lesson, Roles, User
from common.passwords import hash_password
from common.repo import (LessonRepository, RoleRepository,
                         StudentRepository, UserRepository)

Base.metadata.create_all(engine)

db = SessionLocal()
roles = RoleRepository(db)
users = UserRepository(db)
students = StudentRepository(db)
lessons = LessonRepository(db)

role = roles.get_by_title("Tutor")
if role is None:
    role = roles.add(Roles(title="Tutor"))

tutor = users.add(User(email="test@mail.ru", password_hash=hash_password("12345"),
                       role_id=role.id))
print("Создан репетитор:", tutor.email)

ivan = students.create_for_tutor(tutor.id, name="Иван", contacts="@ivan", rate=1000)
anna = students.create_for_tutor(tutor.id, name="Анна", rate=1200)
print("Ученики:", [s.name for s in students.get_for_tutor(tutor.id)])

students.update(ivan, rate=1500)
print("Новая ставка Ивана:", ivan.rate)

start = datetime.now(timezone.utc)
lesson = lessons.add(Lesson(tutor_id=tutor.id, start_time=start,
                            end_time=start + timedelta(hours=1)))
lessons.assign_students(lesson.id, [ivan.id, anna.id])
print("На занятии:", [s.name for s in lessons.get_students(lesson.id)])

lessons.set_paid(lesson.id, ivan.id)
print("Не оплатили:", [s.name for _, s in lessons.get_unpaid(tutor.id)])

students.remove(anna)
print("После удаления Анны:", [s.name for s in students.get_for_tutor(tutor.id)])

lessons.remove(lesson)
students.remove(ivan)
users.remove(tutor)
db.commit()
db.close()
print("Тестовые данные удалены")
