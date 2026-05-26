import time
from verifyhub import VerifyHubClient

# Initialize Client
client = VerifyHubClient("YOUR_VERIFYHUB_API_KEY")

def main():
    try:
        print("⚡ Fetching active services...")
        services = client.get_services()
        telegram_service = next((s for s in services if s['slug'] == 'telegram'), None)
        if not telegram_service:
            print("❌ Telegram service not found.")
            return
        print(f"✅ Telegram Service UUID resolved: {telegram_service['id']}")

        print("\n⚡ Fetching active pricing configurations...")
        prices = client.get_prices(service_id=telegram_service['id'])
        if not prices:
            print("❌ No pricing found.")
            return

        # Choose the cheapest country route
        cheapest_route = prices[0]
        print(f"✅ Selected Route: {cheapest_route['country']['name']} - Price: ₹{cheapest_route['price']}")

        print("\n⚡ Purchasing and allocating phone number...")
        order = client.create_order(
            service_id=cheapest_route['serviceId'],
            country_id=cheapest_route['countryId']
        )
        print(f"🎉 Rented! Number: {order['phoneNumber']} | Order ID: {order['id']}")

        print("\n⚡ Polling every 10 seconds for incoming SMS code...")
        while True:
            status = client.get_order(order['id'])
            print(f"[Order Status]: {status['status']}")
            
            if status['status'] == 'COMPLETED' and status.get('smsCode'):
                print(f"\n🔑 SUCCESS! OTP Code: {status['smsCode']}")
                print(f"📜 Full SMS: {status['rawMessage']}")
                break
            elif status['status'] in ['CANCELLED', 'EXPIRED']:
                print("\n❌ Order cancelled or expired.")
                break
            time.sleep(10)

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
