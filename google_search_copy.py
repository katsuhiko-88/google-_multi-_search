import re

# ブラウザを自動操作するためseleniumをimport
from selenium import webdriver

# seleniumでヘッドレスモードを指定するためにimport
from selenium.webdriver.chrome.options import Options

# seleniumでEnterキーを送信する際に使用するのでimport
from selenium.webdriver.common.keys import Keys

# ChromeDriverの起動管理（Selenium4の新しい書き方で必須）
from selenium.webdriver.chrome.service import Service
# 要素の検索方法を指定するためのクラス（Selenium4では必須）
# 例：By.NAME, By.ID, By.CSS_SELECTOR などで要素を特定する
from selenium.webdriver.common.by import By

# HTTPリクエストを送る為にrequestsをimport
import requests

# HTMLから必要な情報を得る為にBeautifulSoupをimport
from bs4 import BeautifulSoup

# グーグルスプレッドシートを操作する為にimport
import gspread

# グーグルスプレッドシートの認証情報設定の為にimport
from oauth2client.service_account import ServiceAccountCredentials

# 時間を扱うためにimport
import time

from dotenv import load_dotenv

import os

# グーグルのURL
URL = "https://google.co.jp"
# グーグルのURLタイトルの確認のため
URL_TITLE = "Google"

# 2つのAPIを記述しないとリフレッシュトークンを3600秒毎に発行し続けなければならない
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]
load_dotenv()
# 認証情報設定
# ダウンロードしたjsonファイル名をクレデンシャル変数に設定（秘密鍵、Pythonファイルから読み込みしやすい位置に置く）
credentials = ServiceAccountCredentials.from_json_keyfile_name(

    os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
    scope
)

# 共有設定したスプレッドシートキーを格納
SPREADSHEET_KEY = os.getenv("SPREADSHEET_KEY")



def main():
    """
    メインの処理
    Googleでキーワードを検索
    １ページ目の情報を取得し、Googleスプレッドシートに出力
    """

    # 検索キーワードが入力されたテキストファイルを読み込む
    with open("keyword.txt", encoding="utf-8-sig") as f:
        keywords = [s.rstrip() for s in f.readlines()]

    # Options()オブジェクトの生成
    options = Options()

    # options.add_argument('--headless') # ヘッドレスモードを有効にする
    #options.add_argument("--headless")
    # ChromeのWebDriverオブジェクトを作成
    # executable need to be in pathというエラーが出た場合
    # chromedriverをpythonファイルと同じフォルダに置き、記述を下記のように変更
    # driver = webdriver.Chrome(options=options, executable_path="chromedriverのpathを書く")
    service = Service(r"C:\Users\owner\python\google_multi_search\chromedriver.exe")

    driver = webdriver.Chrome(service=service, options=options)

    # Googleのトップページを開く
    driver.get(URL)
    # 2秒待機
    time.sleep(2)
    # タイトルに'google'が含まれていることを確認確認
    assert URL_TITLE in driver.title

    # Google検索処理
    for keyword in keywords:
        print(f"検索キーワード: {keyword}")
        search(driver, keyword)
        # 情報取得処理
        items = get_info(driver, keyword)
        # googleスプレッドシート出力処理
        spread_out(items)
        # ブラウザを閉じる
    driver.quit()

    # Googleスプレッドシート出力処理

    # ブラウザーを閉じる


def search(driver, keyword):
    """
    検索テキストボックスに検索キーワードを入力し、検索する
    """

    # 検索テキストボックスの要素をname属性から取得
    input_element = driver.find_element(By.NAME, "q")
    # 検索テキストボックスに入力されている文字列を消去
    input_element.clear()
    # 検索テキストボックスにキーワードを入力
    input_element.send_keys(keyword)
    # Enterキーを送信
    input_element.send_keys(Keys.RETURN)
    # 2秒待機
    print("検索を実行しました。")
    input("検索結果ページが表示されたら Enter を押してください: ")


# 辞書を使って複数のアイテムを整理 -> 引数が減る＋返り値が減る
def get_info(driver, keyword):

    items = {
        "keyword": keyword,
        "title": [],
        "url": [],
        "description": [],
        "h1": [],
        "h2": [],
        "h3": [],
        "h4": [],
        "h5": [],
    }

