import requests
import json
import re
import random
from bs4 import BeautifulSoup
import time
import os
import subprocess
import sys
import threading
from datetime import datetime
from termcolor import colored


PROXY = "socks5h://aflnlagqfv-corp.mobile.res-country-IN-hold-query:AderRaX53eEYLhu2@89.38.99.242:9999"
PROXIES = {
    "http": PROXY,
    "https": PROXY
}


class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'


class Animations:
    @staticmethod
    def spinner():
        while True:
            for cursor in '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏':
                yield cursor


current_animation_thread = None
stop_animation_flag = False

def show_animation(message):
    global current_animation_thread, stop_animation_flag
    stop_animation_flag = False
    anim = Animations.spinner()
    
    def animate():
        while not stop_animation_flag:
            frame = next(anim)
            sys.stdout.write(f'\r{Colors.CYAN}{frame}{Colors.END} {message}')
            sys.stdout.flush()
            time.sleep(0.1)
    
    thread = threading.Thread(target=animate)
    thread.daemon = True
    thread.start()
    current_animation_thread = thread

def stop_animation():
    global stop_animation_flag
    stop_animation_flag = True
    if current_animation_thread:
        current_animation_thread.join(timeout=0.1)
    sys.stdout.write('\r\033[K')
    sys.stdout.flush()


def check_withdrawal_status(session):
    colors_list = ['red', 'blue', 'cyan', 'magenta', 'white']
    
    def colorize_words(text):
        words = text.split()
        colored_words = []
        for word in words:
            if word.lower() == "pending":
                colored_words.append(colored(word, "yellow"))
            elif word.lower() == "paid":
                colored_words.append(colored(word, "green"))
            else:
                colored_words.append(colored(word, random.choice(colors_list)))
        return " ".join(colored_words)

    url = "https://minerbly.com/my-withdrawals"
    headers = {
        'User-Agent': "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
        'referer': "https://minerbly.com/account",
    }

    try:
        show_animation("Checking withdrawal status...")
        response = session.get(url, headers=headers)
        stop_animation()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        tbody = soup.find('tbody')

        if tbody:
            row = tbody.find('tr')
            if row:
                columns = row.find_all('td')
                if len(columns) >= 4:
                    trx_amount = columns[0].text.strip()
                    status_span = columns[3].find('span', class_='badge badge-primary')
                    status = status_span.text.strip() if status_span else "Paid"
                    output = f"Doge Amount: {trx_amount}, Status: {status}"
                    print(colorize_words(output))
                    return
        print(colorize_words("No withdrawal history found"))
    except Exception as e:
        print(colorize_words(f"Error checking withdrawal status: {e}"))


def read_trx_addresses(filename="doge.txt"):
    try:
        with open(filename, 'r') as file:
            addresses = [line.strip() for line in file if line.strip()]
        return addresses
    except FileNotFoundError:
        print(f"{Colors.RED}Error: {filename} not found{Colors.END}")
        exit(1)
    except Exception as e:
        print(f"{Colors.RED}Error reading {filename}: {e}{Colors.END}")
        exit(1)


def save_current_index(index, filename="current_index.txt"):
    try:
        with open(filename, 'w') as file:
            file.write(str(index))
    except Exception:
        pass


def load_current_index(filename="current_index.txt"):
    try:
        with open(filename, 'r') as file:
            return int(file.read().strip())
    except FileNotFoundError:
        return 0
    except Exception:
        return 0


def get_current_ip():
    services = [
        'https://api.ipify.org',
        'https://ident.me',
        'https://checkip.amazonaws.com',
    ]
    
    for service in services:
        try:
            response = requests.get(service, proxies=PROXIES, timeout=10)
            if response.status_code == 200:
                ip = response.text.strip()
                if ip and len(ip) > 7:
                    return ip
        except:
            continue
    
    try:
        response = requests.get('https://api.ipify.org', timeout=5)
        return response.text.strip()
    except:
        return "unknown"


