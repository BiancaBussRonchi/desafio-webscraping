# Como rodar o projeto

1. Clone este repositório ou baixe os arquivos para sua máquina.
2. Instale as dependências necessárias:

```bash
pip install requests beautifulsoup4
```

3. Crie o banco de dados rodando o script:

```bash
python create_database.py
```

4. Execute o programa principal:

```bash
python scraper.py
```

5. Siga as instruções no terminal para buscar produtos.

Observações:
- O banco de dados `products.db` será criado na primeira execução.
- O script atual faz scraping simples e pode não pegar todas as informações técnicas detalhadas.
- Para rodar novamente, basta repetir o passo 4.
