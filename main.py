import requests
from urllib.parse import urlparse
from dotenv import load_dotenv
import os
import argparse


def is_shorten_link(token, url):
    parsed_url = urlparse(url)
    
    if parsed_url.netloc != 'vk.cc': 
        return False
    
    key = parsed_url.path.lstrip('/')
    params = {
        'access_token': token,
        'v': '5.199',
        'key': key,
        'interval': 'forever'
    }
    
    response = requests.post('https://api.vk.com/method/utils.getLinkStats', params=params)
    response.raise_for_status()
    
    active_link = response.json()
    
    return 'error' not in active_link


def shorten_link(token, url):
    params = {
        'access_token': token,
        'v': '5.199',
        'url': url
    }

    response = requests.post('https://api.vk.com/method/utils.getShortLink', params=params)
    response.raise_for_status()

    short_link = response.json()

    if 'error' in short_link:
        error_msg = short_link['error']['error_msg']
        raise requests.exceptions.RequestException(f"Ошибка API: {error_msg}")

    short_url = short_link['response']['short_url']
    return short_url


def count_clicks(token, short_url):

    parsed_url = urlparse(short_url)
    key = parsed_url.path.lstrip('/')  
    

    params = {
        'access_token': token,
        'v': '5.199',
        'key': key,           
        'interval': 'forever' 
    }
    
    response = requests.post('https://api.vk.com/method/utils.getLinkStats', params=params)
    response.raise_for_status()
    
    click_count = response.json()
    
    if 'error' in click_count:
        error_msg = click_count['error']['error_msg']
        raise requests.exceptions.RequestException(f"Ошибка при получении статистики: {error_msg}")
    
    return click_count

    
def main():
    load_dotenv()
    
    token = os.environ['VK_TOKEN']

    parser = argparse.ArgumentParser(description='сокращение ссылок VK')
    parser.add_argument('url', help='URL для обработки')

    args = parser.parse_args()
    url = args.url
    
    try:
        if is_shorten_link(token, url):
            try:
                stats = count_clicks(token, url)
            except requests.exceptions.HTTPError as e:
                print(f'Ошибка HTTP при получении статистики: {e}')
                return
            except requests.exceptions.RequestException as e:
                print(f'Ошибка API при получении статистики: {e}')
                return
        
            if 'response' in stats and 'stats' in stats['response']:
                total_clicks = 0
                for day in stats['response']['stats']:
                    total_clicks += day.get('views', 0)
                print(f'Количество переходов по ссылке: {total_clicks}')
            else:
                print('Статистика недоступна')

        else:
            try:
                short_url = shorten_link(token, url)
            except requests.exceptions.HTTPError as e:
                print(f'Ошибка HTTP при сокращении ссылки: {e}')
                return
            except requests.exceptions.RequestException as e:
                print(f'Ошибка API при сокращении ссылки: {e}')
                return
        
            print(f'Сокращенная ссылка: {short_url}')
    
    except requests.exceptions.RequestException as e:
        print(f'Ошибка при проверке ссылки: {e}')
        return
    

if __name__ == '__main__':   
    main()