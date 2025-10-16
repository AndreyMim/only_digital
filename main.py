from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from datetime import datetime
import html
import os
import sys

# -----------------------
# Настройки
# -----------------------
OUTPUT_HTML = "footer_test_results.html"
TIMEOUT_SECONDS = 1

PAGES_TO_TEST = [
    "https://only.digital/",
    "https://only.digital/projects",
    "https://only.digital/company",
    "https://only.digital/fields",
    "https://only.digital/job",
    "https://only.digital/blog",
    "https://only.digital/contacts",
    "https://only.digital/favorites",
    "https://only.digital/service"
]

# Список проверяемых элементов в футере (by, locator, описание)
FOOTER_CHECKS = [
    (By.CSS_SELECTOR, ".Footer_logo__2QEhf", "Логотип Only.Digital"),
    (By.XPATH, "//button[contains(.,'Начать проект')]", 'Кнопка "Начать проект"'),
    (By.CSS_SELECTOR, ".Socials_socialsWrap__DPtp_", "Блок соцсетей"),
    (By.CSS_SELECTOR, "a[href*='hello@only.digital'", "Email для связи"),
    (By.CSS_SELECTOR, "a[href*='740']", "Телефон компании"),
    (By.CSS_SELECTOR, ".Documents_documentsWrap__iNfwU", "Презентация компании (pdf/pitch)"),
    (By.XPATH, "//a[contains(@href,'Политика_конфиденциальности')]", "Ссылка на политику конфиденциальности"),
    (By.XPATH, "//p[contains(text(), '© 2014 -')]", 'Знак копирайта ("© 2014 - ...")'),
]
TESTED = ', '.join([f[2] for f in FOOTER_CHECKS])
# -----------------------
# Функции тестирования
# -----------------------
class FooterTester:
    def __init__(self, driver):
        self.driver = driver

    def open_page(self, url):
        self.driver.get(url)

    def find_footer(self):
        try:
            WebDriverWait(self.driver, TIMEOUT_SECONDS).until(
                EC.presence_of_element_located((By.TAG_NAME, "footer"))
            )
            return self.driver.find_element(By.TAG_NAME, "footer")
        except TimeoutException:
            return None

    def element_exists_in_footer(self, footer_el, by, locator):
        try:
            footer_el.find_element(by, locator)
            return True
        except NoSuchElementException:
            return False

    def test_page(self, url):
        result = {
            "url": url,
            "status": "FAIL",
            "footer_exist": "FAIL",
            "missing": [],
            "errors": [],
        }
        try:
            self.open_page(url)
        except WebDriverException as e:
            result["errors"].append(f"Ошибка загрузки страницы: {e}")
            return result

        footer = self.find_footer()
        if not footer:
            result["missing"].append("Футер отсутствует")
            result["footer_exist"] = "FAIL"
            return result
        else:
            result["footer_exist"] = "OK"

        # проверяем элементы
        for by, locator, name in FOOTER_CHECKS:
            try:
                ok = self.element_exists_in_footer(footer, by, locator)
            except Exception as e:
                ok = False
                result["errors"].append(f"Ошибка при поиске '{name}': {e}")

            if not ok:
                result["missing"].append(name)

        result["status"] = "OK" if not result["missing"] and not result["errors"] else "ERROR" #if result["errors"] else "FAIL"
        return result

