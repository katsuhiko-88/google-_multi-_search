# Google Multi Search Scraper

Google検索結果の1ページ目から、タイトル・URL・説明文を取得し、さらに各ページへアクセスして H1〜H5 タグを収集する Python スクリプトです。  
取得したデータは、Googleスプレッドシートにキーワード別のシートとして自動出力します。

## 概要

このツールでは、`keyword.txt` に記載した複数のキーワードを順番にGoogle検索し、検索結果の情報をGoogleスプレッドシートへ整理して出力します。

主にSEO調査、競合サイト分析、記事構成の確認、検索結果の見出し調査などに活用できます。

## 主な機能

- `keyword.txt` に入力した複数キーワードを順番に検索
- Google検索結果1ページ目のタイトルを取得
- Google検索結果1ページ目のURLを取得
- Google検索結果1ページ目の説明文を取得
- 検索結果URLにアクセスし、各ページのH1〜H5タグを取得
- 取得結果をGoogleスプレッドシートへ出力
- キーワードごとにスプレッドシートのシートを作成
- 既存シートがある場合は内容をクリアして再出力

## 使用技術

- Python
- Selenium
- BeautifulSoup4
- Requests
- gspread
- oauth2client
- python-dotenv
- Google Sheets API
- Google Drive API

## ファイル構成

```txt
.
├── google-data.py
├── keyword.txt
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md

事前準備

このツールを使用するには、以下の準備が必要です。

1. Pythonをインストール

Python 3.10 以上を推奨します。

python --version
2. 必要ライブラリをインストール
pip install -r requirements.txt
3. ChromeDriverを用意

SeleniumでGoogle Chromeを操作するため、ChromeDriverが必要です。

現在のコードでは、以下のようにChromeDriverのパスを指定しています。

service = Service(r"C:\Users\owner\python\google_multi_search\chromedriver.exe")

自分の環境に合わせて、ChromeDriverのパスを変更してください。

例：

service = Service(r"chromedriver.exe")

または、Pythonファイルと同じフォルダに chromedriver.exe を置いてください。

※ chromedriver.exe はGitHubにはアップロードせず、各自の環境で用意する想定です。

4. Google Cloudで認証情報を準備

Googleスプレッドシートへ出力するため、Google Cloudで以下を有効化します。

Google Sheets API
Google Drive API

その後、サービスアカウントを作成し、認証用JSONファイルをダウンロードします。

※ 認証用JSONファイルは秘密情報を含むため、GitHubにアップロードしないでください。

5. スプレッドシートを共有

出力先のGoogleスプレッドシートを作成し、サービスアカウントのメールアドレスに共有権限を付与します。

権限は「編集者」にしてください。

環境変数の設定

.env.example をコピーして .env を作成します。

copy .env.example .env

macOS / Linux の場合：

cp .env.example .env

.env に以下を設定します。

GOOGLE_APPLICATION_CREDENTIALS=your-service-account.json
SPREADSHEET_KEY=your-spreadsheet-key
GOOGLE_APPLICATION_CREDENTIALS

Google Cloudでダウンロードした認証用JSONファイルのパスを指定します。

例：

GOOGLE_APPLICATION_CREDENTIALS=crypto-iris-xxxxxxxxxxxx.json
SPREADSHEET_KEY

GoogleスプレッドシートのURLに含まれるIDを指定します。

例：

https://docs.google.com/spreadsheets/d/XXXXXXXXXXXXXXXXXXXXXXXXXXXX/edit

この場合、XXXXXXXXXXXXXXXXXXXXXXXXXXXX の部分が SPREADSHEET_KEY です。

keyword.txt の書き方

keyword.txt に検索したいキーワードを1行ずつ記載します。

例：

Python スクレイピング
SEO 見出し 調査
Google検索 自動取得
実行方法

以下のコマンドで実行します。

python google-data.py

実行すると、Google Chromeが起動し、keyword.txt に記載されたキーワードを順番に検索します。

検索結果ページが表示されたら、ターミナルで Enter を押すと情報取得処理が進みます。

検索結果ページが表示されたら Enter を押してください:
出力内容

Googleスプレッドシートには、キーワードごとにシートが作成され、以下の情報が出力されます。

項目	内容
検索キーワード	検索したキーワード
順位	1〜10位
タイトル	Google検索結果のタイトル
URL	検索結果ページのURL
説明文	Google検索結果の説明文
H1タグ	各ページのH1タグ
H2タグ	各ページのH2タグ
H3タグ	各ページのH3タグ
H4タグ	各ページのH4タグ
H5タグ	各ページのH5タグ