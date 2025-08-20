import asyncio
import websockets
import json

async def listen_to_websocket():
    uri = "wss://fstream.binance.com/stream"
    async with websockets.connect(uri) as websocket:
        print(f"Connected to WebSocket at {uri}")

        # Subscribe to BTCUSDT public streams (trade, ticker, 1m kline)
        subscribe_message = {
            "method": "SUBSCRIBE",
            "params": [
                "btcusdt@trade",        # individual trades
                "btcusdt@ticker",       # rolling 24hr ticker stats
                "btcusdt@kline_1m"      # 1-minute candlestick
            ],
            "id": 1
        }

        await websocket.send(json.dumps(subscribe_message))
        print("Subscription message sent!")

        try:
            while True:
                message = await websocket.recv()
                data = json.loads(message)
                print(json.dumps(data, indent=2))  # pretty print JSON
        except websockets.exceptions.ConnectionClosedOK:
            print("WebSocket connection closed normally.")
        except websockets.exceptions.ConnectionClosedError as e:
            print(f"WebSocket connection closed with error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

if __name__ == "__main__":
    asyncio.run(listen_to_websocket())
