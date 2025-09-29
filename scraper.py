import requests
from bs4 import BeautifulSoup
import sqlite3

def get_search_url(query):
    return f"https://www.lojamaeto.com/search/?q={query.replace(' ', '+')}"

def fetch_products(search_term):
    url = get_search_url(search_term)
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.83 Safari/537.36'
    }
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    products = []
    for item in soup.select('.item .product'):
        try:
            print("Processando um produto...")
            sku = item.get('data-sku') or ''
            # Título
            print("Buscando Título...")
            title_tag = item.select_one('.product-list-name a')
            title = title_tag.get_text(strip=True) if title_tag else ''
            # Preço
            print("Buscando Preço...")
            price_tag = item.select_one('.box-price-to .to-price')
            price = price_tag.get_text(strip=True) if price_tag else ''
            # Preço no Pix
            print("Buscando Preço no Pix...")
            price_pix_tag = item.select_one('.cash-payment-container .to-price')
            price_pix = price_pix_tag.get_text(strip=True) if price_pix_tag else ''
            # Parcelamento
            print("Buscando Parcelamento...")
            installment_number = ''
            installment_value = ''
            parcel_tag = item.select_one('.product-parcel .installments-number')
            value_tag = item.select_one('.product-parcel .installments-amount')
            if parcel_tag and value_tag:
                installment_number = parcel_tag.get_text(strip=True)
                installment_value = value_tag.get_text(strip=True)
            # Buscar informações técnicas na página do produto
            print("Buscando informações técnicas...")
            technical_info = ''
            if title_tag and title_tag.has_attr('href'):
                product_url = 'https://www.lojamaeto.com' + title_tag['href']
                try:
                    prod_resp = requests.get(product_url, headers=headers)
                    prod_soup = BeautifulSoup(prod_resp.text, 'html.parser')
                    details_div = prod_soup.find("div", {"id": "details"})
                    if details_div:
                        parts = []
                        for tag in details_div.find_all(["p", "strong"]):
                            text = tag.get_text(strip=True)
                            if text:
                                parts.append(text)
                        technical_info = "\n".join(parts)
                except Exception as e:
                    print(f"Erro ao buscar info técnica do produto {product_url}: {e}")
            products.append({
                'sku': sku,
                'title': title,
                'price': price,
                'price_pix': price_pix,
                'installment_value': installment_value,
                'installment_number': installment_number,
                'technical_info': technical_info
            })
            print(f"Tamanho da lista de produtos: {len(products)}")
        except Exception as e:
            print(f"Erro ao processar produto: {e}")
    return products

def save_products(products):
    conn = sqlite3.connect('products.db')
    cursor = conn.cursor()
    for product in products:
        cursor.execute('''
            INSERT INTO products (sku, title, price, price_pix, installment_value, installment_number, technical_info)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(sku) DO UPDATE SET
                title=excluded.title,
                price=excluded.price,
                price_pix=excluded.price_pix,
                installment_value=excluded.installment_value,
                installment_number=excluded.installment_number,
                technical_info=excluded.technical_info
        ''', (
            product['sku'],
            product['title'],
            product['price'],
            product['price_pix'],
            product['installment_value'],
            product['installment_number'],
            product['technical_info']
        ))
    conn.commit()
    conn.close()

def main():
    search_term = input("Digite o termo de busca: ")
    print(f"Buscando produtos para: {search_term}")
    products = fetch_products(search_term)
    print(f"{len(products)} produtos encontrados.")
    save_products(products)
    print("Produtos salvos/atualizados no banco de dados.")

if __name__ == "__main__":
    main()