def save_used_ip(ip, filename="used_ips.txt"):
    try:
        with open(filename, 'a') as file:
            file.write(f"{ip} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    except Exception:
        pass


def is_ip_used(ip, filename="used_ips.txt"):
    try:
        with open(filename, 'r') as file:
            used_ips = [line.split(' - ')[0].strip() for line in file]
        return ip in used_ips
    except FileNotFoundError:
        return False
    except Exception:
        return False


def change_ip_and_restart():
    print(f"{Colors.YELLOW}🔄 Changing IP address...{Colors.END}")
    
    methods = [
        ["termux-wifi-enable", "false"],
        ["termux-wifi-enable", "true"],
    ]
    
    for method in methods:
        try:
            subprocess.run(method, capture_output=True, timeout=30)
            time.sleep(5)
            break
        except:
            continue
    
    time.sleep(10)
    new_ip = get_current_ip()
    print(f"{Colors.GREEN}✅ New IP: {Colors.CYAN}{new_ip}{Colors.END}")
    print(f"{Colors.MAGENTA}🔄 Restarting miner...{Colors.END}")
    time.sleep(2)
    os.execv(sys.executable, [sys.executable] + sys.argv)


def create_session():
    session = requests.Session()
    
    try:
        test_response = requests.get('https://api.ipify.org', proxies=PROXIES, timeout=10)
        if test_response.status_code == 200:
            session.proxies.update(PROXIES)
            print(f"{Colors.GREEN}✅ Proxy connected{Colors.END}")
            print(f"{Colors.CYAN}✅🇮🇳 IND{Colors.END}")
        else:
            print(f"{Colors.YELLOW}⚠️ Proxy test failed, using direct connection{Colors.END}")
    except:
        print(f"{Colors.YELLOW}⚠️ Proxy connection failed, using direct connection{Colors.END}")
        sys.exit()
    
    session.headers.update({
        'User-Agent': "Mozilla/5.0 (Linux; Android 15; CPH2599 Build/AP3A.240617.008) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.7339.155 Mobile Safari/537.36",
        'x-requested-with': "mark.via.gqk",
    })
    
    return session


def make_request(session, url, method='GET', data=None, headers=None, max_retries=3):
    for attempt in range(max_retries):
        try:
            if method.upper() == 'GET':
                response = session.get(url, timeout=15, headers=headers)
            else:
                response = session.post(url, data=data, timeout=15, headers=headers)
            
            if response.status_code == 200:
                return response
        except Exception as e:
            pass
        
        if attempt < max_retries - 1:
            time.sleep(2)
    
    return None


def start_mining():
    print(f"{Colors.CYAN}{Colors.BOLD}🚀 Starting Doge Auto Miner...{Colors.END}")
    
    current_ip = get_current_ip()
    print(f"{Colors.WHITE}🌐 Current IP: {Colors.YELLOW}{current_ip}{Colors.END}")

    if is_ip_used(current_ip):
        print(f"{Colors.RED}❌ IP already used: {current_ip}{Colors.END}")
        change_ip_and_restart()
        return

    trx_addresses = read_trx_addresses()
    if not trx_addresses:
        print(f"{Colors.RED}Error: No Doge addresses found{Colors.END}")
        return

    current_index = load_current_index()
    if current_index >= len(trx_addresses):
        current_index = 0

    current_address = trx_addresses[current_index]
    next_index = (current_index + 1) % len(trx_addresses)
    next_address = trx_addresses[next_index]

    
    print(f"{Colors.RED}❌ Current: {current_address[:12]}...{current_address[-6:]}{Colors.END}")
    print(f"{Colors.GREEN}✅ Next:    {next_address[:12]}...{next_address[-6:]}{Colors.END}")
    print(f"{Colors.WHITE}📈 Progress: {current_index + 1}/{len(trx_addresses)}{Colors.END}")

    session = create_session()

    try:
        show_animation("Connecting to server...")
        response = make_request(session, "https://minerbly.com/r/147425700")
        stop_animation()
        
        if not response:
            print(f"{Colors.RED}❌ Failed to get cookies{Colors.END}")
            return

        show_animation("Loading miner...")
        response = make_request(session, "https://minerbly.com")
        stop_animation()
        
        if not response:
            print(f"{Colors.RED}❌ Failed to get main page{Colors.END}")
            return
            
        html_content = response.text

        csrf_match = re.search(r'<meta name="csrf-token" content="([^"]+)"', html_content)
        livewire_token = csrf_match.group(1) if csrf_match else "4lEYHoa8IqbMBdLwf4zuvLK5XiuaSTsaGvMFarpW"

        payload = json.dumps({
          "fingerprint": {
            "id": "lTYLU4jsbQaAmhDiUcKw",
            "name": "login",
            "locale": "en",
            "path": "/",
            "method": "GET"
          },
          "serverMemo": {
            "children": [],
            "errors": [],
            "htmlHash": "bcc807e1",
            "data": {
              "wallet": None,
              "response": None,
              "referral": "147425700"
            },
            "dataMeta": [],
            "checksum": "744e4e49b62d45ec1641fe10ff71e0394742b77ed79ed06a4bd436d28a7c61da"
          },
          "updates": [
            {
              "type": "syncInput",
              "payload": {
                "id": "3558",
                "name": "wallet",
                "value": current_address
              }
            },
            {
              "type": "callMethod",
              "payload": {
                "id": "lmiz",
                "method": "start",
                "params": []
              }
            }
          ]
        })

        login_headers = {
            'Accept': "application/json, text/javascript, */*; q=0.01",
            'Content-Type': "application/json",
            'x-csrf-token': livewire_token,
            'x-livewire': "true",
            'origin': "https://minerbly.com",
            'x-requested-with': "XMLHttpRequest",
            'referer': "https://minerbly.com/",
        }

        show_animation("Authenticating wallet...")
        response = make_request(session, "https://minerbly.com/livewire/message/login", 'POST', data=payload, headers=login_headers)
        stop_animation()

        if not response:
            print(f"{Colors.RED}❌ Login failed{Colors.END}")
            save_current_index(next_index)
            return

        try:
            response_data = response.json()
            
            if 'effects' in response_data and 'redirect' in response_data['effects']:
                if response_data['effects']['redirect'] == "https://minerbly.com/account":
                    print(f"{Colors.GREEN}✅ Login Successful{Colors.END}")
                    
                    show_animation("Loading account...")
                    response = make_request(session, "https://minerbly.com/account")
                    stop_animation()
                    
                    if not response:
                        print(f"{Colors.RED}❌ Failed to get account page{Colors.END}")
                        save_current_index(next_index)
                        return
                    
                    soup = BeautifulSoup(response.text, 'html.parser')

                    withdrawal_components = soup.find_all('div', {'wire:id': True, 'wire:initial-data': lambda x: x and '"name":"withdrawal"' in x})
                    if not withdrawal_components:
                        print(f"{Colors.RED}❌ No withdrawal component{Colors.END}")
                        save_current_index(next_index)
                        return
                        
                    last_withdrawal = withdrawal_components[-1]
                    wire_id = last_withdrawal['wire:id']

                    try:
                        server_memo = json.loads(last_withdrawal['wire:initial-data'])
                        htmlHash = server_memo['serverMemo']['htmlHash']
                        max_withdraw = server_memo['serverMemo']['data'].get('max_withdraw')
                        checksum = server_memo['serverMemo']['checksum']
                    except:
                        print(f"{Colors.RED}❌ Error parsing serverMemo{Colors.END}")
                        save_current_index(next_index)
                        return

                    try:
                        livewire_script = soup.find('script', string=lambda t: t and 'window.livewire_token' in t)
                        livewire_token = livewire_script.string.split("window.livewire_token = '")[1].split("';")[0]
                    except:
                        print(f"{Colors.RED}❌ No livewire_token found{Colors.END}")
                        save_current_index(next_index)
                        return

                    try:
                        mining_balance = soup.find('span', {'id': 'miningBalance'}).text.strip().replace(' DOGE', '')
                        print(f"{Colors.GREEN}💰 Balance: {mining_balance} DOGE{Colors.END}")
                    except:
                        print(f"{Colors.RED}❌ No balance found{Colors.END}")
                        mining_balance = None

                    if max_withdraw is None and mining_balance:
                        max_withdraw = float(mining_balance)

                    if not all([wire_id, htmlHash, max_withdraw, checksum, livewire_token]):
                        print(f"{Colors.RED}❌ Missing variables{Colors.END}")
                        save_current_index(next_index)
                        return

                    try:
                        if float(mining_balance) < 0.00000010:
                            print(f"{Colors.YELLOW}⚠️ Balance too low{Colors.END}")
                            save_current_index(next_index)
                            return
                    except:
                        print(f"{Colors.RED}❌ Invalid balance{Colors.END}")
                        save_current_index(next_index)
                        return

                    payload = json.dumps({
                        "fingerprint": {
                            "id": wire_id,
                            "name": "withdrawal",
                            "locale": "en",
                            "path": "account",
                            "method": "GET"
                        },
                        "serverMemo": {
                            "children": [],
                            "errors": [],
                            "htmlHash": htmlHash,
                            "data": {
                                "amount": None,
                                "withdrawal_error_message": None,
                                "min_withdraw": "0.00000010",
                                "max_withdraw": max_withdraw,
                                "final_amount": 0
                            },
                            "dataMeta": [],
                            "checksum": checksum
                        },
                        "updates": [
                            {
                                "type": "callMethod",
                                "payload": {
                                    "id": "dowh",
                                    "method": "setMax",
                                    "params": []
                                }
                            }
                        ]
                    })

                    withdrawal_headers = {
                        'Accept': "application/json, text/javascript, */*; q=0.01",
                        'Content-Type': "application/json",
                        'x-csrf-token': livewire_token,
                        'x-livewire': "true",
                        'origin': "https://minerbly.com",
                        'referer': "https://minerbly.com/account",
                    }

                    show_animation("Setting max withdrawal...")
                    response = make_request(session, "https://minerbly.com/livewire/message/withdrawal", 'POST', data=payload, headers=withdrawal_headers)
                    stop_animation()

                    if not response:
                        print(f"{Colors.RED}❌ Set max withdrawal failed{Colors.END}")
                        save_current_index(next_index)
                        return

                    try:
                        set_max_response = response.json()
                        new_amount = set_max_response['serverMemo']['data']['amount']
                        new_max_withdraw = set_max_response['serverMemo']['data']['max_withdraw']
                        new_final_amount = set_max_response['serverMemo']['data']['final_amount']
                        new_checksum = set_max_response['serverMemo']['checksum']
                    except:
                        new_amount = str(max_withdraw)
                        new_max_withdraw = max_withdraw
                        new_final_amount = max_withdraw
                        new_checksum = checksum

                    payload = json.dumps({
                        "fingerprint": {
                            "id": wire_id,
                            "name": "withdrawal",
                            "locale": "en",
                            "path": "account",
                            "method": "GET"
                        },
                        "serverMemo": {
                            "children": [],
                            "errors": [],
                            "htmlHash": htmlHash,
                            "data": {
                                "amount": new_amount,
                                "withdrawal_error_message": None,
                                "min_withdraw": "0.00000010",
                                "max_withdraw": new_max_withdraw,
                                "final_amount": new_final_amount
                            },
                            "dataMeta": [],
                            "checksum": new_checksum
                        },
                        "updates": [
                            {
                                "type": "callMethod",
                                "payload": {
                                    "id": "zt76",
                                    "method": "withdrawal",
                                    "params": []
                                }
                            }
                        ]
                    })

                    show_animation(f"Withdrawing {new_amount} DOGE...")
                    response = make_request(session, "https://minerbly.com/livewire/message/withdrawal", 'POST', data=payload, headers=withdrawal_headers)
                    stop_animation()
                    
                    if not response:
                        print(f"{Colors.RED}❌ Withdrawal failed{Colors.END}")
                        save_current_index(next_index)
                        return
                    
                    try:
                        withdrawal_response = response.json()
                        
                        if (withdrawal_response.get('effects', {}).get('redirect') == "https://minerbly.com/my-withdrawals" or
                            withdrawal_response.get('serverMemo', {}).get('data', {}).get('max_withdraw') == "0.000000000000000"):
                            print(f"{Colors.GREEN}🎉 Withdrawal Successful! {Colors.CYAN}{new_amount} DOGE{Colors.END}")
                            
                            check_withdrawal_status(session)
                            
                            save_used_ip(current_ip)
                            save_current_index(next_index)
                            print(f"{Colors.GREEN}✅ Moving to next address{Colors.END}")
                            
                        else:
                            print(f"{Colors.RED}❌ Withdrawal Failed{Colors.END}")
                            save_current_index(next_index)
                    except:
                        print(f"{Colors.RED}❌ Withdrawal Failed{Colors.END}")
                        save_current_index(next_index)
                        
                else:
                    print(f"{Colors.RED}❌ Login Failed{Colors.END}")
                    save_current_index(next_index)
            else:
                print(f"{Colors.RED}❌ Login Failed{Colors.END}")
                save_current_index(next_index)
                
        except:
            print(f"{Colors.RED}❌ Login Failed{Colors.END}")
            save_current_index(next_index)

    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")
        save_current_index(next_index)


if __name__ == "__main__":
    try:
        start_mining()
    except KeyboardInterrupt:
        stop_animation()
        print(f"{Colors.YELLOW}⚠️ Process interrupted{Colors.END}")
    except Exception as e:
        stop_animation()
        print(f"{Colors.RED}💥 Error: {e}{Colors.END}")