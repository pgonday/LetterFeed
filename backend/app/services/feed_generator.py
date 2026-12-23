import re
from typing import List

from dateutil import tz
from feedgen.feed import FeedGenerator
from sqlalchemy.orm import Session

from app.core.config import settings
from app.crud.entries import get_all_entries, get_entries_by_newsletter
from app.crud.newsletters import get_newsletter_by_identifier
from app.models.entries import Entry

# Everything outside the Char production of XML 1.0, which lxml refuses.
_XML_FORBIDDEN = re.compile(r"[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


def _xml_text(text: str | None, default: str = "") -> str:
    """Remove the characters XML forbids, using default when nothing is left."""
    return _XML_FORBIDDEN.sub("", text or "") or default


def _create_feed_generator(
    feed_id: str, title: str, feed_url: str, description: str
) -> FeedGenerator:
    """Initialize and configures a FeedGenerator instance."""
    logo_url = f"{settings.app_base_url}/logo.png"
    icon_url = f"{settings.app_base_url}/favicon.ico"

    fg = FeedGenerator()
    fg.id(feed_id)
    fg.title(_xml_text(title, "(unnamed)"))
    fg.logo(logo_url)
    fg.icon(icon_url)
    fg.link(href=feed_url, rel="self")
    fg.link(href=f"{settings.app_base_url}/", rel="alternate")
    fg.description(_xml_text(description))
    return fg


def _add_entries_to_feed(
    fg: FeedGenerator, entries: List[Entry], is_master_feed: bool = False
):
    """Add a list of entries to a FeedGenerator instance."""
    for entry in entries:
        fe = fg.add_entry()
        fe.id(f"urn:letterfeed:entry:{entry.id}")
        subject = _xml_text(entry.subject, "(no subject)")
        name = _xml_text(entry.newsletter.name, "(unnamed)")
        fe.title(f"[{name}] {subject}" if is_master_feed else subject)
        fe.content(_xml_text(entry.body), type="html")

        if entry.received_at.tzinfo is None:
            timezone_aware_received_at = entry.received_at.replace(tzinfo=tz.tzutc())
            fe.published(timezone_aware_received_at)
            fe.updated(timezone_aware_received_at)
        else:
            fe.published(entry.received_at)
            fe.updated(entry.received_at)


def generate_feed(db: Session, feed_identifier: str):
    """Generate an Atom feed for a given newsletter."""
    newsletter = get_newsletter_by_identifier(db, feed_identifier)
    if not newsletter:
        return None

    entries = get_entries_by_newsletter(
        db, newsletter.id, limit=settings.newsletter_feed_limit
    )

    feed_url = f"{settings.app_base_url}/feeds/{newsletter.slug or newsletter.id}"
    sender_emails = ", ".join([s.email for s in newsletter.senders])
    description = f"A feed of newsletters from {sender_emails}"

    fg = _create_feed_generator(
        feed_id=f"urn:letterfeed:newsletter:{newsletter.id}",
        title=newsletter.name,
        feed_url=feed_url,
        description=description,
    )

    _add_entries_to_feed(fg, entries)

    return fg.atom_str(pretty=True)


def generate_master_feed(db: Session):
    """Generate a master Atom feed for all newsletters."""
    entries = get_all_entries(db, limit=settings.master_feed_limit)

    feed_url = f"{settings.app_base_url}/feeds/all"

    fg = _create_feed_generator(
        feed_id="urn:letterfeed:master",
        title="LetterFeed: All Newsletters",
        feed_url=feed_url,
        description="A master feed of all your newsletters.",
    )

    _add_entries_to_feed(fg, entries, is_master_feed=True)

    return fg.atom_str(pretty=True)
