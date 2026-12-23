import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.crud.newsletters import create_newsletter, get_newsletters
from app.schemas.newsletters import NewsletterCreate
import app.models.entries, app.models.settings
e=create_engine("sqlite://"); Base.metadata.create_all(e); db=sessionmaker(bind=e)()
for i in range(105):
    create_newsletter(db, NewsletterCreate(name=f"N{i:03}", sender_emails=[f"n{i}@example.com"]))
r=get_newsletters(db)
print("created 105, returned", len(r)); print("first 6:", [n.name for n in r[:6]])
print("missing:", sorted({f"N{i:03}" for i in range(105)}-{n.name for n in r}))
try:
    m=next(i for i in range(105) if f"N{i:03}" not in {n.name for n in r})
    create_newsletter(db, NewsletterCreate(name="dup", sender_emails=[f"n{m}@example.com"]))
except Exception as x: print("re-adding hidden sender:", type(x).__name__, str(x).splitlines()[0])
db.rollback()
from app.models.newsletters import Newsletter
print("orphans named dup:", db.query(Newsletter).filter_by(name="dup").count())
