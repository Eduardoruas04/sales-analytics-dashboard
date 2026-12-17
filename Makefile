.PHONY: install test up run
install:
	python3 -m pip install -r requirements-dev.txt
test:
	python3 -m unittest tests.test_sales
up:
	docker compose up --build -d --wait --wait-timeout 300
run:
	streamlit run app.py --server.address=127.0.0.1 --server.port=8501 --server.headless=true --browser.gatherUsageStats=false
config:
	@umask 077 && python3 -c "import secrets; f=open('.env','x'); f.write('POSTGRES_PASSWORD='+secrets.token_hex(24)+'\n'); f.close()"
	@chmod 600 .env