# seleniumによる検索結果のurlの取得
    urls = driver.find_elements(By.CSS_SELECTOR, "div.MjjYud a")
    for url in urls:
        href = url.get_attribute("href")
        if href and href.startswith("http"):
            items["url"].append(href.strip())

    # seleniumによるtitle(見出し)の取得
    titles = driver.find_elements(By.CSS_SELECTOR, "div.MjjYud h3")
    for title in titles:
        text = title.text.strip()
        if text:
            items["title"].append(text)

    # seleniumによるdescription(説明文)の取得
    descriptions = driver.find_elements(By.CSS_SELECTOR, "div.MjjYud div.VwiC3b")
    for description in descriptions:
        text = description.text.strip()
        if text:
            items["description"].append(text)
    # h1~h5見出しの取得

    for url in items["url"]:
        try:
            print("アクセス中:", url)

            response = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            time.sleep(1)

        except requests.exceptions.SSLError:
            try:
                print("SSLエラーのため verify=False で再試行:", url)

                response = requests.get(
                    url,
                    timeout=10,
                    verify=False,
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                response.raise_for_status()
                soup = BeautifulSoup(response.content, "html.parser")
                time.sleep(1)

            except Exception as e:
                print("SSL再試行でも失敗:", url)
                print("エラー内容:", e)

                items["h1"].append([])
                items["h2"].append([])
                items["h3"].append([])
                items["h4"].append([])
                items["h5"].append([])
                continue

        except requests.exceptions.RequestException as e:
            print("URLアクセス失敗:", url)
            print("エラー内容:", e)

            items["h1"].append([])
            items["h2"].append([])
            items["h3"].append([])
            items["h4"].append([])
            items["h5"].append([])
            continue

        # h1
        h1s = soup.find_all("h1")
        h1_list = []
        for h1 in h1s:
            if h1.get_text().strip():
                h1_list.append(h1.get_text().strip())
        items["h1"].append(h1_list)

        # h2
        h2s = soup.find_all("h2")
        h2_list = []
        for h2 in h2s:
            if h2.get_text().strip():
                h2_list.append(h2.get_text().strip())
        items["h2"].append(h2_list)

        # h3
        h3s = soup.find_all("h3")
        h3_list = []
        for h3 in h3s:
            if h3.get_text().strip():
                h3_list.append(h3.get_text().strip())
        items["h3"].append(h3_list)

        # h4
        h4s = soup.find_all("h4")
        h4_list = []
        for h4 in h4s:
            if h4.get_text().strip():
                h4_list.append(h4.get_text().strip())
        items["h4"].append(h4_list)

        # h5
        h5s = soup.find_all("h5")
        h5_list = []
        for h5 in h5s:
            if h5.get_text().strip():
                h5_list.append(h5.get_text().strip())
        items["h5"].append(h5_list)

    print("URL数:", len(items["url"]))
    print("タイトル数:", len(items["title"]))
    print("説明文数:", len(items["description"]))
    print("H1件数:", len(items["h1"]))
    print("H2件数:", len(items["h2"]))
    print("H3件数:", len(items["h3"]))
    print("H4件数:", len(items["h4"]))
    print("H5件数:", len(items["h5"]))

    items["url"] = items["url"][:10]
    items["title"] = items["title"][:10]
    items["description"] = items["description"][:10]
    items["h1"] = items["h1"][:10]
    items["h2"] = items["h2"][:10]
    items["h3"] = items["h3"][:10]
    items["h4"] = items["h4"][:10]
    items["h5"] = items["h5"][:10]

    return items
    
   


def spread_out(items):
    """
    Googleスプレッドシートに情報を出力
    update_cell() を大量に使わず、
    まとめて update() で書き込む版
    """

    # OAuth2の資格情報を使用してGoogleAPIにログイン
    gc = gspread.authorize(credentials)

    try:
        # スプレッドシートを開く
        workbook = gc.open_by_key(SPREADSHEET_KEY)

        # 同じ名前のシートがあるか確認
        try:
            worksheet = workbook.worksheet(items["keyword"])
            # 既存シートがある場合は中身を消す
            worksheet.clear()
        except gspread.exceptions.WorksheetNotFound:
            # シートがなければ新しく作る
            worksheet = workbook.add_worksheet(title=items["keyword"], rows="50", cols="50")

            print("テスト書き込み成功")
        # h1～h5 を文字列に変換する関数
        def convert_heading_list(data):
            result = []
            for heading_list in data:
                if heading_list:
                    heading_str = "***".join(heading_list)
                    result.append(heading_str)
                else:
                    result.append("なし")
            return result

        # h1～h5 をそれぞれ整形
        h1_row = convert_heading_list(items["h1"])
        h2_row = convert_heading_list(items["h2"])
        h3_row = convert_heading_list(items["h3"])
        h4_row = convert_heading_list(items["h4"])
        h5_row = convert_heading_list(items["h5"])

        # スプレッドシートに書き込むデータをまとめる
        values = [
            ["検索キーワード", items["keyword"]],
            ["順位", 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            ["タイトル"] + items["title"],
            ["URL"] + items["url"],
            ["説明文"] + items["description"],
            ["H1タグ"] + h1_row,
            ["H2タグ"] + h2_row,
            ["H3タグ"] + h3_row,
            ["H4タグ"] + h4_row,
            ["H5タグ"] + h5_row,
        ]

        # まとめて一括書き込み
        worksheet.update("A1:K10", values)

        print("スプレッドシート出力完了:", items["keyword"])

    except Exception as e:
        print("エラー内容:", e)
        print("URL数:", len(items["url"]))
        print("タイトル数:", len(items["title"]))
        print("説明文数:", len(items["description"]))
        print("H1ページ数:", len(items["h1"]))
        print("H2ページ数:", len(items["h2"]))
        print("H3ページ数:", len(items["h3"]))
        print("H4ページ数:", len(items["h4"]))
        print("H5ページ数:", len(items["h5"]))

        print("各ページのH1数:", [len(x) for x in items["h1"][:10]])
        print("各ページのH2数:", [len(x) for x in items["h2"][:10]])
        print("各ページのH3数:", [len(x) for x in items["h3"][:10]])
        print("各ページのH4数:", [len(x) for x in items["h4"][:10]])
        print("各ページのH5数:", [len(x) for x in items["h5"][:10]])   


# グーグルスプレッドシートのAPIの制限に達した場合

# 100秒待機

# スプレッドシートに既にデータが存在している場合

if __name__ == "__main__":
    main()