# -----------------------
# HTML отчет
# -----------------------
def generate_html_report(results, out_filename=OUTPUT_HTML):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ok_count = sum(1 for r in results if r["status"] == "OK")
    fail_count = sum(1 for r in results if r["status"] == "FAIL")
    err_count = len(results) - ok_count - fail_count

    rows_html = []
    for r in results:
        row_class = "ok" if r["status"] == "OK" else "error" if r["status"] == "ERROR" else "fail"
        missing_html = "<ul>" + "".join(f"<li>{html.escape(m)}</li>" for m in r["missing"]) + "</ul>" if r["missing"] else ""
        errors_html = "<ul>" + "".join(f"<li>{html.escape(e)}</li>" for e in r["errors"]) + "</ul>" if r["errors"] else ""
        rows_html.append(f"""
        <tr class="{row_class}">
            <td><a href="{html.escape(r['url'])}" target="_blank">{html.escape(r['url'])}</a></td>
            <td>{r['footer_exist']}</td>
            <td>{r['status']}</td>
            <td>{missing_html}{errors_html}</td>
        </tr>
        """)

    html_content = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Отчёт: Тест футера only.digital — {now}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
    body{{font-family:Arial, Helvetica, sans-serif; padding:20px; background:#f7f7f8; color:#0e0e0e}}
    h1{{margin-bottom:6px}}
    .meta{{color:#555; margin-bottom:18px}}
    table{{width:100%; border-collapse:collapse; background:#fff; box-shadow:0 2px 6px rgba(0,0,0,0.06)}}
    th, td{{padding:12px 14px; border-bottom:1px solid #eee; text-align:left; vertical-align:top}}
    th{{background:#fafafa; color:#222; font-weight:600}}
    tr.ok td{{border-left:6px solid #22c55e}} /* green */
    tr.error td{{border-left:6px solid #fafa02}} /* yellow */
    tr.fail td{{border-left:6px solid #ef4444}} /* red */
    td a{{color:#0b69ff; text-decoration:none}}
    td ul{{margin:6px 0 0 18px; padding:0; color:#8b1d1d}}
    .summary{{margin:14px 0; padding:10px; background:#fff; display:flex; gap:16px; align-items:center}}
    .badge{{padding:8px 12px; border-radius:6px; font-weight:600}}
    .badge.ok{{background:#ecfdf5; color:#166534;}}
    .badge.error{{background:#fcfced; color:#636302;}}
    .badge.fail{{background:#fff1f2; color:#76781a;}}
    footer.note{{margin-top:18px; color:#666; font-size:13px}}
</style>
</head>
<body>
<h1>Отчёт автотеста проверки футера на сайте <span style="font-size: 150%;">only.digital</span> </h1>
<div class="meta">Дата проведения тестирования: {now}</div>

<div class="summary">
    <div>Проверено страниц: {len(results)}</div>
    <div class="badge ok">OK: {ok_count}</div>
    <div class="badge error">ERROR: {err_count}</div>
    <div class="badge fail">FAIL: {fail_count}</div>
</div>
<p><br>Проверяемые элементы: {TESTED}</p>
<table>
    <thead>
        <tr><th>Страница</th><th>Наличие футера</th><th>Наличие в футере всех проверяемых элементов</th><th>Отсутствующие элементы / Ошибки</th></tr>
    </thead>
    <tbody>
        {''.join(rows_html)}
    </tbody>
</table>

<footer class="note">
    © 2025 @Andr_mim <br>
    Надеюсь на получение обратной связи :)
</footer>
</body>
</html>
"""
    with open(out_filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    return out_filename

# -----------------------
# Main
# -----------------------
def main():
    # Инициализация драйвера Chrome (headless)
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")  # для отключения графического интерфейса в новых версиях хрома


    try:
        driver = webdriver.Chrome(options=options)
    except Exception as e:
        print("Не удалось инициализировать Chrome WebDriver:", e)
        print("Убедись, что chromedriver установлен и лежит в PATH.")
        sys.exit(1)

    tester = FooterTester(driver)
    results = []

    for url in PAGES_TO_TEST:
        print("Тестирую:", url)
        r = tester.test_page(url)
        results.append(r)
        print(f" → Footer: {r["footer_exist"]}, All elements: {r["status"]}", ("(missing: " + ", ".join(r["missing"]) + ")") if r["missing"] else "")

    driver.quit()

    out = generate_html_report(results, OUTPUT_HTML)
    print(f"\nГотово. HTML-отчёт сохранён: {os.path.abspath(out)}")

    import webbrowser
    webbrowser.open("file://" + os.path.abspath(out), new=2)


if __name__ == "__main__":
    main()

