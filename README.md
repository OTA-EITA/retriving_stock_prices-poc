# di_airflow_poc
Airflow の検証用リポジトリ

## セットアップ手順
以下の作業はmainブランチをgit cloneする前に行ってください。

1. **Astronomer CLI のインストール**

    このプロジェクトは [Astronomer CLI](https://www.astronomer.io/docs/astro/cli/overview) を使用してローカル開発環境を構築します。
    上記ページにアクセスし、事前にインストールをお願いします。

2. **AstroProject 立ち上げ**
    
    Astronomer CLIを正常にどうさせるために以下のコマンドをプロジェクトのルートディレクトリで実施してください。
    
    ```bash
    astro dev init
    ```


## Astro 実行
1. **spark起動(コンテナ)**

    以下のコマンドをを実行してください
    ```bash
    cd ./spark/notebooks/stock_transform
    ```
    ```bash
    docker build . -t airflow/stock-app
    ```

2. **Astroでコンテナ 立ち上げ**

    以下のコマンドをを実行してください
　　
    ```bash
    astro dev start
    ```
    
3. **DAG実行**

    localhost:8080にアクセスし、admin/adminでログイン
    DAGの実行をし、ログの確認をする


## テスト実行前処理(改修予定)

1. **Connctionsの追加**
Connections定義を追加することで、各種API・DB・クラウドコンピューティングサービスへの接続が可能になります。
- ログイン後の上のウィジット内`Admin`→`Connections`をクリック
- `List Connections`内で、以下の`Connection`を追加します。
    1. minio(s3)
        - Connection Id: minio
        - Connection Type: Amazon Web Services
        - AWS Access Key ID: minio
        - Extra: ```{"endpoint_url": "http://minio:9000"}```
    2. postgres(postgreSQL)
        - Connection Id: postgres
        - Connection Type: Postgres
        - Host: postgres
        - Login: postgres
        - Port: 5432
    3. slack(Slack API)
        - Connection Id: slack
        - Connection Type: Slack API
        - Slack API Token: xoxb-**************(任意のものを入力してください) 
    4. stock_api(Yahoo Finance)
        - Connection Id: stock_api
        - Connection Type: HTTP
        - Host: https://query1.finance.yahoo.com/
        - Extra: ```{"endpoint": "/v8/finance/chart/","headers": {"Content-Type": "application/json","User-Agent": "Mozilla/5.0"}}```

## テスト実行
1. **apache airflow のコンテナに入る**

    プロジェクトのルートディレクトリに移動し、以下のコマンドを実行
    ```bash
    astro dev bash
    ```
2. **DAG単体テストを行う**

    [Apache Airflow CLI](https://airflow.apache.org/docs/apache-airflow/stable/cli-and-env-variables-ref.html)を使用します。
    ```bash
    airflow tasks test <DAG_ID> <TASK_ID> <EXECUTION_DATE>
    ```
    でテストが実行可能です。

    ex:
    ```
    airflow tasks test stock_market is_api_available_AAPL 2023-01-01
    ```
    などを実行すると、DAG単体コンテナ内でシミュレートとテストがなされます。戻り値の確認に最適です。

## DAGを実行
1. UIにログイン後、上部ウィジェット`DAGs`をクリック
2. 動かしたいDAGを選択
3. UI上のタイムスタンプ右の[→]ボタンをクリック
4. 逐次ステータスとログの確認

### NOTE
- spark, minioは必要に応じてリプレースまたは変更をしてください。
- あくまでも、Astronomer検証のためのソースコード・アプリケーションです。いかなるプロジェクトと関連性はありません。
- 参考までにアーキテクチャの概要は以下の通りです。
[![](https://mermaid.ink/img/pako:eNqdlu9L20AYx_-VEPFdha6DYsMQBjIYzCHrqy0d4bxckqNpLiRXXSeCtkw7cOiGc2Mw3ITpcJu-2QsVp39MTOte-S_sckm6pGll3b1I78dznzz3PM_3mkUREhWJkqg7wDaEB48qlsDaY2AQIvOncA9bwIJIuDt7_86cM-W11rzWmde88De2_fN3TyVJckndgSjciV0F2FgB8wCbYM5Ecv9EwGAob-XQ3zjqbn3tLO93d0-vDl4FJNshELluiNIQhYbiUgKriu1gtiBnpwJc59PB5fnnnmMcHfuWIrKNDopZyUHqYF7zzQy2MPFWvl1efPR_vOdnZNZAjw6pEacGaM-p5ChF6rz96f_avT5rl23gVK_PXiY8wpYewnRElRBBkapAd17OzPBDclbnuO2tXAzKQdI_HVnIARQpasMCNQwVG1BDHjgboMNT-i8Y-tBrvfaaJ92tnU57M-CaRMcwpJoEqAolirpgyIl-f-xmiUt1B7nDw_eQUKw15LIJYDUcYAgoJlaA8g_XL09Xfy9_6O58CXZaifVwO0_OLZn_8Jc3T7xW22t95y4cZ17Hgy_zZ7qA1_a6m6uDUsLRhX9_Q3xkOe70xWTPa-57zV2vtcH7JxnADKJgDrhIjjt9Sju62tv217eDffPYrQMTP48CktCrMDExldHfYFVy06yYhumOmyf1kpUTNwkzM2QxJZMBOuJGPEvDFjO6GCKgv74UbrIYqIcbBMQ3JQo_owpuEJdAujJCl6LkDt4YqiLO6Pi4UKYNk5WkYLEbOsJBE7juNNKE8MoVNGya0pimoSIq5lzqkCqSxiDMsxYNJxawSg2pYD_LQWISRxq7zVsfL1JADCxpJVDqAUusjQqMyjsCqgyoaT1gPl8sQvhfHgYBCZmIIRLMYjGfH5WZvFt6sWTUQiqWpdJo1JRCe86qyQBMsgRNjhhRfhNHuMBHtZSI5z8lSMyJNcRUgFX2h78Y4CsiNVANVUSJddVAemLFWmJ2oE5JuWFBUaJOHeVEh9R1Q5Q0YLpsVLdVJo5pDNhXQy02sYH1hJBazwipmNXATPh5wb8ylv4AOEZKJg?type=png)](https://mermaid.live/edit#pako:eNqdlu9L20AYx_-VEPFdha6DYsMQBjIYzCHrqy0d4bxckqNpLiRXXSeCtkw7cOiGc2Mw3ITpcJu-2QsVp39MTOte-S_sckm6pGll3b1I78dznzz3PM_3mkUREhWJkqg7wDaEB48qlsDaY2AQIvOncA9bwIJIuDt7_86cM-W11rzWmde88De2_fN3TyVJckndgSjciV0F2FgB8wCbYM5Ecv9EwGAob-XQ3zjqbn3tLO93d0-vDl4FJNshELluiNIQhYbiUgKriu1gtiBnpwJc59PB5fnnnmMcHfuWIrKNDopZyUHqYF7zzQy2MPFWvl1efPR_vOdnZNZAjw6pEacGaM-p5ChF6rz96f_avT5rl23gVK_PXiY8wpYewnRElRBBkapAd17OzPBDclbnuO2tXAzKQdI_HVnIARQpasMCNQwVG1BDHjgboMNT-i8Y-tBrvfaaJ92tnU57M-CaRMcwpJoEqAolirpgyIl-f-xmiUt1B7nDw_eQUKw15LIJYDUcYAgoJlaA8g_XL09Xfy9_6O58CXZaifVwO0_OLZn_8Jc3T7xW22t95y4cZ17Hgy_zZ7qA1_a6m6uDUsLRhX9_Q3xkOe70xWTPa-57zV2vtcH7JxnADKJgDrhIjjt9Sju62tv217eDffPYrQMTP48CktCrMDExldHfYFVy06yYhumOmyf1kpUTNwkzM2QxJZMBOuJGPEvDFjO6GCKgv74UbrIYqIcbBMQ3JQo_owpuEJdAujJCl6LkDt4YqiLO6Pi4UKYNk5WkYLEbOsJBE7juNNKE8MoVNGya0pimoSIq5lzqkCqSxiDMsxYNJxawSg2pYD_LQWISRxq7zVsfL1JADCxpJVDqAUusjQqMyjsCqgyoaT1gPl8sQvhfHgYBCZmIIRLMYjGfH5WZvFt6sWTUQiqWpdJo1JRCe86qyQBMsgRNjhhRfhNHuMBHtZSI5z8lSMyJNcRUgFX2h78Y4CsiNVANVUSJddVAemLFWmJ2oE5JuWFBUaJOHeVEh9R1Q5Q0YLpsVLdVJo5pDNhXQy02sYH1hJBazwipmNXATPh5wb8ylv4AOEZKJg)

========

Welcome to Astronomer! This project was generated after you ran 'astro dev init' using the Astronomer CLI. This readme describes the contents of the project, as well as how to run Apache Airflow on your local machine.

Project Contents
================

Your Astro project contains the following files and folders:

- dags: This folder contains the Python files for your Airflow DAGs. By default, this directory includes one example DAG:
    - `example_astronauts`: This DAG shows a simple ETL pipeline example that queries the list of astronauts currently in space from the Open Notify API and prints a statement for each astronaut. The DAG uses the TaskFlow API to define tasks in Python, and dynamic task mapping to dynamically print a statement for each astronaut. For more on how this DAG works, see our [Getting started tutorial](https://www.astronomer.io/docs/learn/get-started-with-airflow).
- Dockerfile: This file contains a versioned Astro Runtime Docker image that provides a differentiated Airflow experience. If you want to execute other commands or overrides at runtime, specify them here.
- include: This folder contains any additional files that you want to include as part of your project. It is empty by default.
- packages.txt: Install OS-level packages needed for your project by adding them to this file. It is empty by default.
- requirements.txt: Install Python packages needed for your project by adding them to this file. It is empty by default.
- plugins: Add custom or community plugins for your project to this file. It is empty by default.
- airflow_settings.yaml: Use this local-only file to specify Airflow Connections, Variables, and Pools instead of entering them in the Airflow UI as you develop DAGs in this project.

Deploy Your Project Locally
===========================

1. Start Airflow on your local machine by running 'astro dev start'.

This command will spin up 4 Docker containers on your machine, each for a different Airflow component:

- Postgres: Airflow's Metadata Database
- Webserver: The Airflow component responsible for rendering the Airflow UI
- Scheduler: The Airflow component responsible for monitoring and triggering tasks
- Triggerer: The Airflow component responsible for triggering deferred tasks

2. Verify that all 4 Docker containers were created by running 'docker ps'.

Note: Running 'astro dev start' will start your project with the Airflow Webserver exposed at port 8080 and Postgres exposed at port 5432. If you already have either of those ports allocated, you can either [stop your existing Docker containers or change the port](https://www.astronomer.io/docs/astro/cli/troubleshoot-locally#ports-are-not-available-for-my-local-airflow-webserver).

3. Access the Airflow UI for your local Airflow project. To do so, go to http://localhost:8080/ and log in with 'admin' for both your Username and Password.

You should also be able to access your Postgres Database at 'localhost:5432/postgres'.

Deploy Your Project to Astronomer
=================================

If you have an Astronomer account, pushing code to a Deployment on Astronomer is simple. For deploying instructions, refer to Astronomer documentation: https://www.astronomer.io/docs/astro/deploy-code/

Contact
=======

The Astronomer CLI is maintained with love by the Astronomer team. To report a bug or suggest a change, reach out to our support.
