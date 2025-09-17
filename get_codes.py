import imaplib
import email
from bs4 import BeautifulSoup



IMAP_SERVER = 'imap.firstmail.ltd'
IMAP_PORT = 993


def get_code_from_subject(email_addr, password):
    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    mail.login(email_addr, password)
    mail.select('INBOX')

    result, data = mail.search(None, 'ALL')
    mail_ids = data[0].split()
    #print(mail_ids)

    for num in reversed(mail_ids[-10:]):
        result, msg_data = mail.fetch(num, '(RFC822)')
        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)
        #print(msg)
        print("++++++++++++++++++++++++++++++")

        html_content = None
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/html":
                    html_content = part.get_payload(decode=True).decode()
                    break
        else:
            if msg.get_content_type() == "text/html":
                html_content = msg.get_payload(decode=True).decode()

        if not html_content:
            print("HTML часть не найдена")
            return None

        # Парсим HTML и достаём символы кода
        soup = BeautifulSoup(html_content, "html.parser")
        code_cells = soup.find_all("td", style=lambda s: s and "font-size: 24px" in s)
        code = "".join(cell.get_text(strip=True) for cell in code_cells)

        return code
    return None


if __name__ == "__main__":
    while True:
        EMSTR = input("Введите EMSTR (email:password) или 'exit' для выхода: ").strip()
        if EMSTR.lower() == "exit":
            break

        if ":" not in EMSTR:
            print("Неверный формат! Используйте email:password\n")
            continue

        EMAIL, PASSWORD = EMSTR.split(":", 1)

        try:
            code = get_code_from_subject(EMAIL, PASSWORD)
            if code:
                print(f"Код из письма: {code}\n")
            else:
                print("Код не найден\n")
        except Exception as e:
            print(f"Ошибка: {e}\n")
