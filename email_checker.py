import imaplib
import email
import json
import os
import datetime
from email.header import decode_header, make_header

CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'email_config.json')


def load_config():
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def connect_imap(cfg):
    if cfg.get('use_ssl', True):
        M = imaplib.IMAP4_SSL(cfg['imap_server'], cfg.get('imap_port', 993))
    else:
        M = imaplib.IMAP4(cfg['imap_server'], cfg.get('imap_port', 143))
    M.login(cfg['username'], cfg['password'])
    return M


def search_since(M, since_date):
    # since_date: datetime.date
    M.select('INBOX')
    criterion = since_date.strftime('%d-%b-%Y')
    typ, data = M.search(None, '(SINCE {date})'.format(date=criterion))
    if typ != 'OK':
        return []
    ids = data[0].split()
    return ids


def fetch_headers(M, msg_ids, limit=20):
    results = []
    for msg_id in msg_ids[-limit:]:  # last N
        typ, data = M.fetch(msg_id, '(BODY.PEEK[HEADER.FIELDS (DATE FROM SUBJECT)])')
        if typ != 'OK':
            continue
        raw = data[0][1]
        msg = email.message_from_bytes(raw)
        date = msg.get('Date', '')
        sender = str(make_header(decode_header(msg.get('From', ''))))
        subject = str(make_header(decode_header(msg.get('Subject', ''))))
        results.append({'id': msg_id.decode('utf-8', errors='ignore'), 'date': date, 'from': sender, 'subject': subject})
    return results


def list_emails_since(days):
    cfg = load_config()
    M = connect_imap(cfg)
    try:
        since = datetime.date.today() - datetime.timedelta(days=days)
        ids = search_since(M, since)
        headers = fetch_headers(M, ids, limit=50)
        return headers
    finally:
        try:
            M.logout()
        except Exception:
            pass


if __name__ == '__main__':
    # Simple manual test: list this week's emails
    items = list_emails_since(7)
    for i, it in enumerate(items, 1):
        print(f"{i}. {it['date']} | {it['from']} | {it['subject']}")
